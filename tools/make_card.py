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



def _icon_check(d, x, y, size, bg, fg):
    d.rounded_rectangle([x, y, x+size, y+size], radius=int(size*0.28), fill=bg)
    w = max(4, size//9)
    d.line([(x+size*0.26, y+size*0.52), (x+size*0.44, y+size*0.70), (x+size*0.76, y+size*0.32)], fill=fg, width=w, joint="curve")

def card_v2(style, app, title, kicker, logo_dark, logo_light, logo_mono, out,
            bullets=None, flow=None, title_en=None, label="Ce que ça change"):
    S = 1080
    P = {
        "blanc":  dict(bg=W, fg=K, sub=(90, 90, 90), chip_bg=K, chip_fg=Y, logo=logo_dark,
                       panel=(245, 245, 245), icon_bg=Y, icon_fg=K, text=K, box=W, box_line=(220, 220, 220), arrow=Y),
        "sombre": dict(bg=K, fg=W, sub=(200, 200, 200), chip_bg=Y, chip_fg=K, logo=logo_light,
                       panel=(38, 38, 38), icon_bg=Y, icon_fg=K, text=W, box=(55, 55, 55), box_line=(80, 80, 80), arrow=Y),
        "jaune":  dict(bg=Y, fg=K, sub=(45, 45, 45), chip_bg=K, chip_fg=Y, logo=logo_mono,
                       panel=(255, 232, 140), icon_bg=K, icon_fg=Y, text=K, box=W, box_line=(230, 200, 60), arrow=K),
    }[style]
    im = Image.new("RGB", (S, S), P["bg"])
    d = ImageDraw.Draw(im)
    M = 72
    if style == "blanc":
        d.rectangle([0, 0, 18, S], fill=Y)
    rings(d, S-230, 56, 110, {"blanc": [Y, G, K], "sombre": [Y, G, (90, 90, 90)], "jaune": [K, W, (120, 95, 0)]}[style], 11)
    kf = font("Inter-SemiBold.otf", 28)
    d.text((M, 72), kicker.upper(), font=kf, fill=P["sub"])
    cf = font("Inter-Bold.otf", 38)
    cw = d.textlength(app, font=cf)
    d.rounded_rectangle([M, 118, M + cw + 52, 118 + 66], radius=33, fill=P["chip_bg"])
    d.text((M + 26, 118 + 12), app, font=cf, fill=P["chip_fg"])
    # title (max 3 lines, leaves room for the explanation)
    tf, lines = fit_title(d, title, S - 2*M - 200, 3, start=72, minsize=48)
    y = 230
    for ln in lines:
        d.text((M, y), ln, font=tf, fill=P["fg"]); y += int(tf.size * 1.12)
    if title_en:
        ef = font("Inter-MediumItalic.otf", 30)
        y += 6
        for ln in wrap(d, title_en, ef, S - 2*M)[:1]:
            d.text((M, y), ln, font=ef, fill=P["sub"]); y += 40
    y += 26
    foot = S - M - 70
    # explanation panel
    px0, px1 = M - 8, S - M + 8
    py0 = y
    lf = font("Inter-Bold.otf", 26)
    if flow:
        steps = [s.strip() for s in flow.split(">") if s.strip()][:4]
        n = len(steps)
        d.rounded_rectangle([px0, py0, px1, foot - 24], radius=28, fill=P["panel"])
        d.text((px0 + 32, py0 + 26), label.upper(), font=lf, fill=P["sub"])
        gap = 40
        bw = (px1 - px0 - 64 - gap*(n-1)) / n
        sf = font("Inter-Bold.otf", 32 if n <= 3 else 27)
        need = max(len(wrap(d, st.split("::")[-1], sf, bw - 40)[:4]) for st in steps)
        bh = min(foot - 24 - (py0 + 80) - 30, 96 + need * 40 + 28)
        by = py0 + 80 + ((foot - 24 - (py0 + 80) - 30) - bh) / 2
        nf = font("InterDisplay-Black.otf", 40)
        for i, st in enumerate(steps):
            bx = px0 + 32 + i*(bw + gap)
            d.rounded_rectangle([bx, by, bx+bw, by+bh], radius=22, fill=P["box"], outline=P["box_line"], width=2)
            if "::" in st:
                head, st = [x.strip() for x in st.split("::", 1)]
                hf = font("Inter-Bold.otf", 28)
                hw = d.textlength(head.upper(), font=hf)
                d.rounded_rectangle([bx+20, by+24, bx+20+hw+36, by+72], radius=24, fill=P["icon_bg"])
                d.text((bx+38, by+32), head.upper(), font=hf, fill=P["icon_fg"])
            else:
                d.ellipse([bx+20, by+20, bx+76, by+76], fill=P["icon_bg"])
                num = str(i+1); nw = d.textlength(num, font=nf)
                d.text((bx+48-nw/2, by+24), num, font=nf, fill=P["icon_fg"])
            ty = by + 96
            for ln in wrap(d, st, sf, bw - 40)[:4]:
                d.text((bx+20, ty), ln, font=sf, fill=K if P["box"] == W else W); ty += 38
            if i < n-1:
                ax = bx + bw + 6; ay = by + bh/2
                d.polygon([(ax, ay-14), (ax+gap-12, ay), (ax, ay+14)], fill=P["arrow"])
    elif bullets:
        items = [b.strip() for b in bullets.split("|") if b.strip()][:3]
        bf = font("Inter-SemiBold.otf", 34)
        # measure
        rows = [wrap(d, it, bf, px1 - px0 - 32 - 70 - 32)[:2] for it in items]
        h = 80 + sum(len(r)*44 + 26 for r in rows) + 10
        avail = foot - 24 - py0
        top = py0 + max(0, (avail - h)) / 2 if h < avail else py0
        d.rounded_rectangle([px0, top, px1, top + min(h, avail)], radius=28, fill=P["panel"])
        d.text((px0 + 32, top + 26), label.upper(), font=lf, fill=P["sub"])
        yy = top + 80
        for r in rows:
            _icon_check(d, px0 + 32, yy + 2, 46, P["icon_bg"], P["icon_fg"])
            for ln in r:
                d.text((px0 + 32 + 70, yy), ln, font=bf, fill=P["text"]); yy += 44
            yy += 26
    # footer
    lw = 230
    lg = P["logo"].resize((lw, int(P["logo"].height * lw / P["logo"].width)), Image.LANCZOS)
    im.paste(lg, (S - M - lw, S - M - lg.height + 6), lg)
    ff = font("Inter-SemiBold.otf", 28)
    d.text((M, S - M - 30), "tayosolutions.com", font=ff, fill=P["sub"])
    im.save(out, "JPEG", quality=88)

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
    p.add_argument("--bullets", default=None, help='2-3 short points separated by "|"')
    p.add_argument("--flow", default=None, help='2-4 steps separated by ">"; prefix a step with "Avant::" to show a label instead of a number')
    p.add_argument("--label", default="Ce que ça change")
    a = p.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    dark, light, mono = logo_variants(os.path.join(here, "tayo-logo.png"))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    if a.bullets or a.flow:
        card_v2(style=a.style, app=a.app, kicker=a.kicker, title=a.title, title_en=a.title_en,
                bullets=a.bullets, flow=a.flow, label=a.label,
                logo_dark=dark, logo_light=light, logo_mono=mono, out=a.out)
    else:
        card(style=a.style, app=a.app, kicker=a.kicker, title=a.title, subtitle=a.subtitle,
             title_en=a.title_en, logo_dark=dark, logo_light=light, logo_mono=mono, out=a.out)
    print(a.out)
