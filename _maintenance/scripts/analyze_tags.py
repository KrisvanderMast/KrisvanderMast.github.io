"""Inventory all tags used in the posts and cluster the ones that look like variants of each other.

Usage:  python _maintenance\\scripts\\analyze_tags.py
Output: _maintenance\\tags-report.md
"""
import difflib
import re
import sys
from collections import Counter, defaultdict

import yaml

from dasblog_common import POSTS, REPO, split_post

OUT = REPO / "_maintenance" / "tags-report.md"


def norm(tag: str) -> str:
    t = tag.lower().replace("&", "and").replace("#", "sharp").replace("+", "plus")
    t = re.sub(r"[^a-z0-9]+", "", t)
    if t.endswith("s") and len(t) > 4 and not t.endswith("ss"):
        t = t[:-1]
    return t


def read_tags(path):
    front, _ = split_post(path)
    if not front:
        return []
    try:
        data = yaml.safe_load(front) or {}
    except Exception:
        return []
    raw = data.get("tags") or data.get("categories") or []
    if isinstance(raw, str):
        raw = re.split(r"[,;]", raw)
    return [str(t).strip() for t in raw if str(t).strip()]


def main():
    uses, posts = Counter(), defaultdict(list)
    for p in sorted(POSTS.glob("*.md")):
        for t in read_tags(p):
            uses[t] += 1
            posts[t].append(p.name)
    tags = sorted(uses)
    print(f"{len(tags)} distinct tags, {sum(uses.values())} uses, {len(posts_with := {n for v in posts.values() for n in v})} posts tagged")

    # cluster by normalised key, then merge clusters whose keys are very similar
    by_key = defaultdict(list)
    for t in tags:
        by_key[norm(t)].append(t)
    exact = sorted([sorted(v, key=lambda t: (-uses[t], t)) for v in by_key.values() if len(v) > 1], key=lambda g: -sum(uses[t] for t in g))

    # near misses (typos): similar spelling, same digits, not already an exact variant
    keys = sorted(by_key)
    typos = []
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            if len(a) > 5 and abs(len(a) - len(b)) <= 2 and re.sub(r"\D", "", a) == re.sub(r"\D", "", b) \
                    and difflib.SequenceMatcher(None, a, b).ratio() >= 0.9:
                typos.append(sorted(by_key[a] + by_key[b], key=lambda t: (-uses[t], t)))

    # families: a tag that is the word-prefix of several other tags (e.g. 'Visual Studio' -> 'Visual Studio 2010')
    families = {}
    for base in tags:
        kids = [t for t in tags if t != base and t.lower().startswith(base.lower() + " ")]
        if len(kids) >= 2:
            families[base] = kids

    groups = exact
    piped = [t for t in tags if "|" in t]
    singles = [t for t in tags if uses[t] == 1]

    L = ["# Tag overview", "",
         f"* **{len(tags)} distinct tags**, {sum(uses.values())} tag uses, on {len(posts_with)} posts.",
         f"* **{len(exact)} groups of the same tag spelled differently** (case, spacing, punctuation, plural) - safe to merge.",
         f"* **{len(typos)} possible typos / near duplicates** - needs your eye.",
         f"* **{len(families)} tag families** (e.g. `Visual Studio` + `Visual Studio 2010`) - probably intentional, listed for information.",
         f"* **{len(piped)} tags contain a `|`** (the old dasBlog category hierarchy, e.g. `ASP.NET|Grid controls`).",
         f"* **{len(singles)} tags are used only once.**", "",
         "## 1. Same tag, different spelling (suggest merging)", "",
         "The first tag of each group is the most used one and my suggestion for the canonical spelling. "
         "Already merged by `normalize_tags.py`: `WindowsAzure` -> `Windows Azure`, `WindowsAzureWebSites` -> `Windows Azure Web Sites`, "
         "`Windows8` -> `Windows 8`, `MicrosoftVirtualAcadamy` -> `Microsoft Virtual Academy`; posts with a `Windows Azure...` tag also got `Azure` in front. "
         "An empty table below means nothing is left to merge.", "",
         "| # | Suggested tag | Variants (uses) | Total |", "|---|---|---|---|"]
    for n, g in enumerate(groups, 1):
        L.append(f"| {n} | **{g[0]}** | " + ", ".join(f"`{t}` ({uses[t]})" for t in g) + f" | {sum(uses[t] for t in g)} |")
    L += ["", "## 1b. Possible typos / near duplicates", "", "| Tags (uses) |", "|---|"]
    for g in typos:
        L.append("| " + ", ".join(f"`{t}` ({uses[t]})" for t in g) + " |")
    L += ["", "## 1c. Tag families (for information)", "", "| Base tag | Related tags |", "|---|---|"]
    for base, kids in sorted(families.items(), key=lambda kv: -len(kv[1])):
        L.append(f"| `{base}` ({uses[base]}) | " + ", ".join(f"`{k}` ({uses[k]})" for k in kids) + " |")
    L += ["", "## 2. Tags with a pipe (old hierarchy)", "", "| Tag | Uses | Proposed split |", "|---|---|---|"]
    for t in piped:
        L.append(f"| `{t}` | {uses[t]} | " + " + ".join(f"`{x.strip()}`" for x in t.split("|")) + " |")
    L += ["", "## 3. All tags by usage", "", "| Tag | Uses |", "|---|---|"]
    for t, c in sorted(uses.items(), key=lambda kv: (-kv[1], kv[0].lower())):
        L.append(f"| {t} | {c} |")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"clusters={len(groups)} piped={len(piped)} singles={len(singles)} -> {OUT}")
    for g in groups[:25]:
        print("  ", " | ".join(f"{t}({uses[t]})" for t in g))


if __name__ == "__main__":
    sys.exit(main())
