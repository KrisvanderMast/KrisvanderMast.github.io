"""Audit the dasBlog binary files against the current images/ folder.

Reports files that are missing, name collisions with different content, and
names that contain characters problematic in URLs.
"""
import hashlib
import json
import re
from collections import defaultdict
from urllib.parse import unquote

from bs4 import BeautifulSoup

from dasblog_common import IMAGES, OLD_BLOG, load_old_entries


def md5(path):
    return hashlib.md5(path.read_bytes()).hexdigest()


def main():
    old_files = [p for p in (OLD_BLOG / "binary").rglob("*") if p.is_file()]
    by_name = defaultdict(list)
    for p in old_files:
        by_name[p.name].append(p)

    cur = {p.name: p for p in IMAGES.iterdir() if p.is_file()}
    cur_hash = {}

    collisions, missing, ok, different = [], [], 0, []
    for name, paths in by_name.items():
        hashes = {md5(p) for p in paths}
        if len(hashes) > 1:
            collisions.append((name, [str(p.relative_to(OLD_BLOG / "binary")) for p in paths]))
        if name in cur:
            h = cur_hash.setdefault(name, md5(cur[name]))
            if h in hashes:
                ok += 1
            else:
                different.append(name)
        else:
            missing.append((name, [str(p.relative_to(OLD_BLOG / "binary")) for p in paths]))

    print(f"old binary files: {len(old_files)}, unique names: {len(by_name)}")
    print(f"present with identical content: {ok}")
    print(f"present but content differs: {len(different)}")
    print(f"missing from images/: {len(missing)}")
    print(f"same name, different content inside old blog: {len(collisions)}")
    print("\n-- missing sample")
    for n, ps in missing[:40]:
        print("  ", n, ps[:1])
    print("\n-- collisions")
    for n, ps in collisions[:20]:
        print("  ", n, ps)
    print("\n-- differ")
    for n in different[:20]:
        print("  ", n)

    # which URLs do posts actually reference?
    refs = defaultdict(set)
    for e in load_old_entries().values():
        soup = BeautifulSoup(e["html"], "html.parser")
        for tag in soup.find_all(True):
            for attr in ("href", "src", "data"):
                u = tag.get(attr)
                if u and "binary/" in u.lower():
                    rel = unquote(re.split(r"binary/", u, flags=re.I)[1].split("?")[0])
                    refs[rel].add(e["title"])
    unresolved = [r for r in refs if not (OLD_BLOG / "binary" / r.replace("/", "\\")).exists()]
    print(f"\nreferenced binary paths: {len(refs)}; not found in old binary folder: {len(unresolved)}")
    for r in unresolved[:20]:
        print("  ", r, list(refs[r])[:1])
    json.dump({"missing": missing, "collisions": collisions}, open(IMAGES.parent / "_maintenance" / "image_audit.json", "w"), indent=1)


if __name__ == "__main__":
    main()
