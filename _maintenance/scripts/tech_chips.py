"""Small tech wordmark chips used on talk cards (images/logos/jquery.png, aspnet-mvc.png, silverlight.png).
These are simple icon + text chips, not official logos (Silverlight has no logo asset available)."""
import io
import os
import resvg_py
from PIL import Image, ImageDraw, ImageFont

LOGOS = os.path.join(os.path.dirname(__file__), "..", "..", "images", "logos")
S = 4


def icon(slug, color, px):
    svg = open(os.path.join(LOGOS, "icons", slug + ".svg"), encoding="utf-8").read().replace("<svg ", '<svg fill="#%02x%02x%02x" ' % color, 1)
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=px, height=px)))).convert("RGBA")


def chip(name, text, color, ic=None, glyph=None):
    f = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 56 * S // 2)
    h = 90 * S // 2
    tw = int(f.getlength(text))
    left = (h + 10 * S) if (ic or glyph) else 0
    im = Image.new("RGBA", (left + tw + 6 * S, h), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    if ic:
        im.alpha_composite(icon(ic, color, h - 10 * S), (0, 5 * S))
    if glyph:
        gf = ImageFont.truetype(r"C:\Windows\Fonts\SegoeIcons.ttf", h - 14 * S)
        d.text((h // 2, h // 2), chr(int(glyph, 16)), font=gf, fill=color + (255,), anchor="mm")
    d.text((left, h // 2), text, font=f, fill=color + (255,), anchor="lm")
    im.save(os.path.join(LOGOS, name))


chip("jquery.png", "jQuery", (8, 104, 172), ic="jquery")
chip("aspnet-mvc.png", "ASP.NET MVC", (81, 43, 212), glyph="E774")
chip("silverlight.png", "Silverlight", (24, 94, 163), glyph="E768")
print("ok")
