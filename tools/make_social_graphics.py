"""Kepper social graphics v2 — based on the 'Monday Reset' reference design.
Three variants: cream (reference), dark, taupe. 1080x1350 (4:5)."""
import utils.session
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, sys

S = 2                      # supersample
W, H = 1080 * S, 1350 * S
k = 1.35 * S               # reference design (800x1000) -> output scale

F = "/usr/share/fonts/opentype/inter/"
def font(name, px): return ImageFont.truetype(F + name, int(px))
BOLD, SEMI, MED = "InterDisplay-Bold.otf", "Inter-SemiBold.otf", "Inter-Medium.otf"

CREAM, INK, TAUPE = (247, 241, 235), (22, 22, 22), (0xC9, 0xAC, 0x9C)
DEEP, LIGHT, GRAY = (169, 129, 103), (221, 203, 189), (101, 94, 86)

V = {
    "cream": dict(bg=CREAM, circle=LIGHT, circle2=INK, logo_bar=INK, wordmark=INK, label=DEEP,
                  h1=INK, h2=DEEP, sub=GRAY, card=INK, card_label=TAUPE, card_text=(255, 255, 255),
                  check_bg=TAUPE, check=INK, rule=(60, 60, 60), handle=GRAY),
    "dark": dict(bg=INK, circle=(52, 45, 40), circle2=TAUPE, logo_bar=(255, 255, 255), wordmark=(255, 255, 255),
                 label=TAUPE, h1=(255, 255, 255), h2=TAUPE, sub=(190, 182, 175), card=CREAM, card_label=DEEP,
                 card_text=INK, check_bg=INK, check=CREAM, rule=(222, 214, 206), handle=(190, 182, 175)),
    "taupe": dict(bg=TAUPE, logo_mark=(255, 255, 255), circle=(214, 192, 179), circle2=INK, logo_bar=INK, wordmark=INK, label=(255, 255, 255),
                  h1=INK, h2=(255, 255, 255), sub=(60, 50, 44), card=INK, card_label=TAUPE, card_text=(255, 255, 255),
                  check_bg=TAUPE, check=INK, rule=(60, 60, 60), handle=(60, 50, 44)),
}

def P(x, y): return (x * k, y * k)

def spaced(d, xy, text, f, fill, track, anchor_right=False):
    widths = [d.textlength(c, font=f) for c in text]
    total = sum(widths) + track * (len(text) - 1)
    x, y = xy
    if anchor_right: x -= total
    for c, w in zip(text, widths):
        d.text((x, y), c, font=f, fill=fill)
        x += w + track

import numpy as np
_LA = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo_alpha.npy"))

def logo(im, x0, y0, height, bar, mark=TAUPE):
    """Paste the official Kepper mark (from logo_alpha.npy), recoloured: mark pieces + bar."""
    a_t, a_b = _LA
    alpha = np.clip(a_t + a_b, 0, 1)
    safe = np.where(alpha > 0, alpha, 1)
    rgb = (a_t[..., None] * np.array(mark) + a_b[..., None] * np.array(bar)) / safe[..., None]
    rgba = np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8)
    L = Image.fromarray(rgba, "RGBA")
    w = int(L.width * height / L.height)
    L = L.resize((w, int(height)), Image.LANCZOS)
    im.paste(L, (int(x0), int(y0)), L)

