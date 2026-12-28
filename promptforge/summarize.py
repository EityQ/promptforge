"""Extractive summarizer: pick the sentences that carry the most signal.

Scores sentences by word frequency (minus stopwords), with a small
bonus for early sentences, then returns the winners in original order.
No model, no API key, runs anywhere.
"""

import re
from collections import Counter

STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "if", "of", "at", "by", "for",
    "with", "to", "in", "on", "is", "are", "was", "were", "be", "been",
    "it", "its", "this", "that", "these", "those", "as", "from", "has",
    "have", "had", "not", "no", "yes", "do", "does", "did", "will",
    "would", "can", "could", "should", "i", "you", "he", "she", "we",
    "they", "them", "his", "her", "their", "our", "your", "my", "me",
    "him", "us", "than", "then", "so", "such", "into", "over", "under",
    "about", "after", "before", "between", "through", "during", "each",
    "other", "some", "any", "only", "own", "same", "too", "very", "just",
}

_SENTENCE = re.compile(r"(?<=[.!?])\s+")
_WORD = re.compile(r"[a-z0-9']+")


def split_sentences(text):
    return [s.strip() for s in _SENTENCE.split(text.strip()) if s.strip()]


def summarize(text, max_sentences=3):
    sentences = split_sentences(text)
    if len(sentences) <= max_sentences:
        return " ".join(sentences)
    frequencies = Counter()
    for sentence in sentences:
        for word in _WORD.findall(sentence.lower()):
            if word not in STOPWORDS:
                frequencies[word] += 1
    scored = []
    for index, sentence in enumerate(sentences):
        words = [w for w in _WORD.findall(sentence.lower())
                 if w not in STOPWORDS]
        if not words:
            continue
        score = sum(frequencies[w] for w in words) / len(words)
        score *= 1.0 + 0.1 * (1.0 - index / len(sentences))  # lead bonus
        scored.append((score, index, sentence))
    best = sorted(scored, reverse=True)[:max_sentences]
    return " ".join(sentence for _score, _i, sentence in sorted(best, key=lambda x: x[1]))
