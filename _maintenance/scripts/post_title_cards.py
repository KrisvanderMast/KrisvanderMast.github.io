"""Per-post title cards: the topic colour and icon of topic_cards.py plus the post's own title, so every post gets a unique image.

  python _maintenance\\scripts\\post_title_cards.py            dry run
  python _maintenance\\scripts\\post_title_cards.py --apply    render images\\posts\\<post>.png and point the posts at them

Only posts that still use a generic images\\topics card are touched (event cards and custom images are left alone).
"""
import html
import os
import re
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
import topic_cards as tc  # noqa: E402

W, H, SS, WHITE = tc.W, tc.H, tc.SS, tc.WHITE
OUT = os.path.join(tc.IMAGES, "posts")
_icon_cache = {}


def icon(spec, color, size):
    k = (str(spec), color, size)
    if k not in _icon_cache:
        _icon_cache[k] = tc.icon_image(spec, color, size)
    return _icon_cache[k]


def render(topic, title, year, out_path):
    key, label, bg, fg, ic, _ = topic
    card = tc.gradient(bg)
    d = ImageDraw.Draw(card)
    icons = ic if isinstance(ic, list) else [(ic, fg)] if ic else []
    x0 = 100
    if icons:
        cx, cy, r = 100 + 150, H // 2, 150
        overlay = Image.new("RGBA", card.size, (0, 0, 0, 0))
        solid = any(s.startswith("img:") for s, _ in icons)
        ImageDraw.Draw(overlay).ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS],
                                        fill=(255, 255, 255, 255) if solid else (255, 255, 255, 28) if fg == WHITE else (0, 0, 0, 22))
        card.alpha_composite(overlay)
        isz = 200 if len(icons) == 1 else 112
        if solid:
            isz = 190
        for i, (spec, col) in enumerate(icons):
            im = icon(spec, col, isz)
            ox = cx - isz // 2 if len(icons) == 1 else cx - isz - 4 + i * (isz + 8)
            card.alpha_composite(im, (ox * SS, (cy - im.height // (2 * SS)) * SS))
        x0 = 100 + 300 + 50
    maxw = (W - x0 - 100) * SS
    size = 66
    while True:
        f = tc.font("segoeuib.ttf", size)
        lines = tc.wrap(title, f, maxw)
        if (len(lines) * size * 1.22 <= 400 and len(lines) <= 5) or size <= 32:
            break
        size -= 2
    lh = size * 1.22
    block = lh * len(lines)
    y = H / 2 - block / 2 - 10
    for l in lines:
        d.text((x0 * SS, y * SS), l, font=f, fill=fg)
        y += lh
    soft = (235, 235, 235) if fg == WHITE else (60, 60, 60)
    d.text((x0 * SS, 56 * SS), (label + "  |  " + year).upper(), font=tc.font("segoeuib.ttf", 24), fill=soft)
    os.makedirs(OUT, exist_ok=True)
    card.convert("RGB").resize((W, H), Image.LANCZOS).save(out_path, optimize=True)


def main():
    apply = "--apply" in sys.argv
    n = 0
    for p, txt, m, fm, tags in tc.posts():
        img = fm.get("image") or {}
        path = img.get("path", "") if isinstance(img, dict) else ""
        if path.startswith("/images/topics/"):
            t = next((x for x in tc.TOPICS if x[0] == os.path.basename(path)[:-4]), None)
        elif path.startswith("/images/posts/"):  # already a title card: re-render with the current layout
            t = tc.topic_for(tags)
        else:
            continue
        if not t:
            continue
        title = html.unescape(str(fm.get("title"))).strip()
        slug = os.path.splitext(os.path.basename(p))[0]
        slug = re.sub(r"[^A-Za-z0-9._-]+", "-", slug)[:110]
        year = os.path.basename(p)[:4]
        n += 1
        if apply:
            render(t, title, year, os.path.join(OUT, slug + ".png"))
            alt = title.replace('"', "'")
            new = re.sub(r"(image:\r?\n  path: )/images/topics/[^\r\n]+(\r?\n  alt: )\"[^\"]*\"",
                         lambda mm: mm.group(1) + "/images/posts/" + slug + ".png" + mm.group(2) + '"' + alt + '"', txt, count=1)
            open(p, "w", encoding="utf-8", newline="").write(new)
    print(("rendered " if apply else "would render ") + str(n) + " cards")


if __name__ == "__main__":
    main()