def render(out, variant, label, h1, h2, sub, card_label, items, marker="check"):
    c = V[variant]
    im = Image.new("RGB", (W, H), c["bg"])
    d = ImageDraw.Draw(im)
    # background circles
    cx, cy, r = P(758, 80) + (260 * k,)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c["circle"])
    cx, cy, r = P(73, 965) + (105 * k,)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c["circle2"])
    # logo + wordmark
    logo(im, *P(52, 36), 80 * k, c["logo_bar"], c.get("logo_mark", TAUPE))
    d = ImageDraw.Draw(im)
    spaced(d, P(747, 62), "KEPPER", font(BOLD, 17 * k), c["wordmark"], 3.2 * k, anchor_right=True)
    # label
    spaced(d, P(55, 172), label, font(SEMI, 20 * k), c["label"], 3.0 * k)
    # headline: one size for both lines, fit width
    size = 98 * k
    maxw = 690 * k
    while max(d.textlength(t, font=font(BOLD, size)) for t in (h1, h2)) > maxw:
        size -= 2
    fb = font(BOLD, size)
    y = 212 * k + (98 * k - size) * 0.6
    d.text((52 * k, y), h1, font=fb, fill=c["h1"])
    d.text((52 * k, y + size * 1.03), h2, font=fb, fill=c["h2"])
    # sub
    d.text(P(55, 507), sub, font=font(MED, 28 * k), fill=c["sub"])
    # card with soft shadow
    box = (*P(53, 630), *P(747, 912))
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rounded_rectangle((box[0], box[1] + 14 * k, box[2], box[3] + 14 * k), 28 * k, fill=90)
    sh = sh.filter(ImageFilter.GaussianBlur(22 * k))
    im.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(box, 28 * k, fill=c["card"])
    spaced(d, P(92, 662), card_label, font(SEMI, 17 * k), c["card_label"], 2.8 * k)
    fi = font(SEMI, 26 * k)
    for i, text in enumerate(items):
        ry = 728 + i * 60
        ccx, ccy, cr = P(111, ry) + (19 * k,)
        d.ellipse((ccx - cr, ccy - cr, ccx + cr, ccy + cr), fill=c["check_bg"])
        if marker == "check":
            d.line([P(103, ry), P(109, ry + 6), P(119, ry - 6)], fill=c["check"], width=int(3.2 * k), joint="curve")
        else:
            m = chr(ord("A") + i)
            fm = font(BOLD, 18 * k)
            d.text((ccx, ccy), m, font=fm, fill=c["check"], anchor="mm")
        d.text((150 * k, ry * k), text, font=fi, fill=c["card_text"], anchor="lm")
        if i < len(items) - 1:
            d.line([P(92, ry + 30), P(708, ry + 30)], fill=c["rule"], width=int(1 * k))
    # handle
    fh = font(BOLD, 20 * k)
    d.text((747 * k, 956 * k), "@kepperhq", font=fh, fill=c["handle"], anchor="rm")
    im = im.resize((1080, 1350), Image.LANCZOS)
    im.save(out, optimize=True)

POSTS = [
    ("2026-12-08-am-money-made-simple", "cream", "SIMPLIFICATION", "Money,", "made simple.",
     "Bills, spending and budgets in one app.", "WITH KEPPER YOU CAN",
     ["Pay every bill in seconds", "Track spending by category", "Plan your budget with ease"]),
    ("2026-12-08-pm-every-naira", "dark", "DECEMBER TIP", "Know where", "every naira goes.",
     "December money moves fast. Watch it.", "KEPPER SORTS YOUR WALLET BY",
     ["Category", "Income", "Expense"]),
    ("2026-12-09-am-bill-payments", "taupe", "BILL PAYMENTS", "Pay it all.", "In seconds.",
     "Every bill, from one wallet.", "PAY FOR",
     ["Airtime & data", "Electricity", "TV subscriptions"]),
    ("2026-12-09-pm-bill-split", "cream", "BILL SPLIT", "Who owes who?", "Sorted.",
     "Split group bills fairly. No chasing.", "PERFECT FOR",
     ["Group dinners", "December trips", "Owambe & hangouts"]),
    ("2026-12-10-am-budget-rule", "dark", "BUDGET RULE", "Cap first.", "Spend second.",
     "Set your December cap before the 15th.", "3 STEPS",
     ["Check what's coming in", "Set aside bills & savings", "What's left is your cap"]),
    ("2026-12-10-pm-biggest-expense", "taupe", "LET'S TALK", "Your biggest", "December expense?",
     "Tell us in the comments.", "IS IT...",
     ["Events & owambe", "Travel", "Gifts & food"], "letters"),
    ("2026-12-11-am-at-a-glance", "cream", "AT A GLANCE", "Your finances.", "One snapshot.",
     "No clutter. Just clarity.", "SEE INSTANTLY",
     ["What came in", "Where it went", "How your budget is doing"]),
    ("2026-12-11-pm-kepper-suite", "dark", "KEPPER SUITE  ·  COMING SOON", "Run the business.", "Know the profit.",
     "Built for Nigerian businesses.", "INCLUDES",
     ["Invoicing", "Profit tracking, tax included", "POS & budgets"]),
]

if __name__ == "__main__":
    # Usage: python3 make_social_graphics.py OUTDIR [content.json]
    import json
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    if len(sys.argv) > 2:
        for p in json.load(open(sys.argv[2]))["graphics"]:
            render(os.path.join(outdir, f"{p['file']}.png"), p["variant"], p["label"], p["h1"], p["h2"],
                   p["sub"], p["card_label"], p["items"], p.get("marker", "check"))
    else:
        for name, *args in POSTS:
            render(os.path.join(outdir, f"{name}.png"), *args)
    print("ok")
