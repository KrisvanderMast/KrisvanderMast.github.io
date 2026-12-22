"""Generate the 1200x630 post cards (front matter `image:`) used for speaking, MVP and ASP.NET posts.

Everything is rendered at SS x resolution and downscaled, so edges and text are smooth.
Usage: python _maintenance\\scripts\\make_cards.py   (re-creates every card in images\\)
"""
import os
from PIL import Image, ImageDraw, ImageFont

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
IMAGES = os.path.join(REPO, "images")
LOGOS = os.path.join(IMAGES, "logos")
W, H = 1200, 630
SS = 3  # supersampling factor

PURPLE = (101, 54, 213)
WHITE = (255, 255, 255)
SOFT = (225, 218, 250)


def font(name, px):
    return ImageFont.truetype(os.path.join(r"C:\Windows\Fonts", name), int(px * SS))


def load(name):
    return Image.open(os.path.join(LOGOS, name)).convert("RGBA")


def fit(im, w, h, max_up=2.2):
    """Scale an image to fit inside w x h (in final pixels), high quality, never enlarging by more than max_up."""
    s = min(w * SS / im.width, h * SS / im.height, max_up * SS)
    return im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)


def mic(d, cx, cy, s, color):
    """Microphone glyph centred on cx, cy (canvas px); s = overall height."""
    w = s * 0.34
    d.rounded_rectangle([cx - w / 2, cy - s / 2, cx + w / 2, cy + s * 0.08], radius=w / 2, fill=color)
    r = s * 0.31
    lw = max(3, round(s * 0.07))
    d.arc([cx - r, cy - s * 0.30, cx + r, cy + s * 0.30], 0, 180, fill=color, width=lw)
    d.line([cx, cy + s * 0.30, cx, cy + s * 0.46], fill=color, width=lw)
    d.line([cx - s * 0.17, cy + s * 0.46, cx + s * 0.17, cy + s * 0.46], fill=color, width=lw)


