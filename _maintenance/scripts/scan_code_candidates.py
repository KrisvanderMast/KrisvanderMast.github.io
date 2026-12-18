"""Find code-like fragments in the old dasBlog HTML that are not in <pre>, to see what the converter must handle."""
import re
from collections import Counter, defaultdict

from bs4 import BeautifulSoup

from dasblog_common import load_old_entries

MONO = re.compile(r"courier|consolas|monospace|lucida console|monaco|menlo", re.I)
CODEY = re.compile(r"[{};]\s*$|^\s*(using |public |private |protected |void |SELECT |INSERT |UPDATE |DELETE |CREATE |Dim |Imports |<%|</?asp:|function |var |namespace |class |if ?\(|for ?\(|foreach|return )", re.I | re.M)


def mono_tags(soup):
    out = []
    for t in soup.find_all(True):
        style = t.get("style", "")
        face = t.get("face", "")
        fam = re.search(r"font-family\s*:\s*([^;]+)", style, re.I)
        if (fam and MONO.search(fam.group(1))) or MONO.search(face) or t.name in ("tt", "code", "pre", "kbd", "samp"):
            out.append(t)
    return out


def main():
    entries = load_old_entries()
    kinds = Counter()
    posts = defaultdict(set)
    samples = {}
    for g, e in entries.items():
        soup = BeautifulSoup(e["html"], "html.parser")
        for t in mono_tags(soup):
            style = t.get("style", "")
            k = f"<{t.name}> mono"
            kinds[k] += 1
            posts[k].add(e["title"])
            samples.setdefault(k, (str(e["created"].date()), e["title"], str(t)[:300]))
        text = soup.get_text("\n")
        if len(CODEY.findall(text)) >= 3:
            kinds["codey-text(>=3 hits)"] += 1
            posts["codey-text(>=3 hits)"].add(e["title"])
    for k, v in kinds.most_common():
        print(f"{k:28} elements={v:4} posts={len(posts[k])}")
    print()
    for k, s in samples.items():
        print(k, s)


if __name__ == "__main__":
    main()
