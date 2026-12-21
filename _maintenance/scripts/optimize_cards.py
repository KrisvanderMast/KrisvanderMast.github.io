"""Convert photo-based post cards (images\\*-card.png over 300 KB) to JPEG q82 and point the posts at them.

  python _maintenance\\scripts\\optimize_cards.py            dry run
  python _maintenance\\scripts\\optimize_cards.py --apply    write the .jpg files, update references, delete the .png files

Flat-colour cards stay PNG (they are small and JPEG would blur their text edges).
"""
import glob
import os
import sys

from PIL import Image

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
IMAGES = os.path.join(REPO, "images")
THRESHOLD = 300 * 1024
QUALITY = 82
TEXT_EXT = (".md", ".markdown", ".html", ".yml", ".json")
SKIP_DIRS = {".git", "images", "_maintenance", "_site"}


def text_files():
    for root, dirs, files in os.walk(REPO):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f.lower().endswith(TEXT_EXT):
                yield os.path.join(root, f)


def main():
    apply = "--apply" in sys.argv
    cards = [f for f in glob.glob(os.path.join(IMAGES, "*-card.png")) if os.path.getsize(f) > THRESHOLD]
    names = {os.path.basename(f): os.path.basename(f)[:-4] + ".jpg" for f in cards}
    before = sum(os.path.getsize(f) for f in cards)
    after = 0
    for f in cards:
        jpg = f[:-4] + ".jpg"
        if apply:
            Image.open(f).convert("RGB").save(jpg, quality=QUALITY, optimize=True, progressive=True)
            after += os.path.getsize(jpg)
            os.remove(f)
        else:
            print("would convert", os.path.basename(f), os.path.getsize(f) // 1024, "KB")
    changed = 0
    for p in text_files():
        t = open(p, encoding="utf-8", newline="").read()
        new = t
        for old, jpg in names.items():
            new = new.replace("/images/" + old, "/images/" + jpg)
        if new != t:
            changed += 1
            if apply:
                open(p, "w", encoding="utf-8", newline="").write(new)
    print("cards:", len(cards), "| files referencing them:", changed,
          "| %.1f MB -> %.1f MB" % (before / 1048576, after / 1048576) if apply else "")


if __name__ == "__main__":
    main()
