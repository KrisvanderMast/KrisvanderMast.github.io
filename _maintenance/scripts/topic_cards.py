"""Topic cards: a branded 1200x630 image per technology / theme, for posts that have no dedicated image.

  python _maintenance\\scripts\\topic_cards.py            dry run: shows how many posts each topic would get
  python _maintenance\\scripts\\topic_cards.py --render   (re)create the topic cards in images\\topics\\
  python _maintenance\\scripts\\topic_cards.py --apply    render + add `image:` front matter to posts without an image

The first matching topic in TOPICS wins, so list specific technologies before generic themes.
Brand icons come from Simple Icons (images\\logos\\icons\\*.svg), glyphs from the Segoe Icons font.
"""
import glob
import os
import re
import sys
from collections import Counter, defaultdict

import yaml
from PIL import Image, ImageDraw, ImageFont

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
IMAGES = os.path.join(REPO, "images")
ICONS = os.path.join(IMAGES, "logos", "icons")
OUT = os.path.join(IMAGES, "topics")
W, H, SS = 1200, 630, 3
WHITE, DARK = (255, 255, 255), (28, 28, 30)

# key, label, background, text/icon colour, icon ("si:<slug>" | "glyph:<hex>" | None), tags (lower case)
TOPICS = [
    ("ingress", "Ingress", (10, 16, 28), WHITE, [("si:ingress", (84, 190, 255))], ["ingress"]),
    # combos: both tags must be present; icon is a list of (spec, colour) drawn side by side
    ("dnn", "DNN (DotNetNuke)", (38, 38, 44), WHITE, "img:dnn.png", ["dnn"]),
    ("orchard", "Orchard CMS", (46, 140, 88), WHITE, "img:orchard.png", ["orchard"]),
    ("python-powerbi", "Python & Power BI", (48, 105, 152), WHITE, [("si:python", WHITE), ("si:powerbi", (242, 200, 17))],
     [("python", "power bi")]),
    ("python-jekyll", "Python & Jekyll", (48, 105, 152), WHITE, [("si:python", WHITE), ("si:jekyll", WHITE)],
     [("python", "jekyll")]),
    ("python", "Python", (48, 105, 152), WHITE, "si:python", ["python"]),
    ("powerbi", "Power BI", (242, 200, 17), DARK, "si:powerbi", ["power bi"]),
    ("jekyll", "Jekyll", (204, 0, 0), WHITE, "si:jekyll", ["jekyll"]),
    ("ai", "AI & Bots", (84, 48, 168), WHITE, "glyph:E99A",
     ["chatbots", "bot framework", "ai", "bots", "power virtual agents", "machine learning", "multi-agent", "semantic kernel"]),
    ("github", "GitHub & Git", (36, 41, 47), WHITE, "si:github", ["github", "git"]),
    ("vscode", "Visual Studio Code", (0, 122, 204), WHITE, "si:visualstudiocode", ["visual studio code"]),
    ("visualstudio", "Visual Studio", (92, 45, 145), WHITE, "si:visualstudio",
     ["visual studio", "vs.net", "visual studio 2010", "visual studio 2012", "visual studio 2013", "visual studio 2015",
      "visual studio 2017", "intellisense", "macros"]),
    ("sqlserver", "SQL Server", (204, 41, 39), WHITE, "si:microsoftsqlserver", ["sql server", "t-sql", "reporting services"]),
    ("jquery", "jQuery", (8, 104, 172), WHITE, "si:jquery", ["jquery"]),
    ("javascript", "JavaScript", (247, 223, 30), DARK, "si:javascript",
     ["javascript", "coffeescript", "node.js", "gulp", "angularjs", "typescript"]),
    ("htmlcss", "HTML & CSS", (227, 79, 38), WHITE, "si:html5",
     ["html5", "css", "css3", "webdesign", "webdevelopment", "web 2.0"]),
    ("silverlight", "Silverlight", (24, 94, 163), WHITE, "glyph:E768", ["silverlight", "deepzoom", "expression", "popfly", "wpf/e"]),
    ("efcore", "Entity Framework & LINQ", (81, 43, 212), WHITE, "si:dotnet",
     ["entity framework", "entity framework core", "linq"]),
    ("aspnetweb", "ASP.NET MVC & Web", (81, 43, 212), WHITE, "si:dotnet",
     ["asp.net mvc", "mvc", "asp.net mvc 3", "webmatrix", "orchard", "signalr", "ajax", "ajax control toolkit", "iis",
      "iis express", "webcamps"]),
    ("dotnet", ".NET Framework", (81, 43, 212), WHITE, "si:dotnet",
     ["wcf", "wf", "wpf", "wcs", ".net 2.0", ".net 3.0", ".net 3.5", ".net 4.0", ".net core", ".net", "dotnet", "sdk",
      "vb.net", ".net reflector"]),
    ("azure", "Azure", (0, 120, 212), WHITE, "si:microsoftazure",
     ["azure", "windows azure", "windows azure web sites", "windows azure service bus", "azure app service", "azure day",
      "serverless"]),
    ("powershell", "PowerShell", (1, 36, 86), WHITE, "si:powershell", ["powershell"]),
    ("browsers", "Internet Explorer & Edge", (0, 118, 190), WHITE, "si:internetexplorer", ["ie", "edge", "internet explorer", "chrome"]),
    ("firefox", "Firefox", (224, 96, 28), WHITE, "si:firefoxbrowser", ["firefox"]),
    ("office", "Office & SharePoint", (200, 56, 8), WHITE, "si:microsoftoffice", ["office", "sharepoint"]),
    ("windows", "Windows", (0, 103, 192), WHITE, "si:windows10",
     ["windows", "vista", "windows 8", "windows 10", "windows phone 7", "sidebar gadgets", "live", "virtual pc"]),
    ("mac", "Mac", (44, 44, 48), WHITE, "si:apple", ["mac osx", "apple", "leopard", "macbook pro"]),
    ("presentation", "Presentation", (101, 54, 213), WHITE, "glyph:E720",
     ["presentation", "speaker", "speaking", "webcast", "hands-on labs", "recording", "video", "podcast"]),
    ("community", "Community & Events", (0, 128, 117), WHITE, "glyph:E716",
     ["community", "community day", "azug", "visug", "user group", "belgium", "mvp summit", "event", "conference", "meet",
      "techdays", "dev days", "build", "mix", "remix", "teched 2006", "seattle", "germany", "poland", "frankfurt",
      "channel 9", "forums", "badminton", "friends", "challenge", "global azure bootcamp"]),
    ("books", "Books & Reading", (121, 85, 72), WHITE, "glyph:E8F1",
     ["books", "book", "review", "magazine", "articles", "whitepaper", "pdf", "cheat sheets", "poster"]),
    ("music", "Music", (200, 30, 90), WHITE, "glyph:E8D6", ["music"]),
    ("tools", "Tools & Tips", (69, 90, 100), WHITE, "glyph:E90F",
     ["tools", "tips and tricks", "keyboard shortcuts", "extensions", "plugins", "nuget", "performance", "codeplex",
      "errormessages", "patterns and practices", "pnp", "security", "search", "lifecycle", "service pack", "scrum",
      "bug severity", "fiddle", "cmd", "code beautifiers", "web platform installer", "hosting"]),
    ("links", "Links", (84, 110, 122), WHITE, "glyph:E71B", ["links"]),
    ("microsoft", "Microsoft", (47, 47, 52), WHITE, "si:microsoft",
     ["microsoft", "msdn", "training kit", "downloads", "free", "tutorial", "course", "learn", "microsoft learn", "technical"]),
    ("blog", "Personal", (62, 80, 110), WHITE, "glyph:E77B",
     ["personal", "dasblog", "blogosphere", "twitter", "marketing", "portal", "hardware", "magazine", "scottgu", "blog",
      "humor", "drawing", "surface book", "ingress"]),
]


