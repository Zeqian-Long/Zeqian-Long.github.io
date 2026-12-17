#!/usr/bin/env python3
"""Set the footer "Last updated" date in the built site to a given date.

Usage: update_last_updated.py "Dec 17, 2026"
Rewrites both the rendered footer text and the embedded Next.js data
(lastUpdated / lastUpdatedByLocale) in every .html/.txt file of the site.
"""
import pathlib
import re
import sys

new_date = sys.argv[1]
DATE = r"[A-Z][a-z]{2} \d{1,2}, \d{4}"
Q = r'\\?"'  # a quote, optionally escaped (payload inside <script> strings)

DATE_RE = re.compile(DATE)
patterns = [
    # rendered footer: Last updated<!-- -->: <!-- -->Feb 7, 2026
    (re.compile(r"(Last updated<!-- -->: <!-- -->)" + DATE), lambda m: m.group(1) + new_date),
    # "lastUpdated":"Feb 7, 2026"
    (re.compile("(" + Q + "lastUpdated" + Q + ":" + Q + ")" + DATE), lambda m: m.group(1) + new_date),
    # "lastUpdatedByLocale":{"en":"Feb 7, 2026","zh":"..."} -> every date in the object
    (re.compile(Q + "lastUpdatedByLocale" + Q + r":\{[^{}]*\}"), lambda m: DATE_RE.sub(new_date, m.group(0))),
]

root = pathlib.Path(__file__).resolve().parents[2]
changed = []
for path in sorted(root.rglob("*")):
    if path.suffix not in (".html", ".txt") or ".git" in path.parts or "_next" in path.parts:
        continue
    text = path.read_text(encoding="utf-8")
    new = text
    for pat, repl in patterns:
        new = pat.sub(repl, new)
    if new != text:
        path.write_text(new, encoding="utf-8")
        changed.append(str(path.relative_to(root)))

print(f"Last updated -> {new_date}; changed {len(changed)} file(s)")
for c in changed:
    print("  " + c)
