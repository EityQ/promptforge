"""Clean exported chat logs into usable plain text.

Handles the common shapes: "[12:03] David: hi", "12:03 - David: hi",
"David (12:03): hi", plus system lines that should be dropped.
"""

import re

_LINE = re.compile(
    r"^(?:\[?\d{1,2}:\d{2}(?::\d{2})?(?:\s*[AP]M)?\]?\s*[-–]?\s*)?"
    r"(?P<user>[A-Za-z0-9_ .'-]{1,40}?)(?:\s*\(\d{1,2}:\d{2}\))?\s*:\s*(?P<text>.*)$")

_SYSTEM_HINTS = ("joined the", "left the", "changed the subject",
                 "created group", "added you", "messages are encrypted",
                 "missed voice call", "missed video call")


def parse_chat_log(text):
    """Return list of {user, text} messages; continuation lines are merged."""
    messages = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if any(hint in line.lower() for hint in _SYSTEM_HINTS):
            continue
        match = _LINE.match(line)
        if match and match.group("text"):
            messages.append({"user": match.group("user").strip(),
                             "text": match.group("text").strip()})
        elif messages:
            messages[-1]["text"] += "\n" + line
    return messages


def clean_chat_log(text, anonymize=False, drop_consecutive_dupes=True):
    """Render a cleaned 'User: text' transcript."""
    messages = parse_chat_log(text)
    aliases = {}
    lines = []
    previous = None
    for message in messages:
        user = message["user"]
        if anonymize:
            if user not in aliases:
                aliases[user] = "User%d" % (len(aliases) + 1)
            user = aliases[user]
        rendered = "%s: %s" % (user, message["text"])
        if drop_consecutive_dupes and rendered == previous:
            continue
        lines.append(rendered)
        previous = rendered
    return "\n".join(lines)
