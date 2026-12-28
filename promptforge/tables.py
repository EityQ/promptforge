"""Generate Markdown tables from rows, CSV text or dicts."""

import csv
import io


def _escape(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def markdown_table(headers, rows, alignments=None):
    """alignments: optional list of 'left' | 'center' | 'right' per column."""
    headers = [str(h) for h in headers]
    if alignments is None:
        alignments = ["left"] * len(headers)
    if len(alignments) != len(headers):
        raise ValueError("alignments must match the number of columns")
    separators = {"left": "---", "center": ":---:", "right": "---:"}
    lines = [
        "| " + " | ".join(_escape(h) for h in headers) + " |",
        "| " + " | ".join(separators[a] for a in alignments) + " |",
    ]
    for row in rows:
        cells = [_escape(cell) for cell in row]
        if len(cells) != len(headers):
            raise ValueError("row has %d cells, expected %d"
                             % (len(cells), len(headers)))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def table_from_csv(text, alignments=None):
    rows = list(csv.reader(io.StringIO(text.strip())))
    if not rows:
        return ""
    return markdown_table(rows[0], rows[1:], alignments)


def table_from_dicts(records, columns=None):
    if not records:
        return ""
    columns = columns or list(records[0].keys())
    rows = [[record.get(column, "") for column in columns]
            for record in records]
    return markdown_table(columns, rows)
