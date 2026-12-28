"""Command line interface for promptforge.

Design rules: plain text that reads well in a terminal and pipes
cleanly, aligned labels, no colour codes, and --json on every
subcommand for structured output. Text-producing commands print just
the text so they compose with other tools; user errors get one clear
line on stderr, never a traceback.
"""

import argparse
import json
import sys

from . import __version__
from . import chatlog, dedupe, keywords, sentiment, summarize, tables
from . import templates, tokens

PROG = "promptforge"


class Parser(argparse.ArgumentParser):
    """ArgumentParser with a shorter, friendlier error footer."""

    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(2, "%s: error: %s\nTry '%s --help' for usage.\n"
                  % (self.prog, message, self.prog))


def _fields(pairs):
    """Print (label, value) pairs with aligned labels."""
    width = max(len(label) for label, _ in pairs)
    for label, value in pairs:
        print("%-*s  %s" % (width, label, value))


def _table(headers, rows, right_align=()):
    """Print a simple aligned table. right_align holds column indexes."""
    rows = [[str(cell) for cell in row] for row in rows]
    widths = [len(header) for header in headers]
    for row in rows:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(cell))

    def render(cells):
        parts = []
        for index, cell in enumerate(cells):
            if index in right_align:
                parts.append(cell.rjust(widths[index]))
            else:
                parts.append(cell.ljust(widths[index]))
        return "  ".join(parts).rstrip()

    print(render(headers))
    print(render(["-" * width for width in widths]))
    for row in rows:
        print(render(row))


def _emit_json(data):
    print(json.dumps(data, indent=2, default=str))


def _read(path):
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read()


def _subcommand(sub, name, help_text, description, examples):
    parser = sub.add_parser(
        name, help=help_text, description=description,
        epilog="examples:\n" + "\n".join("  " + line for line in examples),
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--json", action="store_true",
                        help="print structured JSON instead of text")
    return parser


def build_parser():
    parser = Parser(
        prog=PROG,
        description="promptforge - AI/developer text tools. "
                    "Stdlib only, no API keys, no network.",
        epilog="Run '%s <command> --help' for per-command examples. "
               "Every command accepts --json, and file arguments "
               "accept - for stdin." % PROG)
    parser.add_argument("--version", action="version",
                        version="%s %s" % (PROG, __version__))
    sub = parser.add_subparsers(dest="command", metavar="<command>")

    p = _subcommand(
        sub, "tokens", "estimate token count and cost of a file",
        "Estimate how many tokens a text file will use, for context "
        "budgeting. A heuristic, not a real tokenizer.",
        ["promptforge tokens notes.txt",
         "promptforge tokens notes.txt --price-per-1k 0.15"])
    p.add_argument("path", help="text file, or - for stdin")
    p.add_argument("--price-per-1k", type=float, default=None,
                   metavar="USD",
                   help="price per 1k tokens, to estimate cost")

    p = _subcommand(
        sub, "summarize", "extractive summary of a file",
        "Pick the sentences carrying the most signal and print them "
        "in original order. No model, no API key.",
        ["promptforge summarize article.txt",
         "promptforge summarize article.txt -n 5"])
    p.add_argument("path", help="text file, or - for stdin")
    p.add_argument("-n", "--sentences", type=int, default=3, metavar="N",
                   help="number of sentences to keep (default: 3)")

    p = _subcommand(
        sub, "sentiment", "sentiment of a text argument",
        "Lexicon sentiment scoring with negation (\"not good\") and "
        "intensifiers (\"really great\").",
        ['promptforge sentiment "this tool is really helpful"'])
    p.add_argument("text", help="the text to score")

    p = _subcommand(
        sub, "keywords", "top keywords and key phrases in a file",
        "Keyword and repeated key-phrase extraction by frequency, "
        "with stopwords removed.",
        ["promptforge keywords article.txt", "promptforge keywords - -n 20"])
    p.add_argument("path", help="text file, or - for stdin")
    p.add_argument("-n", "--top", type=int, default=10, metavar="N",
                   help="how many terms to show (default: 10)")

    p = _subcommand(
        sub, "table", "convert a CSV file to a Markdown table",
        "Read CSV (first row is the header) and print a Markdown "
        "table ready to paste into docs.",
        ["promptforge table results.csv"])
    p.add_argument("path", help="CSV file, or - for stdin")

    p = _subcommand(
        sub, "clean-chat", "clean an exported chat log",
        "Turn an exported chat log into a plain 'User: text' "
        "transcript, dropping system lines. --anonymize replaces "
        "names with User1, User2, ...",
        ["promptforge clean-chat export.txt",
         "promptforge clean-chat export.txt --anonymize"])
    p.add_argument("path", help="chat log file, or - for stdin")
    p.add_argument("--anonymize", action="store_true",
                   help="replace user names with User1, User2, ...")

    p = _subcommand(
        sub, "dedupe", "deduplicate a JSONL or CSV dataset",
        "Remove duplicate records with normalised matching, so rows "
        "differing only in case or punctuation still collapse. "
        "Cleaned data goes to stdout, the count to stderr.",
        ["promptforge dedupe dataset.jsonl --key text > clean.jsonl",
         "promptforge dedupe data.csv --format csv > clean.csv"])
    p.add_argument("path", help="dataset file, or - for stdin")
    p.add_argument("--format", choices=["jsonl", "csv"], default="jsonl",
                   help="input format (default: jsonl)")
    p.add_argument("--key", default=None, metavar="FIELD",
                   help="deduplicate on this field only")

    p = _subcommand(
        sub, "template", "render a prompt template with key=value pairs",
        "Render a template body, substituting {variables} from "
        "key=value pairs. Missing variables are an error.",
        ['promptforge template "Explain {topic} to a {level}" '
         "topic=malware level=beginner"])
    p.add_argument("body", help="template body, e.g. 'Write about {topic}'")
    p.add_argument("values", nargs="*", metavar="key=value",
                   help="values for the template variables")
    return parser


