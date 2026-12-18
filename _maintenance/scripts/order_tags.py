"""Reorder the tags of every post from broad to specific.

Rule: tags are grouped by their 'root' (the shortest tag in the same post that is a word-prefix of them, e.g. 'Azure' -> 'Azure Portal',
'Visual Studio' -> 'Visual Studio 2010'). Groups are ordered by how popular the root tag is across the whole blog (broad topics are used
most), the root comes first, then its more specific variants, then ties alphabetically.

Usage:  python _maintenance\\scripts\\order_tags.py [--dry-run]
"""
import argparse
import json
import re
import sys
from collections import Counter

import yaml

from dasblog_common import POSTS

TAGS_LINE = re.compile(r"^tags:\s*(\[.*\])\s*$", re.M)


def is_child(t, base):
    return t != base and t.lower().startswith((base.lower() + " ", base.lower() + "|"))


def order(tags, uses):
    def root(t):
        bases = [b for b in tags if is_child(t, b)]
        return min(bases, key=len) if bases else t

    return sorted(tags, key=lambda t: (-uses[root(t)], root(t).lower(), t != root(t), len(t), t.lower()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    files, uses = {}, Counter()
    for p in sorted(POSTS.glob("*.md")):
        raw = p.read_bytes().decode("utf-8")
        m = TAGS_LINE.search(raw[:4000])
        if not m:
            continue
        tags = [str(t) for t in yaml.safe_load(m.group(1)) or []]
        files[p] = (raw, m, tags)
        uses.update(tags)
    changed = 0
    shown = 0
    for p, (raw, m, tags) in files.items():
        new = order(tags, uses)
        if new == tags:
            continue
        changed += 1
        if shown < 8:
            print(p.name[:60], tags, "->", new)
            shown += 1
        if not args.dry_run:
            p.write_bytes((raw[: m.start()] + "tags: " + json.dumps(new, ensure_ascii=False) + raw[m.end():]).encode("utf-8"))
    print(f"{'would reorder' if args.dry_run else 'reordered'} {changed} of {len(files)} posts")


if __name__ == "__main__":
    sys.exit(main())
