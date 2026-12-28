"""CLI-level tests: help, formatting, --json, exit codes, errors."""

import contextlib
import io
import json
import os
import tempfile
import unittest
from unittest import mock

from promptforge import cli


def run(argv, stdin_text=None):
    stdout, stderr = io.StringIO(), io.StringIO()
    patches = [contextlib.redirect_stdout(stdout),
               contextlib.redirect_stderr(stderr)]
    if stdin_text is not None:
        patches.append(mock.patch("sys.stdin", io.StringIO(stdin_text)))
    for patch in patches:
        patch.__enter__()
    try:
        code = cli.main(argv)
    finally:
        for patch in reversed(patches):
            patch.__exit__(None, None, None)
    return code, stdout.getvalue(), stderr.getvalue()


class TestHelpAndVersion(unittest.TestCase):
    def test_no_args_prints_help_and_exits_zero(self):
        code, out, _err = run([])
        self.assertEqual(code, 0)
        self.assertIn("tokens", out)
        self.assertIn("--json", out)

    def test_subcommand_help_has_examples(self):
        for command in ("tokens", "summarize", "sentiment", "keywords",
                        "table", "clean-chat", "dedupe", "template"):
            with self.assertRaises(SystemExit) as ctx:
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    cli.main([command, "--help"])
            self.assertEqual(ctx.exception.code, 0)
            self.assertIn("examples:", out.getvalue())

    def test_unknown_command_is_usage_error(self):
        with self.assertRaises(SystemExit) as ctx:
            with contextlib.redirect_stderr(io.StringIO()) as err:
                cli.main(["nope"])
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn("promptforge: error:", err.getvalue())


class TestTokensCommand(unittest.TestCase):
    def setUp(self):
        handle, self.path = tempfile.mkstemp(suffix=".txt")
        with os.fdopen(handle, "w") as file:
            file.write("hello world, this is a test\n")
        self.addCleanup(os.unlink, self.path)

    def test_human_output(self):
        code, out, _err = run(["tokens", self.path, "--price-per-1k", "0.15"])
        self.assertEqual(code, 0)
        self.assertIn("tokens", out)
        self.assertIn("est. cost", out)

    def test_json_output(self):
        code, out, _err = run(["tokens", self.path, "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertGreater(data["tokens_estimate"], 0)
        self.assertEqual(data["lines"], 1)

    def test_missing_file_is_friendly_error(self):
        code, _out, err = run(["tokens", "/definitely/not/here.txt"])
        self.assertEqual(code, 1)
        self.assertIn("no such file", err)
        self.assertNotIn("Traceback", err)

    def test_negative_price_is_usage_error(self):
        code, _out, err = run(["tokens", self.path, "--price-per-1k", "-1"])
        self.assertEqual(code, 2)
        self.assertIn("--price-per-1k", err)


class TestTextCommands(unittest.TestCase):
    def test_sentiment_table(self):
        code, out, _err = run(
            ["sentiment", "this tool is really helpful"])
        self.assertEqual(code, 0)
        self.assertIn("positive", out)
        self.assertIn("helpful", out)

    def test_keywords_json(self):
        code, out, _err = run(
            ["keywords", "-", "-n", "3", "--json"],
            stdin_text="malware malware malware analysis analysis")
        self.assertEqual(code, 0)
        terms = [item["term"] for item in json.loads(out)["keywords"]]
        self.assertEqual(terms[0], "malware")

    def test_summarize_validation(self):
        code, _out, err = run(["summarize", "-", "-n", "0"], stdin_text="hi.")
        self.assertEqual(code, 2)
        self.assertIn("--sentences", err)

    def test_table_from_stdin(self):
        code, out, _err = run(["table", "-"], stdin_text="a,b\n1,2\n")
        self.assertEqual(code, 0)
        self.assertIn("| a | b |", out)


class TestDedupeAndTemplate(unittest.TestCase):
    def test_dedupe_reports_count_on_stderr(self):
        code, out, err = run(
            ["dedupe", "-", "--key", "text"],
            stdin_text='{"text": "Hello"}\n{"text": "hello!"}\n')
        self.assertEqual(code, 0)
        self.assertEqual(out.count("\n"), 1)
        self.assertIn("removed 1 duplicate", err)

    def test_dedupe_bad_json_is_friendly_error(self):
        code, _out, err = run(["dedupe", "-"], stdin_text="not json\n")
        self.assertEqual(code, 1)
        self.assertIn("invalid JSONL", err)
        self.assertNotIn("Traceback", err)

    def test_template_render(self):
        code, out, _err = run(
            ["template", "Explain {topic}", "topic=malware"])
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), "Explain malware")

    def test_template_missing_variable_is_usage_error(self):
        code, _out, err = run(["template", "Explain {topic}"])
        self.assertEqual(code, 2)
        self.assertIn("missing variables: topic", err)

    def test_template_bad_pair_is_usage_error(self):
        code, _out, err = run(["template", "hi", "topic"])
        self.assertEqual(code, 2)
        self.assertIn("key=value", err)


if __name__ == "__main__":
    unittest.main()
