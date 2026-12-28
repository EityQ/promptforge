import unittest

from promptforge import keywords, sentiment, summarize

ARTICLE = (
    "Malware researchers track new ransomware families every week. "
    "Ransomware groups keep changing their encryption methods to avoid detection. "
    "The weather in Bucharest was mild on Monday. "
    "Detection tools now watch for ransomware behaviour instead of file hashes. "
    "A local bakery won an award for its bread. "
    "Researchers say behaviour-based detection catches ransomware earlier."
)


class SummarizeTests(unittest.TestCase):
    def test_summary_keeps_core_topic(self):
        summary = summarize.summarize(ARTICLE, max_sentences=2)
        self.assertIn("ransomware", summary.lower())
        self.assertNotIn("bakery", summary.lower())

    def test_short_text_returned_whole(self):
        self.assertEqual(summarize.summarize("One sentence only.", 3),
                         "One sentence only.")


class SentimentTests(unittest.TestCase):
    def test_positive(self):
        result = sentiment.analyze_sentiment("This tool is great and really helpful")
        self.assertEqual(result["label"], "positive")

    def test_negative_with_negation(self):
        result = sentiment.analyze_sentiment("This is not good, it keeps crashing")
        self.assertEqual(result["label"], "negative")

    def test_neutral(self):
        result = sentiment.analyze_sentiment("The file has twelve lines")
        self.assertEqual(result["label"], "neutral")


class KeywordTests(unittest.TestCase):
    def test_top_keyword(self):
        terms = keywords.extract_keywords(ARTICLE, top_n=5)
        self.assertTrue(any("ransomware" in term for term, _c in terms))
        self.assertNotIn("the", [term for term, _c in terms])


if __name__ == "__main__":
    unittest.main()