def font(name, px):
    return ImageFont.truetype(os.path.join(r"C:\Windows\Fonts", name), int(px * SS))


def icon_image(spec, color, size):
    """Return a RGBA icon `size` px (final px) square, drawn in `color`."""
    kind, val = spec.split(":")
    px = size * SS
    if kind == "img":
        lg = Image.open(os.path.join(IMAGES, "logos", val)).convert("RGBA")
        s = px / max(lg.size)
        return lg.resize((round(lg.width * s), round(lg.height * s)), Image.LANCZOS)
    if kind == "si":
        import resvg_py
        svg = open(os.path.join(ICONS, val + ".svg"), encoding="utf-8").read()
        svg = svg.replace("<svg ", '<svg fill="#%02x%02x%02x" ' % color, 1)
        png = resvg_py.svg_to_bytes(svg_string=svg, width=px, height=px)
        import io
        return Image.open(io.BytesIO(bytes(png))).convert("RGBA")
    im = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    f = ImageFont.truetype(r"C:\Windows\Fonts\SegoeIcons.ttf", int(px * 0.9))
    d = ImageDraw.Draw(im)
    d.text((px / 2, px / 2), chr(int(val, 16)), font=f, fill=color + (255,), anchor="mm")
    return im


def gradient(bg):
    top = tuple(min(255, int(c * 1.12) + 6) for c in bg)
    bot = tuple(int(c * 0.82) for c in bg)
    base = Image.new("RGB", (1, 256))
    for y in range(256):
        t = y / 255
        base.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    return base.resize((W * SS, H * SS), Image.BILINEAR).convert("RGBA")


