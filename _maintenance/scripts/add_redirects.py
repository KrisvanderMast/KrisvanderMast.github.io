"""Add jekyll-redirect-from entries so the old dasBlog URLs keep working.

For every old post the following dasBlog address forms are redirected to the new post:
  /PermaLink,guid,<guid>.aspx          /CommentView,guid,<guid>.aspx
  /<TitleCase>.aspx                    /<yyyy>/<MM>/<dd>/<TitleCase>.aspx
The paths get a trailing slash on purpose: jekyll-redirect-from then writes <path>/index.html, which GitHub Pages
serves reliably (an '.aspx' file would be downloaded instead of shown).

Usage:
    python _maintenance\\scripts\\add_redirects.py --dry-run --only hello-world,attaching-a-mdf   # show what would be added
    python _maintenance\\scripts\\add_redirects.py --only hello-world,attaching-a-mdf
    python _maintenance\\scripts\\add_redirects.py --all
    python _maintenance\\scripts\\add_redirects.py --remove
"""
import argparse
import re
import sys
from collections import defaultdict

from dasblog_common import POSTS, load_current_posts, load_old_entries
from reconvert_posts import dasblog_slug

BLOCK_RE = re.compile(r"^redirect_from:\r?\n(?:[ \t]+- .*\r?\n?)+", re.M)


def old_paths(entry):
    guid, title, d = entry["guid"], entry["title"], entry["created"]
    slug = dasblog_slug(title)
    paths = [f"/PermaLink,guid,{guid}.aspx", f"/CommentView,guid,{guid}.aspx"]
    if slug:
        paths += [f"/{slug}.aspx", f"/{d:%Y}/{d:%m}/{d:%d}/{slug}.aspx"]
    return [p + "/" for p in paths]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--only")
    ap.add_argument("--remove", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    wanted = [s.strip() for s in args.only.split(",")] if args.only else None
    entries, current = load_old_entries(), load_current_posts()

    owners = defaultdict(list)
    for guid, e in entries.items():
        for p in old_paths(e):
            owners[p.lower()].append(guid)
    clashes = {p for p, g in owners.items() if len(g) > 1}

    changed = 0
    for guid, e in entries.items():
        path = current.get(guid)
        if not path or (wanted and not any(w in path.name for w in wanted)) or not (args.all or wanted or args.remove):
            continue
        paths = [p for p in old_paths(e) if p.lower() not in clashes]
        raw = path.read_bytes().decode("utf-8")
        crlf = "\r\n" in raw
        text = raw.replace("\r\n", "\n")
        text = BLOCK_RE.sub("", text, count=1)
        if not args.remove:
            block = "redirect_from:\n" + "".join(f"  - {p}\n" for p in paths)
            text = re.sub(r"^(guid:.*\n)", lambda m: m.group(1) + block, text, count=1, flags=re.M)
        if args.dry_run:
            print(path.name, *paths, sep="\n    ")
            continue
        path.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))
        changed += 1
    print(f"{'would update' if args.dry_run else 'updated'} {changed} posts; {len(clashes)} clashing paths skipped")


if __name__ == "__main__":
    sys.exit(main())
