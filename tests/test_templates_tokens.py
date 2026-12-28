import os
import tempfile
import unittest

from promptforge import templates, tokens


class TemplateTests(unittest.TestCase):
    def test_render_and_variables(self):
        template = templates.Template("greet", "Hello {name}, welcome to {place}.")
        self.assertEqual(template.variables, ["name", "place"])
        self.assertEqual(template.render(name="David", place="GitHub"),
                         "Hello David, welcome to GitHub.")

    def test_missing_variable_raises(self):
        template = templates.Template("greet", "Hello {name}")
        with self.assertRaises(KeyError):
            template.render()

    def test_store_round_trip(self):
        store = templates.TemplateStore()
        store.add(templates.Template("a", "Write about {topic}"))
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "templates.json")
            store.save(path)
            loaded = templates.TemplateStore(path)
            self.assertEqual(loaded.names(), ["a"])
            self.assertEqual(loaded.render("a", topic="malware"),
                             "Write about malware")


class TokenTests(unittest.TestCase):
    def test_empty_is_zero(self):
        self.assertEqual(tokens.estimate_tokens(""), 0)

    def test_estimate_in_sane_range(self):
        text = "The quick brown fox jumps over the lazy dog. " * 10
        estimate = tokens.estimate_tokens(text)
        # ~90 words should land somewhere around 90-140 tokens.
        self.assertTrue(70 <= estimate <= 160, estimate)

    def test_chunking_respects_budget(self):
        text = " ".join("Sentence number %d is here." % i for i in range(40))
        chunks = tokens.chunk_text(text, max_tokens=30)
        self.assertGreater(len(chunks), 1)
        for chunk in chunks:
            self.assertLessEqual(tokens.estimate_tokens(chunk), 40)


if __name__ == "__main__":
    unittest.main()
