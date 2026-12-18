"""Show code-like paragraphs that sit outside <pre>/monospace markup in the old HTML."""
import re

from bs4 import BeautifulSoup

from dasblog_common import load_old_entries
from scan_code_candidates import CODEY, mono_tags


def main():
    for g, e in load_old_entries().items():
        soup = BeautifulSoup(e["html"], "html.parser")
        for t in mono_tags(soup):
            t.decompose()
        text = soup.get_text("\n")
        hits = CODEY.findall(text)
        if len(hits) >= 3:
            lines = [l.strip() for l in text.splitlines() if CODEY.search(l)][:4]
            print(f"{e['created']:%Y-%m-%d} {e['title'][:70]}")
            for l in lines:
                print("      ", l[:110])


if __name__ == "__main__":
    main()