# --- per-command handlers; each returns an exit code -----------------------

def _cmd_tokens(args):
    if args.price_per_1k is not None and args.price_per_1k < 0:
        print("%s: error: --price-per-1k cannot be negative" % PROG,
              file=sys.stderr)
        return 2
    text = _read(args.path)
    result = {"path": "<stdin>" if args.path == "-" else args.path,
              "tokens_estimate": tokens.estimate_tokens(text),
              "characters": len(text),
              "words": len(text.split()),
              "lines": len(text.splitlines())}
    if args.price_per_1k is not None:
        result["price_per_1k"] = args.price_per_1k
        result["estimated_cost"] = tokens.estimate_cost(
            text, args.price_per_1k)
    if args.json:
        _emit_json(result)
        return 0
    pairs = [("file", result["path"]),
             ("tokens", "%d (estimate)" % result["tokens_estimate"]),
             ("characters", result["characters"]),
             ("words", result["words"]),
             ("lines", result["lines"])]
    if args.price_per_1k is not None:
        cost = ("$%.6f" % result["estimated_cost"]).rstrip("0").rstrip(".")
        pairs.append(("est. cost", "%s at $%g per 1k tokens"
                      % (cost, args.price_per_1k)))
    _fields(pairs)
    return 0


def _cmd_summarize(args):
    if args.sentences < 1:
        print("%s: error: --sentences must be at least 1" % PROG,
              file=sys.stderr)
        return 2
    text = _read(args.path)
    summary = summarize.summarize(text, args.sentences)
    if args.json:
        _emit_json({"summary": summary,
                    "sentences_kept": len(summarize.split_sentences(summary)),
                    "sentences_total": len(summarize.split_sentences(text))})
        return 0
    if summary:
        print(summary)
    else:
        print("%s: nothing to summarize (input is empty)" % PROG,
              file=sys.stderr)
    return 0


def _cmd_sentiment(args):
    result = sentiment.analyze_sentiment(args.text)
    if args.json:
        _emit_json(result)
        return 0
    _fields([("sentiment", result["label"]),
             ("score", "%+.2f" % result["score"])])
    if result["hits"]:
        print("\nscoring words:")
        _table(["word", "contribution"],
               [(hit["word"], "%+.2f" % hit["contribution"])
                for hit in result["hits"]],
               right_align=(1,))
    else:
        print("no scoring words found")
    return 0


