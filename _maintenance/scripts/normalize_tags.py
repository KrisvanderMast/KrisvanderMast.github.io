"""Normalise tags in the post front matter.

Rules (see _maintenance/tags-report.md):
  * rename variants to the canonical spelling (RENAMES)
  * every post that has a 'Windows Azure...' tag also gets the broader tag 'Azure', placed BEFORE the first Windows Azure tag
Only single-line `tags: [...]` front matter is rewritten (all dasBlog posts use it); other styles are reported.

Usage:  python _maintenance\\scripts\\normalize_tags.py [--dry-run]
"""
import argparse
import json
import re
import sys

import yaml

from dasblog_common import POSTS

RENAMES = {
    "WindowsAzure": "Windows Azure",
    "WindowsAzureWebSites": "Windows Azure Web Sites",
    "Windows8": "Windows 8",
    "MicrosoftVirtualAcadamy": "Microsoft Virtual Academy",
    "Javascript": "JavaScript",
}
TAGS_LINE = re.compile(r"^tags:\s*(\[.*\])\s*$", re.M)


def transform(tags):
    out = []
    for raw in tags:
        # the old dasBlog category hierarchy 'ASP.NET|Grid controls' becomes two separate tags
        for t in (x.strip() for x in raw.split("|")):
            t = RENAMES.get(t, t)
            if t and t not in out:
                out.append(t)
    if "Azure" not in out:
        idx = next((i for i, t in enumerate(out) if t.startswith("Windows Azure")), None)
        if idx is not None:
            out.insert(idx, "Azure")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    changed, skipped = [], []
    for p in sorted(POSTS.glob("*.md")):
        raw = p.read_bytes().decode("utf-8")
        head = raw[:4000]
        m = TAGS_LINE.search(head)
        if not m:
            if re.search(r"^tags:\s*$", head, re.M):
                skipped.append(p.name)
            continue
        try:
            tags = yaml.safe_load(m.group(1))
        except Exception:
            skipped.append(p.name)
            continue
        new = transform([str(t) for t in tags])
        if new != tags:
            line = "tags: " + json.dumps(new, ensure_ascii=False)
            changed.append((p.name, tags, new))
            if not args.dry_run:
                p.write_bytes((raw[: m.start()] + line + raw[m.end():]).encode("utf-8"))
    for name, old, new in changed[:8]:
        print(name, old, "->", new)
    print(f"{'would change' if args.dry_run else 'changed'} {len(changed)} posts; skipped (block style) {skipped}")


if __name__ == "__main__":
    sys.exit(main())
