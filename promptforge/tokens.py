"""Rough token estimation without a model-specific tokenizer.

Rule of thumb for English text with BPE tokenizers: ~4 characters or
~0.75 words per token. Code and non-English text tokenise worse, so
this blends a character estimate with a word/punctuation estimate and
reports both. Good enough for budgeting, not for billing.
"""

import re

_WORD = re.compile(r"[A-Za-z0-9_]+|[^\sA-Za-z0-9_]")


def estimate_tokens(text):
    if not text:
        return 0
    char_estimate = len(text) / 4.0
    pieces = _WORD.findall(text)
    piece_estimate = sum(
        max(1, len(piece) / 4.0) if piece.isalnum() else 1
        for piece in pieces
    )
    return max(1, round((char_estimate + piece_estimate) / 2))


def estimate_cost(text, price_per_1k_tokens):
    """Estimated dollar cost of sending text at a given per-1k price."""
    return round(estimate_tokens(text) / 1000.0 * price_per_1k_tokens, 6)


def fits_context(text, context_limit, reserved_for_reply=0):
    return estimate_tokens(text) + reserved_for_reply <= context_limit


def chunk_text(text, max_tokens):
    """Split text into chunks that each estimate under max_tokens.

    Splits on paragraph, then sentence boundaries where possible.
    """
    if max_tokens <= 0:
        raise ValueError("max_tokens must be positive")
    units = []
    for paragraph in re.split(r"\n\s*\n", text.strip()):
        units.extend(re.split(r"(?<=[.!?])\s+", paragraph))
    chunks, current = [], ""
    for unit in units:
        candidate = (current + " " + unit).strip()
        if current and estimate_tokens(candidate) > max_tokens:
            chunks.append(current)
            current = unit
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks
