"""Deduplicate datasets (records, JSONL, CSV) with normalised keys.

Normalisation lowercases, collapses whitespace and strips punctuation
so near-identical rows that differ only in formatting still collapse.
"""

import csv
import hashlib
import io
import json
import re


def normalize(value):
    text = json.dumps(value, sort_keys=True, ensure_ascii=False) \
        if not isinstance(value, str) else value
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def dedupe_records(records, key=None):
    """Return (unique_records, removed_count), keeping first occurrences."""
    seen = set()
    unique = []
    for record in records:
        basis = record[key] if key and isinstance(record, dict) else record
        digest = hashlib.sha256(normalize(basis).encode()).hexdigest()
        if digest in seen:
            continue
        seen.add(digest)
        unique.append(record)
    return unique, len(records) - len(unique)


def dedupe_jsonl(text, key=None):
    records = [json.loads(line) for line in text.splitlines() if line.strip()]
    unique, removed = dedupe_records(records, key=key)
    output = "\n".join(json.dumps(r, ensure_ascii=False) for r in unique)
    return (output + "\n" if output else ""), removed


def dedupe_csv(text, key=None):
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None:
        return text, 0
    rows = list(reader)
    unique, removed = dedupe_records(rows, key=key)
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=reader.fieldnames)
    writer.writeheader()
    writer.writerows(unique)
    return buffer.getvalue(), removed