def _cmd_keywords(args):
    if args.top < 1:
        print("%s: error: --top must be at least 1" % PROG, file=sys.stderr)
        return 2
    ranked = keywords.extract_keywords(_read(args.path), args.top)
    if args.json:
        _emit_json({"keywords": [{"term": term, "count": count}
                                 for term, count in ranked]})
        return 0
    if not ranked:
        print("no keywords found")
        return 0
    _table(["rank", "term", "count"],
           [(rank, term, count)
            for rank, (term, count) in enumerate(ranked, 1)],
           right_align=(0, 2))
    return 0


def _cmd_table(args):
    markdown = tables.table_from_csv(_read(args.path))
    if args.json:
        _emit_json({"markdown": markdown})
        return 0
    if markdown:
        print(markdown)
    else:
        print("%s: nothing to tabulate (input is empty)" % PROG,
              file=sys.stderr)
    return 0


def _cmd_clean_chat(args):
    text = _read(args.path)
    transcript = chatlog.clean_chat_log(text, anonymize=args.anonymize)
    if args.json:
        _emit_json({"transcript": transcript,
                    "messages": len(chatlog.parse_chat_log(text)),
                    "anonymized": args.anonymize})
        return 0
    if transcript:
        print(transcript)
    else:
        print("%s: no messages found in the chat log" % PROG,
              file=sys.stderr)
    return 0


def _cmd_dedupe(args):
    text = _read(args.path)
    try:
        if args.format == "jsonl":
            output, removed = dedupe.dedupe_jsonl(text, key=args.key)
        else:
            output, removed = dedupe.dedupe_csv(text, key=args.key)
    except json.JSONDecodeError as exc:
        print("%s: error: invalid JSONL input: %s (line %d)"
              % (PROG, exc.msg, exc.lineno), file=sys.stderr)
        return 1
    except KeyError:
        print("%s: error: field not present in every record: %s"
              % (PROG, args.key), file=sys.stderr)
        return 1
    kept = len([line for line in output.splitlines() if line.strip()])
    if args.format == "csv" and kept:
        kept -= 1  # header row
    if args.json:
        _emit_json({"format": args.format, "kept": kept,
                    "removed": removed, "output": output})
        return 0
    sys.stdout.write(output)
    print("%s: kept %d record(s), removed %d duplicate(s)"
          % (PROG, kept, removed), file=sys.stderr)
    return 0


def _cmd_template(args):
    values = {}
    for pair in args.values:
        if "=" not in pair:
            print("%s: error: expected key=value, got: %s" % (PROG, pair),
                  file=sys.stderr)
            return 2
        key, value = pair.split("=", 1)
        values[key] = value
    template = templates.Template("cli", args.body)
    try:
        rendered = template.render(**values)
    except KeyError as exc:
        print("%s: error: %s" % (PROG, exc.args[0]), file=sys.stderr)
        return 2
    unused = sorted(set(values) - set(template.variables))
    if unused:
        print("%s: warning: unused values: %s" % (PROG, ", ".join(unused)),
              file=sys.stderr)
    if args.json:
        _emit_json({"rendered": rendered,
                    "variables": template.variables})
        return 0
    print(rendered)
    return 0


_HANDLERS = {
    "tokens": _cmd_tokens,
    "summarize": _cmd_summarize,
    "sentiment": _cmd_sentiment,
    "keywords": _cmd_keywords,
    "table": _cmd_table,
    "clean-chat": _cmd_clean_chat,
    "dedupe": _cmd_dedupe,
    "template": _cmd_template,
}


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    try:
        return _HANDLERS[args.command](args)
    except FileNotFoundError as exc:
        print("%s: error: no such file: %s" % (PROG, exc.filename),
              file=sys.stderr)
        return 1
    except IsADirectoryError as exc:
        print("%s: error: %s is a directory" % (PROG, exc.filename),
              file=sys.stderr)
        return 1
    except PermissionError as exc:
        print("%s: error: permission denied: %s" % (PROG, exc.filename),
              file=sys.stderr)
        return 1
    except (ValueError, OSError) as exc:
        print("%s: error: %s" % (PROG, exc), file=sys.stderr)
        return 1
    except BrokenPipeError:
        return 1


if __name__ == "__main__":
    sys.exit(main())
