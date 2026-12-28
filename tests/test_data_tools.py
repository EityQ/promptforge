import unittest

from promptforge import chatlog, dedupe, tables

CHAT = """[12:03] David: hey, did the build pass?
12:04 - Ana: yes, all green
David (12:05): nice
Ana joined the group
[12:06] David: nice
[12:06] David: nice
"""


class ChatlogTests(unittest.TestCase):
    def test_parse_and_clean(self):
        cleaned = chatlog.clean_chat_log(CHAT)
        self.assertIn("David: hey, did the build pass?", cleaned)
        self.assertIn("Ana: yes, all green", cleaned)
        self.assertNotIn("joined", cleaned)
        # Three consecutive identical messages collapse to one.
        self.assertEqual(cleaned.count("David: nice"), 1)

    def test_anonymize(self):
        cleaned = chatlog.clean_chat_log(CHAT, anonymize=True)
        self.assertNotIn("David", cleaned)
        self.assertIn("User1:", cleaned)


class DedupeTests(unittest.TestCase):
    def test_records_normalised(self):
        records = [{"text": "Hello world"}, {"text": "hello  world!"},
                   {"text": "Different"}]
        unique, removed = dedupe.dedupe_records(records, key="text")
        self.assertEqual((len(unique), removed), (2, 1))

    def test_jsonl(self):
        output, removed = dedupe.dedupe_jsonl(
            '{"a": 1}\n{"a": 1}\n{"a": 2}\n')
        self.assertEqual(removed, 1)
        self.assertEqual(output.count("\n"), 2)

    def test_csv(self):
        output, removed = dedupe.dedupe_csv("name,score\nAna,5\nAna,5\nBob,3\n")
        self.assertEqual(removed, 1)
        self.assertIn("Bob,3", output)


class TableTests(unittest.TestCase):
    def test_markdown_table_escapes_pipes(self):
        table = tables.markdown_table(["a", "b"], [["x|y", 2]])
        self.assertIn("x\\|y", table)
        self.assertIn("| a | b |", table)

    def test_table_from_csv(self):
        table = tables.table_from_csv("name,score\nAna,5\n")
        self.assertIn("| Ana | 5 |", table)

    def test_ragged_row_rejected(self):
        with self.assertRaises(ValueError):
            tables.markdown_table(["a", "b"], [["only-one"]])


if __name__ == "__main__":
    unittest.main()
