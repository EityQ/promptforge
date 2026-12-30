<div align="center">

# promptforge

**Text tools for AI work and datasets. No API keys, no network, nothing to install.**

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/Dependencies-none-2EA44F?style=flat-square)
![Tests](https://img.shields.io/badge/Tests-36%20passing-2EA44F?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-58A6FF?style=flat-square)

</div>

Text tools for working with AI models and datasets. Pure Python
standard library.
One clean terminal interface: aligned plain-text output by default,
`--json` on every command, and `-` reads from stdin so everything
composes with pipes.

## Quick start

```bash
git clone https://github.com/EityQ/promptforge
cd promptforge
python -m promptforge --help
```

## Tools

| Command | What it does |
| --- | --- |
| `template` | Named prompt templates with `{variables}`, stored in JSON, rendered with checked inputs |
| `tokens` | Token estimation for budgeting context windows, plus cost estimates and chunking under a budget |
| `summarize` | Extractive summarizer: keeps the sentences carrying the signal |
| `sentiment` | Lexicon sentiment scoring with negation ("not good") and intensifiers ("really great") |
| `clean-chat` | Clean exported chat logs into plain transcripts, with optional anonymisation |
| `dedupe` | Deduplicate JSONL/CSV datasets with normalised matching |
| `keywords` | Keyword and key-phrase extraction |
| `table` | CSV or dicts in, Markdown table out |

## Usage

```console
$ python -m promptforge tokens article.txt --price-per-1k 0.15
file        article.txt
tokens      76 (estimate)
characters  310
words       46
lines       1
est. cost   $0.0114 at $0.15 per 1k tokens

$ python -m promptforge keywords article.txt -n 5
rank  term       count
----  ---------  -----
   1  malware        6
   2  analysis       2
   3  study          1
   4  malicious      1
   5  software       1

$ python -m promptforge sentiment "this tool is really helpful, not slow at all"
sentiment  positive
score      +4.00

scoring words:
word     contribution
-------  ------------
helpful         +3.00
slow            +1.00

$ printf '{"text":"Hello world"}\n{"text":"hello world!"}\n{"text":"other"}\n' \
    | python -m promptforge dedupe - --key text
promptforge: kept 2 record(s), removed 1 duplicate(s)
{"text": "Hello world"}
{"text": "other"}
```

More commands:

```bash
python -m promptforge summarize article.txt -n 3
python -m promptforge table results.csv
python -m promptforge clean-chat export.txt --anonymize
python -m promptforge template "Explain {topic} to a {level}" topic=malware level=beginner
```

Text-producing commands print just the text, so they pipe cleanly.
Every command also accepts `--json` for structured output. Run
`python -m promptforge <command> --help` for per-command examples.
Exit codes: `0` success, `1` runtime error, `2` usage error.
Errors are one line on stderr, never a traceback.

The token estimator is a budgeting heuristic (~4 chars/token blended
with a word-piece count), not a real tokenizer. Close enough to plan
context usage; do not bill anyone with it.

## Tests

Full list of every test case: [TESTS.md](TESTS.md)

```bash
python -m unittest discover -s tests
```

## Project layout

```
promptforge/
  templates.py   tokens.py     summarize.py  sentiment.py
  chatlog.py     dedupe.py     keywords.py   tables.py
  cli.py         __main__.py
tests/           one test file per tool group, plus CLI tests
```

## Roadmap

Planned work lives in the [issues](https://github.com/EityQ/promptforge/issues):
optional real tokenizers, template inheritance, CSV column selection
for dedupe.

---

Built by [EityQ](https://github.com/EityQ). Discord: `80qo`
