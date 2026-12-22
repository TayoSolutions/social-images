"""Generate a branded Tayo Solutions post image (1080x1080 JPEG).

Usage:
  python3 tools/make_card.py --style blanc|sombre|jaune --app "Zoho FSM" \
    --kicker "Nouveauté Zoho · Décembre 2026" --title "Titre FR" \
    --subtitle "Sous-titre FR" --title-en "English line" --out veille/2026-12/post-x.jpg
"""
import sys, textwrap
from PIL import Image, ImageDraw, ImageFont

Y = (252, 201, 17)
G = (167, 169, 172)
K = (17, 17, 17)
W = (255, 255, 255)
FD = "/usr/share/fonts/opentype/inter/"

def font(name, size):
    return ImageFont.truetype(FD + name, size)

def logo_variants(src):
    im = Image.open(src).convert("RGBA")
    px = im.load()
    w, h = im.size
    dark = Image.new("RGBA", im.size)   # transparent bg, original colours
    light = Image.new("RGBA", im.size)  # black parts turned white, for dark backgrounds
    dp, lp = dark.load(), light.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 10:
                continue
            dp[x, y] = (r, g, b, a)
            if r < 90 and g < 90 and b < 90:
                lp[x, y] = (255, 255, 255, a)
            else:
                lp[x, y] = (r, g, b, a)
    mono = Image.new("RGBA", im.size)
    mp = mono.load()
    for y in range(h):
        for x in range(w):
            a = px[x, y][3]
            if a >= 10:
                mp[x, y] = (17, 17, 17, a)
    bb = im.getbbox()
    return dark.crop(bb), light.crop(bb), mono.crop(bb)

def wrap(draw, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if draw.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = wd
    if cur:
        lines.append(cur)
    return lines

def rings(draw, x, y, s, cols, width):
    # three interlocking rounded squares, echoing the Tayo logo
    off = [(0, 0), (int(s*0.55), int(s*0.35)), (int(s*0.15), int(s*0.75))]
    for (dx, dy), c in zip(off, cols):
        draw.rounded_rectangle([x+dx, y+dy, x+dx+s, y+dy+s], radius=int(s*0.18), outline=c, width=width)

def fit_title(draw, title, maxw, maxlines, start=96, minsize=56):
    size = start
    while size >= minsize:
        f = font("InterDisplay-Black.otf", size)
        lines = wrap(draw, title, f, maxw)
        if len(lines) <= maxlines:
            return f, lines
        size -= 4
    f = font("InterDisplay-Black.otf", minsize)
    return f, wrap(draw, title, f, maxw)[:maxlines]

def card(style, app, title, subtitle, kicker, logo_dark, logo_light, logo_mono, out, title_en=None):
    S = 1080
    bg, fg, sub, chip_bg, chip_fg, logo = {
        "blanc": (W, K, (90, 90, 90), K, Y, logo_dark),
        "sombre": (K, W, (200, 200, 200), Y, K, logo_light),
        "jaune": (Y, K, (40, 40, 40), K, Y, logo_mono),
    }[style]
    im = Image.new("RGB", (S, S), bg)
    d = ImageDraw.Draw(im)
    M = 84
    # decoration
    if style == "blanc":
        d.rectangle([0, 0, 22, S], fill=Y)
        rings(d, S-300, 60, 150, [Y, G, K], 14)
    elif style == "sombre":
        rings(d, S-300, 60, 150, [Y, G, (90, 90, 90)], 14)
        pass
    else:
        rings(d, S-300, 60, 150, [K, W, (120, 95, 0)], 14)
    # kicker + app chip
    kf = font("Inter-SemiBold.otf", 30)
    d.text((M, 96), kicker.upper(), font=kf, fill=sub)
    cf = font("Inter-Bold.otf", 40)
    cw = d.textlength(app, font=cf)
    d.rounded_rectangle([M, 150, M + cw + 56, 150 + 72], radius=36, fill=chip_bg)
    d.text((M + 28, 150 + 13), app, font=cf, fill=chip_fg)
    # title
    tf, lines = fit_title(d, title, S - 2*M, 4, start=92)
    y = 350
    lh = int(tf.size * 1.12)
    for ln in lines:
        d.text((M, y), ln, font=tf, fill=fg)
        y += lh
    # subtitle
    sf = font("Inter-Medium.otf", 36)
    y += 24
    for ln in wrap(d, subtitle, sf, S - 2*M)[:3]:
        d.text((M, y), ln, font=sf, fill=sub)
        y += 50
    if title_en:
        ef = font("Inter-MediumItalic.otf", 34)
        y += 10
        for ln in wrap(d, title_en, ef, S - 2*M)[:2]:
            d.text((M, y), ln, font=ef, fill=sub)
            y += 46
    # footer: logo + site
    lw = 250
    lg = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.paste(lg, (S - M - lw, S - M - lg.height), lg)
    ff = font("Inter-SemiBold.otf", 30)
    d.text((M, S - M - 38), "tayosolutions.com", font=ff, fill=sub)
    im.save(out, "JPEG", quality=88, optimize=False)

import argparse, os

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--style", choices=["blanc", "sombre", "jaune"], default="blanc")
    p.add_argument("--app", required=True)
    p.add_argument("--kicker", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--subtitle", default="")
    p.add_argument("--title-en", default=None)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    dark, light, mono = logo_variants(os.path.join(here, "tayo-logo.png"))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    card(style=a.style, app=a.app, kicker=a.kicker, title=a.title, subtitle=a.subtitle,
         title_en=a.title_en, logo_dark=dark, logo_light=light, logo_mono=mono, out=a.out)
    print(a.out)
