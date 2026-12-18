"""Survey every URL in the original dasBlog entries and classify it."""
import re
from collections import Counter, defaultdict
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from dasblog_common import load_old_entries


def classify(url: str) -> str:
    u = url.strip()
    if not u:
        return "empty"
    low = u.lower()
    if low.startswith(("mailto:", "javascript:", "#", "tel:", "file:")):
        return low.split(":")[0] if ":" in low else "anchor"
    if "binary/" in low:
        return "binary"
    if re.search(r"(permalink|commentview|default),?\s*guid", low) or re.search(r"/\d{4}/\d\d/\d\d/.+\.aspx", low):
        host = urlparse(u).netloc.lower()
        if not host or "krisvandermast" in host or "vaha" in host:
            return "dasblog-internal"
    if low.startswith(("http://", "https://", "ftp://", "//")):
        host = urlparse(u if "//" in u else "http://" + u).netloc.lower()
        if "krisvandermast" in host:
            return "own-site-other"
        return "external"
    return "relative-other"


def main():
    entries = load_old_entries()
    counts = Counter()
    examples = defaultdict(list)
    for e in entries.values():
        soup = BeautifulSoup(e["html"], "html.parser")
        for tag in soup.find_all(True):
            for attr in ("href", "src", "background", "data"):
                if tag.has_attr(attr):
                    c = classify(tag[attr])
                    counts[(tag.name, c)] += 1
                    if len(examples[c]) < 12:
                        examples[c].append(f"{e['created']:%Y-%m-%d} <{tag.name} {attr}> {tag[attr][:140]}")
    print(f"entries: {len(entries)}")
    for k, v in sorted(counts.items(), key=lambda kv: -kv[1]):
        print(k, v)
    for c in ("dasblog-internal", "own-site-other", "relative-other", "binary"):
        print(f"\n== {c}")
        for x in examples[c]:
            print("  ", x)


if __name__ == "__main__":
    main()
