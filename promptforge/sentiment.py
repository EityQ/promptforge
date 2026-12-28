"""Lexicon-based sentiment analysis with negation and intensifier handling."""

import re

POSITIVE = {
    "good": 1, "great": 2, "excellent": 3, "amazing": 3, "awesome": 3,
    "love": 2, "loved": 2, "like": 1, "happy": 2, "best": 3, "perfect": 3,
    "fast": 1, "easy": 1, "helpful": 2, "thanks": 1, "thank": 1, "nice": 1,
    "cool": 1, "brilliant": 3, "fantastic": 3, "enjoy": 2, "win": 2,
    "success": 2, "smooth": 1, "reliable": 2, "impressive": 2, "glad": 1,
}

NEGATIVE = {
    "bad": 1, "terrible": 3, "awful": 3, "hate": 2, "hated": 2, "worst": 3,
    "broken": 2, "bug": 1, "slow": 1, "hard": 1, "difficult": 1, "fail": 2,
    "failed": 2, "error": 1, "crash": 2, "useless": 3, "stupid": 2,
    "annoying": 2, "frustrating": 2, "disappointed": 2, "poor": 1,
    "wrong": 1, "problem": 1, "issue": 1, "sucks": 2, "boring": 1,
    "expensive": 1, "confusing": 1, "waste": 2, "horrible": 3,
}

NEGATIONS = {"not", "no", "never", "don't", "doesn't", "didn't", "isn't",
             "aren't", "wasn't", "won't", "can't", "cannot", "n't"}
INTENSIFIERS = {"very": 1.5, "really": 1.5, "extremely": 2.0, "so": 1.3,
                "super": 1.5, "absolutely": 2.0, "totally": 1.5}


def analyze_sentiment(text):
    """Return score, label and the words that drove the decision."""
    words = re.findall(r"[a-z']+", text.lower())
    score = 0.0
    hits = []
    for index, word in enumerate(words):
        weight = POSITIVE.get(word, 0) - NEGATIVE.get(word, 0)
        if weight == 0:
            continue
        multiplier = 1.0
        window = words[max(0, index - 2):index]
        for previous in window:
            if previous in INTENSIFIERS:
                multiplier *= INTENSIFIERS[previous]
            if previous in NEGATIONS:
                multiplier *= -1
        contribution = weight * multiplier
        score += contribution
        hits.append({"word": word, "contribution": round(contribution, 2)})
    if score > 0.5:
        label = "positive"
    elif score < -0.5:
        label = "negative"
    else:
        label = "neutral"
    return {"score": round(score, 2), "label": label, "hits": hits}