def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


def render(key, label, bg, fg, icon, out_path):
    card = gradient(bg)
    d = ImageDraw.Draw(card)
    if icon:
        icons = icon if isinstance(icon, list) else [(icon, fg)]
        cx, cy, r = 80 + 215, H // 2, 215
        overlay = Image.new("RGBA", card.size, (0, 0, 0, 0))
        solid = any(s.startswith("img:") for s, _ in icons)
        ImageDraw.Draw(overlay).ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS],
                                        fill=(255, 255, 255, 255) if solid else
                                        (255, 255, 255, 28) if fg == WHITE else (0, 0, 0, 22))
        card.alpha_composite(overlay)
        isz = 330 if len(icons) == 1 else 170
        if solid:
            isz = 280
        for i, (spec, col) in enumerate(icons):
            ic = icon_image(spec, col, isz)
            ox = cx - isz // 2 if len(icons) == 1 else cx - isz - 5 + i * (isz + 10)
            card.alpha_composite(ic, (ox * SS, (cy - isz // 2) * SS))
        x0 = 400 + 80 + 40
    else:
        x0 = 100
    size = 84
    while True:
        f = font("segoeuib.ttf", size)
        lines = wrap(label, f, (W - x0 - 60) * SS)
        if len(lines) <= 2 and max(f.getlength(l) for l in lines) <= (W - x0 - 60) * SS:
            break
        size -= 4
    lh = size * 1.2
    y = H / 2 - lh * len(lines) / 2
    for l in lines:
        d.text((x0 * SS, y * SS), l, font=f, fill=fg)
        y += lh
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    card.convert("RGB").resize((W, H), Image.LANCZOS).save(out_path, optimize=True)


def posts():
    for p in sorted(glob.glob(os.path.join(REPO, "_posts", "*"))):
        txt = open(p, encoding="utf-8", newline="").read()
        m = re.match(r"(---\r?\n)(.*?)(\r?\n---)(\r?\n)", txt, re.S)
        fm = yaml.safe_load(m.group(2)) or {}
        tags = fm.get("tags") or []
        if isinstance(tags, str):
            tags = [t for t in re.split(r"[,\s]+", tags) if t]
        yield p, txt, m, fm, [str(t).lower() for t in tags]


def topic_for(tags):
    for t in TOPICS:
        for x in t[5]:
            if isinstance(x, tuple):
                if all(y in tags for y in x):
                    return t
            elif x in tags:
                return t
    return None


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    counts, unmatched, todo = Counter(), Counter(), []
    for p, txt, m, fm, tags in posts():
        if fm.get("image") or fm.get("banner") or fm.get("header"):
            continue
        t = topic_for(tags)
        if t:
            counts[t[0]] += 1
            todo.append((p, txt, m, t))
        else:
            unmatched["(no tags)" if not tags else tags[0]] += 1
    for t in TOPICS:
        print(f"{counts[t[0]]:4d}  {t[1]}")
    print(f"matched {sum(counts.values())}, unmatched {sum(unmatched.values())}")
    if mode in ("--render", "--apply"):
        for key, label, bg, fg, icon, _ in TOPICS:
            render(key, label, bg, fg, icon, os.path.join(OUT, key + ".png"))
        print("rendered", len(TOPICS), "cards")
    if mode == "--apply":
        for p, txt, m, t in todo:
            nl = "\r\n" if "\r\n" in txt[:300] else "\n"
            add = nl + "image:" + nl + "  path: /images/topics/" + t[0] + ".png" + nl + '  alt: "' + t[1] + '"'
            open(p, "w", encoding="utf-8", newline="").write(m.group(1) + m.group(2) + add + m.group(3) + m.group(4) + txt[m.end():])
        print("updated", len(todo), "posts")
    if mode == "--unmatched":
        print(unmatched.most_common(60))


if __name__ == "__main__":
    main()
