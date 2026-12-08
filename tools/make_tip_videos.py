"""Kepper branded tip videos: 1080x1920, 30 fps, ~20 s, silent (add a sound in TikTok/YouTube).
Same visual system as make_social_graphics.py (cream / dark / taupe variants, official logo).
Usage: python3 make_tip_videos.py OUTDIR [content.json] [--frames]   (--frames writes preview stills only)"""
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_social_graphics import V, TAUPE, INK, CREAM, logo, font, spaced, BOLD, SEMI, MED

W, H, FPS = 1080, 1920, 30
M = 90  # side margin

def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur)
    return lines

def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3

def text_layer(lines, f, fill, gap):
    """Render lines to a tight RGBA layer."""
    asc, desc = f.getmetrics()
    lh = asc + desc
    h = int(lh + (len(lines) - 1) * gap) + 8
    L = Image.new("RGBA", (W - 2 * M + 40, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    for i, ln in enumerate(lines):
        d.text((0, i * gap), ln, font=f, fill=fill)
    return L

def background(c):
    S = 2
    im = Image.new("RGB", (W * S, H * S), c["bg"])
    d = ImageDraw.Draw(im)
    for (cx, cy, r, col) in [(980, 150, 430, c["circle"]), (60, 1780, 240, c["circle2"])]:
        d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), fill=col)
    im = im.resize((W, H), Image.LANCZOS)
    logo(im, M, 110, 110, c["logo_bar"], c.get("logo_mark", TAUPE))
    d = ImageDraw.Draw(im)
    spaced(d, (W - M, 150), "KEPPER", font(BOLD, 26), c["wordmark"], 5, anchor_right=True)
    return im

def make_scenes(c, label, hook, steps, outro):
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    maxw = W - 2 * M
    scenes = []
    # hook
    fh = font(BOLD, 132)
    hl = wrap(d, hook, fh, maxw)
    while len(hl) > 4:
        fh = font(BOLD, fh.size - 8); hl = wrap(d, hook, fh, maxw)
    items = [
        (text_layer([label], font(SEMI, 34), c["label"], 0), 560, 0.0),
    ]
    y = 640
    for i, ln in enumerate(hl):
        col = c["h2"] if i == len(hl) - 1 else c["h1"]
        items.append((text_layer([ln], fh, col, 0), y, 0.12 + 0.1 * i))
        y += int(fh.size * 1.05)
    items.append((text_layer(["Save this for later  →"], font(MED, 40), c["sub"], 0), y + 70, 0.6))
    scenes.append(dict(dur=3.6, items=items, step=None))
    # steps
    for n, (title, sub) in enumerate(steps, 1):
        ft, fs = font(BOLD, 96), font(MED, 46)
        tl = wrap(d, title, ft, maxw)
        sl = wrap(d, sub, fs, maxw)
        items = [(text_layer([f"0{n}"], font(BOLD, 220), c["h2"], 0), 480, 0.0)]
        y = 780
        items.append((text_layer(tl, ft, c["h1"], int(96 * 1.05)), y, 0.12))
        y += int(96 * 1.05) * len(tl) + 50
        items.append((text_layer(sl, fs, c["sub"], 62), y, 0.28))
        scenes.append(dict(dur=4.6, items=items, step=n))
    # outro
    sz = 96
    while d.textlength(outro, font=font(BOLD, sz)) > maxw: sz -= 4
    items = [
        (text_layer([outro], font(BOLD, sz), c["h1"], 0), 700, 0.0),
        (text_layer(["Simplification."], font(BOLD, sz), c["h2"], 0), 700 + int(sz * 1.05), 0.12),
        (text_layer(["Get started at kepperhq.com"], font(MED, 46), c["sub"], 0), 980, 0.3),
        (text_layer(["@kepperhq"], font(BOLD, 40), c["handle"], 0), 1060, 0.4),
    ]
    scenes.append(dict(dur=3.6, items=items, step=None))
    return scenes

def card_steps(im, c, step, total=3):
    d = ImageDraw.Draw(im)
    for i in range(total):
        x = M + i * 70
        d.rounded_rectangle((x, 1400, x + 54, 1410), 5, fill=c["h2"] if i + 1 <= step else c["circle"])

