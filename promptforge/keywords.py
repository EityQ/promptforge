"""Keyword and key-phrase extraction by frequency with stopword removal."""

import re
from collections import Counter

from .summarize import STOPWORDS

_WORD = re.compile(r"[a-z][a-z0-9'-]*")


def _content_words(text):
    return [w for w in _WORD.findall(text.lower())
            if w not in STOPWORDS and len(w) > 2]


def extract_keywords(text, top_n=10, phrases=True):
    """Return [(term, count)] for single words and, optionally, bigrams."""
    words = _content_words(text)
    counts = Counter(words)
    if phrases:
        for first, second in zip(words, words[1:]):
            counts["%s %s" % (first, second)] += 1
    # Phrases need to repeat to be worth reporting.
    ranked = [(term, count) for term, count in counts.most_common()
              if " " not in term or count >= 2]
    return ranked[:top_n]
