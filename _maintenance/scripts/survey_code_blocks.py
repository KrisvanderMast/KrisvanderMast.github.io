"""Survey code-like markup in the original dasBlog entries."""
import re
from collections import Counter

from bs4 import BeautifulSoup

from dasblog_common import load_old_entries

SIGNS = {
    "pre": lambda s: s.find("pre"),
    "code": lambda s: s.find("code"),
    "font-color": lambda s: s.find("font", color=True),
    "span-style-color": lambda s: [t for t in s.find_all("span", style=True) if "color" in t["style"].lower()],
    "div-csharpcode/wl-code": lambda s: s.find(class_=re.compile(r"csharpcode|wlWriterEditableSmartContent|code", re.I)),
    "table-code-ish": lambda s: [t for t in s.find_all("table") if re.search(r"[{};]|</?\w+>", t.get_text())],
    "textarea": lambda s: s.find("textarea"),
    "blockquote": lambda s: s.find("blockquote"),
}


def main():
    entries = load_old_entries()
    hits = Counter()
    per = {}
    for g, e in entries.items():
        soup = BeautifulSoup(e["html"], "html.parser")
        flags = [name for name, fn in SIGNS.items() if fn(soup)]
        per[g] = flags
        for f in flags:
            hits[f] += 1
    for k, v in hits.most_common():
        print(f"{k:28} {v}")
    print("posts with at least one code-ish sign:", sum(1 for f in per.values() if f))
    ex = [(entries[g]["created"].date(), entries[g]["title"], f) for g, f in per.items() if "pre" in f][:5]
    for x in ex:
        print(x)


if __name__ == "__main__":
    main()