def badge_image(color=PURPLE, outline=True):
    """The reusable 'Speaking' badge as an RGBA image at SS x its 300x84 design size."""
    bw, bh = 300 * SS, 84 * SS
    img = Image.new("RGBA", (bw, bh), (255, 255, 255, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=bh // 2, fill=WHITE + (255,),
                        outline=color + (255,) if outline else None, width=3 * SS)
    mic(d, 52 * SS, bh // 2, 52 * SS, color)
    d.text((92 * SS, 20 * SS), "Speaking", font=font("segoeuib.ttf", 38), fill=color)
    return img


def save(card, name):
    """Photo-based cards are saved as JPEG (PNG is ~6x larger for photos); flat-colour cards stay PNG."""
    out = card.convert("RGB").resize((W, H), Image.LANCZOS)
    path = os.path.join(IMAGES, name)
    if name.lower().endswith(".jpg"):
        out.save(path, quality=82, optimize=True, progressive=True)
    else:
        out.save(path, optimize=True)
    kb = os.path.getsize(path) // 1024
    print("wrote", name, "(%d KB)" % kb)
    if kb > 250:
        print("  WARNING: over the 250 KB card budget - use a .jpg name (see _maintenance/image-policy.md)")


def speaking_card(name, logo, lines, subtitle, bg=PURPLE, logo_style="panel", logo_bg=None, place=""):
    """Left: event logo. Right: event name, subtitle, the place pill (city, country) and the Speaking badge.

    logo_style 'blend'  -> logo has its own solid background equal to `bg`, drawn straight on the card
                'panel'  -> logo is drawn on a white rounded panel
    """
    card = Image.new("RGBA", (W * SS, H * SS), bg + (255,))
    d = ImageDraw.Draw(card)
    lg = load(logo)
    cx, cy = 100 + 250, H // 2
    if logo_style == "panel":
        fl = fit(lg, 430, 400)
        ph = min(500, fl.height // SS + 90)
        px0, py0 = cx - 250, cy - ph // 2
        d.rounded_rectangle([px0 * SS, py0 * SS, (px0 + 500) * SS, (py0 + ph) * SS], radius=36 * SS,
                            fill=(logo_bg or WHITE) + (255,))
    else:
        fl = fit(lg, 520, 520)
    card.alpha_composite(fl, (cx * SS - fl.width // 2, cy * SS - fl.height // 2))

    x = 660
    big = 74
    while max(font("segoeuib.ttf", big).getlength(l) for l in lines) > (W - x - 90) * SS:
        big -= 2
    b = badge_image(bg)
    by = H - 60 - b.height // SS
    if place:
        psize = 34
        while True:
            p = pill(place, color=bg, size=psize)
            if p.width <= (W - 40 - x) * SS or psize <= 22:
                break
            psize -= 2
        py = by - 16 - p.height // SS
        card.alpha_composite(p, (x * SS, py * SS))
        top = 50 + (3 - len(lines)) * 35
    else:
        py = by
        top = 150 if len(lines) == 3 else 190
    y = top
    for line in lines:
        d.text((x * SS, y * SS), line, font=font("segoeuib.ttf", big), fill=WHITE)
        y += big + 12
    if subtitle:
        d.text(((x + 2) * SS, (y + 10) * SS), subtitle, font=font("segoeui.ttf", 30), fill=SOFT)
    card.alpha_composite(b, (x * SS, by * SS))
    save(card, name)


def logo_card(name, logo, bg=WHITE, logo_w=560, logo_h=300, accent=None):
    card = Image.new("RGBA", (W * SS, H * SS), bg + (255,))
    d = ImageDraw.Draw(card)
    if accent:
        d.rectangle([0, (H - 34) * SS, W * SS, H * SS], fill=accent + (255,))
    fl = fit(load(logo), logo_w, logo_h)
    card.alpha_composite(fl, ((W * SS - fl.width) // 2, (H * SS - fl.height) // 2 - 10 * SS))
    save(card, name)


def aspnet_card(name, with_mvp=False):
    bg = (81, 43, 212)  # .NET purple #512bd4
    card = Image.new("RGBA", (W * SS, H * SS), bg + (255,))
    d = ImageDraw.Draw(card)
    fl = fit(load("dotnet-logo.png"), 420, 420)
    card.alpha_composite(fl, (90 * SS, (H * SS - fl.height) // 2))
    d.text((590 * SS, 205 * SS), "ASP.NET", font=font("segoeuib.ttf", 112), fill=WHITE)
    if with_mvp:
        pw, ph = 330, 120
        d.rounded_rectangle([590 * SS, 380 * SS, (590 + pw) * SS, (380 + ph) * SS], radius=24 * SS, fill=WHITE + (255,))
        m = fit(load("MVP_Logo_Horizontal_Preferred_Cyan300_CMYK_72ppi.png"), pw - 50, ph - 30)
        card.alpha_composite(m, ((590 + pw // 2) * SS - m.width // 2, (380 + ph // 2) * SS - m.height // 2))
    save(card, name)


def pill(text, glyph="E707", color=PURPLE, size=34):
    """White rounded 'info' pill with a Segoe icon glyph (default: map pin) and text, at SS x resolution."""
    f = font("segoeuib.ttf", size)
    gf = ImageFont.truetype(r"C:\Windows\Fonts\SegoeIcons.ttf", int(size * 1.15 * SS))
    pad, gap = 28 * SS, 14 * SS
    tw = int(f.getlength(text))
    gw = int(gf.getlength(chr(int(glyph, 16))))
    h = int(size * 2.1 * SS)
    img = Image.new("RGBA", (pad * 2 + gw + gap + tw, h), (255, 255, 255, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, img.width - 1, h - 1], radius=h // 2, fill=WHITE + (255,))
    d.text((pad, h // 2), chr(int(glyph, 16)), font=gf, fill=color, anchor="lm")
    d.text((pad + gw + gap, h // 2), text, font=f, fill=color, anchor="lm")
    return img


def scene_card(name, scene, crop_y, logos, lines, subtitle, place, color=(40, 50, 140)):
    """Illustrated-scene card: location artwork as backdrop, event logos on a white panel (left), title and place pill.

    A photographic backdrop is always saved as JPEG, whatever extension `name` has."""
    name = os.path.splitext(name)[0] + ".jpg"
    src = Image.open(os.path.join(IMAGES, "scenes", scene)).convert("RGB")
    ch = round(src.width * H / W)
    card = src.crop((0, crop_y, src.width, crop_y + ch)).resize((W * SS, H * SS), Image.LANCZOS).convert("RGBA")
    # darken the left side for text legibility
    shade = Image.new("RGBA", card.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for x in range(0, 780 * SS, 4):
        sd.rectangle([x, 0, x + 4, H * SS], fill=(8, 12, 40, int(150 * (1 - x / (780 * SS)))))
    card.alpha_composite(shade)
    d = ImageDraw.Draw(card)
    y = 56
    for lg in logos:
        im = fit(load(lg), 360, 90, max_up=4)
        pw, ph = im.width // SS + 48, im.height // SS + 36
        d.rounded_rectangle([100 * SS, y * SS, (100 + pw) * SS, (y + ph) * SS], radius=22 * SS, fill=WHITE + (255,))
        card.alpha_composite(im, (100 * SS + 24 * SS, y * SS + 18 * SS))
        y += ph + 14
    y = max(y + 28, 250)
    for line in lines:
        d.text((100 * SS, y * SS), line, font=font("segoeuib.ttf", 70), fill=WHITE)
        y += 84
    d.text((102 * SS, (y + 6) * SS), subtitle, font=font("segoeui.ttf", 30), fill=SOFT)
    p = pill(place, color=color)
    card.alpha_composite(p, (100 * SS, (H - 70) * SS - p.height))
    save(card, name)


def save_badge():
    b = badge_image()
    out = b.resize((b.width * 2 // SS, b.height * 2 // SS), Image.LANCZOS)
    out.save(os.path.join(IMAGES, "speaking-badge.png"), optimize=True)
    print("wrote speaking-badge.png")


SPEAKING = [
    # (output name, logo file, name lines, subtitle, bg colour, logo style, place pill)
    # CloudBrew 2026 and Global AI Bootcamp 2023 (Mechelen) are scene cards in event_cards.py
    ("adriatics-tech-summit-2026-card.png", "adriatics-tech-summit.png", ["Adriatics", "Tech Summit", "2026"],
     "Speaker session", PURPLE, "blend", "Sarajevo, Bosnia and Herzegovina"),
    ("azure-saturday-cologne-2019-card.png", "azure-saturday-cologne-2019.png", ["Azure Saturday", "Cologne 2019"],
     "", (0, 84, 150), "panel", "Cologne, Germany"),
    ("devdays-europe-2022-card.png", "devdays-europe-2022.png", ["DevDays", "Europe 2022"],
     "", (22, 32, 64), "panel", "Vilnius, Lithuania (online)"),
    ("ams-berlin-2022-card.png", "ams-berlin-2022.png", ["aMS Berlin", "2022"],
     "", (38, 50, 66), "panel", "Berlin, Germany (online)"),
    ("poweraddicts-powertalk-leuven-2022-card.png", "poweraddicts-powertalk-leuven-2022.png",
     ["Belgian", "PowerAddicts", "PowerTalk"], "", (34, 34, 34), "panel", "Leuven, Belgium"),
    ("ams-delhi-2022-card.png", "ams-delhi-2022.png", ["aMS Delhi", "2022"],
     "", (38, 50, 66), "panel", "Delhi, India (online)"),
    ("team4talent-2023-card.png", "team4talent-2023.png", ["Team4Talent", ".NET event"],
     "", (29, 39, 48), "blend", "Breda, Netherlands"),
    ("microsoft-webcamps-2012-card.png", "microsoft-webcamps-2012.png", ["Microsoft", "WebCamps 2012"],
     "", (45, 45, 45), "blend", "Utrecht, Netherlands"),
]

def main():
    save_badge()
    for name, logo, lines, sub, bg, style, place in SPEAKING:
        speaking_card(name, logo, lines, sub, bg, style, place=place)
    logo_card("mvp-card.png", "MVP_Logo_Horizontal_Preferred_Cyan300_CMYK_72ppi.png", bg=(244, 247, 252),
              logo_w=620, logo_h=260, accent=(0, 120, 212))
    aspnet_card("aspnet-card.png")
    aspnet_card("aspnet-mvp-card.png", with_mvp=True)
    scene_card("build-netherlands-2023-card.jpg", "utrecht.jpg", 20, ["global-ai-community.png"],
               ["Microsoft Build", "Netherlands 2023"], "Booth duty at the Global AI booth", "Utrecht, Netherlands")


if __name__ == "__main__":
    main()
