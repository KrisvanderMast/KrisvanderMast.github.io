"""Verify the dasBlog permalink rule against the real own-site links found in the old posts (case-sensitive)."""
import re

from bs4 import BeautifulSoup

from dasblog_common import load_old_entries
from reconvert_posts import dasblog_slug

entries = load_old_entries()
slugs = {dasblog_slug(e["title"]) for e in entries.values()}
seen, ok, bad = set(), 0, []
for e in entries.values():
    for a in BeautifulSoup(e["html"], "html.parser").find_all("a", href=True):
        m = re.match(r"https?://(?:blog|www)\.krisvandermast\.com/(?:\d{4}/\d\d/\d\d/)?([A-Za-z0-9]+)\.aspx", a["href"])
        if m and m.group(1) not in seen and m.group(1).lower() not in ("default", "about"):
            seen.add(m.group(1))
            if m.group(1) in slugs:
                ok += 1
            else:
                bad.append(m.group(1))
print("exact matches:", ok, "no match:", len(bad))
print(bad[:15])
