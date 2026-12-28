"""Kepper Instagram carousels: 1080x1350 slides in the same brand system as make_social_graphics.py.
Usage: python3 make_carousel.py OUTDIR content.json      (renders every entry in content.json["carousels"])
Each carousel: {"file", "variant", "label", "h1", "h2", "sub", "slides": [[title, body], ...], "cta"}
Output: OUTDIR/<file>-01.png (cover), -02.. (one per slide), last = closing slide."""
import os, sys, json
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_social_graphics import V, TAUPE, INK, CREAM, logo, font, spaced, BOLD, SEMI, MED

S = 2
W, H = 1080 * S, 1350 * S
M = 96 * S

def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur)
    return lines

def fit(d, text, start, maxw, max_lines):
    size = start
    while True:
        f = font(BOLD, size)
        lines = wrap(d, text, f, maxw)
        if len(lines) <= max_lines and all(d.textlength(l, font=f) <= maxw for l in lines): return f, lines
        size -= 4 * S

def base(c, page, total):
    im = Image.new("RGB", (W, H), c["bg"])
    d = ImageDraw.Draw(im)
    # circles drift a little from slide to slide so a swipe feels continuous
    dx = (page - 1) * 70 * S
    for cx, cy, r, col in [(1020 * S - dx, 110 * S, 350 * S, c["circle"]), (60 * S + dx // 2, 1300 * S, 150 * S, c["circle2"])]:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
    logo(im, M - 6 * S, 64 * S, 96 * S, c["logo_bar"], c.get("logo_mark", TAUPE))
    d = ImageDraw.Draw(im)
    spaced(d, (W - M, 100 * S), "KEPPER", font(BOLD, 24 * S), c["wordmark"], 5 * S, anchor_right=True)
    # page dots
    span = (total - 1) * 34 * S + 26 * S
    for i in range(total):
        x = (W - span) // 2 + i * 34 * S
        on = i + 1 == page
        d.rounded_rectangle((x, H - 120 * S, x + (26 if on else 12) * S, H - 108 * S), 6 * S,
                            fill=c["h2"] if on else c["circle"])
    d.text((W - M, H - 114 * S), "@kepperhq", font=font(BOLD, 26 * S), fill=c["handle"], anchor="rm")
    return im, d

def cover(c, car, total):
    im, d = base(c, 1, total)
    maxw = W - 2 * M
    spaced(d, (M, 300 * S), car["label"], font(SEMI, 30 * S), c["label"], 4 * S)
    f, l1 = fit(d, car["h1"], 120 * S, maxw, 2)
    y = 370 * S
    for ln in l1:
        d.text((M, y), ln, font=f, fill=c["h1"]); y += int(f.size * 1.04)
    f2, l2 = fit(d, car["h2"], f.size, maxw, 2)
    for ln in l2:
        d.text((M, y), ln, font=f2, fill=c["h2"]); y += int(f2.size * 1.04)
    y += 40 * S
    for ln in wrap(d, car["sub"], font(MED, 40 * S), maxw):
        d.text((M, y), ln, font=font(MED, 40 * S), fill=c["sub"]); y += 54 * S
    # swipe pill
    fp = font(SEMI, 32 * S); t = "Swipe  →"
    pw = d.textlength(t, font=fp) + 80 * S
    d.rounded_rectangle((M, 1040 * S, M + pw, 1040 * S + 84 * S), 42 * S, fill=c["card"])
    d.text((M + 40 * S, 1040 * S + 42 * S), t, font=fp, fill=c["card_text"], anchor="lm")
    return im

def slide(c, car, i, title, body, total):
    im, d = base(c, i + 2, total)
    maxw = W - 2 * M
    n = len(car["slides"])
    spaced(d, (M, 300 * S), f"{car['label']}  ·  {i + 1}/{n}", font(SEMI, 28 * S), c["label"], 4 * S)
    d.text((M - 6 * S, 350 * S), f"{i + 1:02d}", font=font(BOLD, 190 * S), fill=c["h2"])
    f, lines = fit(d, title, 96 * S, maxw, 3)
    y = 600 * S
    for ln in lines:
        d.text((M, y), ln, font=f, fill=c["h1"]); y += int(f.size * 1.06)
    # body card
    y += 50 * S
    fb = font(MED, 40 * S)
    bl = wrap(d, body, fb, maxw - 100 * S)
    ch = 60 * S + len(bl) * 56 * S
    d.rounded_rectangle((M, y, W - M, y + ch), 28 * S, fill=c["card"])
    d.rounded_rectangle((M, y, M + 10 * S, y + ch), 5 * S, fill=c["check_bg"])
    yy = y + 30 * S
    for ln in bl:
        d.text((M + 50 * S, yy), ln, font=fb, fill=c["card_text"]); yy += 56 * S
    return im

def closing(c, car, total):
    im, d = base(c, total, total)
    maxw = W - 2 * M
    spaced(d, (M, 300 * S), "SAVE THIS FOR LATER", font(SEMI, 30 * S), c["label"], 4 * S)
    f, lines = fit(d, car["cta"][0], 110 * S, maxw, 3)
    y = 370 * S
    for ln in lines:
        d.text((M, y), ln, font=f, fill=c["h1"]); y += int(f.size * 1.04)
    d.text((M, y), "Simplification.", font=f, fill=c["h2"]); y += int(f.size * 1.04) + 50 * S
    box = (M, y, W - M, y + 250 * S)
    d.rounded_rectangle(box, 28 * S, fill=c["card"])
    d.text((M + 50 * S, y + 50 * S), car["cta"][1], font=font(BOLD, 44 * S), fill=c["card_text"])
    d.text((M + 50 * S, y + 120 * S), "kepperhq.com", font=font(MED, 40 * S), fill=c["card_label"])
    d.text((M + 50 * S, y + 175 * S), "Share it with someone who needs it.", font=font(MED, 32 * S), fill=c["card_label"])
    return im

def render(outdir, car):
    c = V[car["variant"]]
    total = len(car["slides"]) + 2
    pages = [cover(c, car, total)] + [slide(c, car, i, t, b, total) for i, (t, b) in enumerate(car["slides"])] + [closing(c, car, total)]
    for n, im in enumerate(pages, 1):
        im.resize((1080, 1350), Image.LANCZOS).save(os.path.join(outdir, f"{car['file']}-{n:02d}.png"))
    return total

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for car in json.load(open(sys.argv[2]))["carousels"]:
        print("done", car["file"], render(out, car), "slides", flush=True)