def frames(c, scenes):
    bg = background(c)
    total = sum(s["dur"] for s in scenes)
    T = 0.0
    for s in scenes:
        n = int(round(s["dur"] * FPS))
        for f in range(n):
            t = f / FPS
            im = bg.copy()
            # fade-out of the whole scene content in the last 0.25 s
            out = 1.0 - ease((t - (s["dur"] - 0.25)) / 0.25) if t > s["dur"] - 0.25 else 1.0
            for layer, y, delay in s["items"]:
                p = ease((t - delay) / 0.55)
                a = p * out
                if a <= 0: continue
                L = layer
                if a < 1:
                    al = np.asarray(L.getchannel("A"), dtype=np.float32) * a
                    L = L.copy(); L.putalpha(Image.fromarray(al.astype(np.uint8)))
                im.paste(L, (M, int(y + (1 - p) * 50)), L)
            if s["step"]:
                card_steps(im, c, s["step"])
            # progress bar
            prog = (T + t) / total
            ImageDraw.Draw(im).rectangle((0, 0, int(W * prog), 8), fill=c["h2"])
            yield im
        T += s["dur"]

VIDEOS = [
    ("2026-12-08-tip-december-budget", "cream", "MONEY TIP", "Your December budget in 3 steps.",
     [("Check what's coming in", "Salary, side hustle, any money you're expecting this month."),
      ("Set aside the fixed stuff", "Rent, bills and savings. Move them first, before anything else."),
      ("What's left is your cap", "That's your December spending money. Not a naira more.")],
     "Track it on Kepper."),
    ("2026-12-09-tip-where-money-went", "dark", "MONEY HABIT", "Where did my money go?",
     [("Sort every spend", "Food, transport, bills, fun. Categories show you the leaks."),
      ("Check in every week", "Five minutes on Sunday beats a shock in January."),
      ("Compare in vs. out", "If expenses beat income, something has to give.")],
     "Kepper sorts it for you."),
    ("2026-12-10-tip-split-bills", "taupe", "GROUP MONEY", "Split bills without the wahala.",
     [("Agree before you order", "Equal split or pay for what you eat? Decide upfront."),
      ("Settle the same day", "Everyone sends their share before going home."),
      ("Use Kepper Bill Split", "It does the maths, so nobody has to chase anybody.")],
     "Split it on Kepper."),
    ("2026-12-11-tip-weekend-check", "cream", "WEEKEND CHECK", "Before you spend this weekend, ask:",
     [("Is it in my budget?", "If you didn't plan for it, pause before you pay."),
      ("Will I remember it next month?", "Spend on the moments that actually matter."),
      ("What's left for next week?", "Payday isn't tomorrow. Leave yourself a cushion.")],
     "Plan it on Kepper."),
]

def render(outdir, name, variant, label, hook, steps, outro, stills=False):
    c = V[variant]
    scenes = make_scenes(c, label, hook, steps, outro)
    if stills:
        # one fully-built frame per scene
        acc = 0
        for i, s in enumerate(scenes):
            for j, im in enumerate(frames(c, [dict(s)])):
                if j == int(s["dur"] * FPS * 0.6):
                    im.save(os.path.join(outdir, f"{name}-s{i}.png")); break
        return
    tmp = os.path.join(outdir, f".{name}.tmp.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for im in frames(c, scenes):
        p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, os.path.join(outdir, f"{name}.mp4"))
    else:
        raise SystemExit(f"ffmpeg failed for {name}")

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    stills = "--frames" in sys.argv
    only = [a for a in sys.argv[2:] if not a.startswith("--")]
    vids = VIDEOS
    cj = [a for a in only if a.endswith(".json")]
    if cj:
        import json
        vids = [(x["file"], x["variant"], x["label"], x["hook"], [tuple(s) for s in x["steps"]], x["outro"])
                for x in json.load(open(cj[0]))["videos"]]
        only = [a for a in only if not a.endswith(".json")]
    for v in vids:
        if only and v[0] not in only: continue
        render(out, *v, stills=stills)
        print("done", v[0], flush=True)
