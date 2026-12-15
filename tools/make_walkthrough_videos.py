"""Kepper YouTube Shorts: product walkthroughs (phone mockup) and money explainers (card), 1080x1920, 30 fps,
with a soft generated music bed. Same brand system as make_social_graphics.py / make_tip_videos.py.
Screens are illustrations of Kepper features, not screen recordings.

Usage:
  python3 make_walkthrough_videos.py OUTDIR CONTENT.json [name ...] [--frames]
      CONTENT.json has {"walkthroughs": [...]} (see social/2026-12-14-week/youtube.json)
  python3 make_walkthrough_videos.py --music IN.mp4 OUT.mp4
      adds the music bed to an existing silent video (video stream copied)"""
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_social_graphics import V, TAUPE, INK, CREAM, DEEP, GRAY, font, spaced, BOLD, SEMI, MED
from make_tip_videos import W, H, FPS, M, wrap, ease, text_layer, background, make_scenes

REG = "Inter-Regular.otf"
APP_BG, CARD, LINE = (250, 247, 243), (255, 255, 255), (232, 225, 218)
OK, WATCH, OVER = (46, 125, 80), (196, 132, 29), (178, 58, 48)
STATUS = {"On track": OK, "Watch it": WATCH, "Over": OVER}

# ---------------------------------------------------------------- app screens
def _chip(d, x, y, text, col, f):
    w = d.textlength(text, font=f) + 36
    d.rounded_rectangle((x - w, y, x, y + 46), 23, fill=col + (40,) if len(col) == 3 else col)
    d.text((x - w + 18, y + 9), text, font=f, fill=col)

def _icon(d, x, y, letter, r=34):
    d.ellipse((x, y, x + 2 * r, y + 2 * r), fill=(240, 230, 222))
    f = font(BOLD, r)
    d.text((x + r, y + r), letter, font=f, fill=DEEP, anchor="mm")

def render_screen(w, h, blocks, pad=40):
    """Draw a light app screen. Returns (RGBA image, list of block rects)."""
    im = Image.new("RGBA", (w, h), APP_BG + (255,))
    d = ImageDraw.Draw(im)
    y, rects, iw = pad, [], w - 2 * pad
    for b in blocks:
        k, y0 = b[0], y
        if k == "top":
            d.text((pad, y), "9:41", font=font(SEMI, 24), fill=INK)
            d.text((w - pad, y), "● ● ●", font=font(SEMI, 18), fill=INK, anchor="ra")
            y += 70
            d.text((pad, y), b[1], font=font(BOLD, 46), fill=INK)
            y += 90
        elif k == "balance":
            d.rounded_rectangle((pad, y, w - pad, y + 220), 32, fill=INK)
            d.text((pad + 36, y + 36), b[1], font=font(SEMI, 26), fill=TAUPE)
            d.text((pad + 36, y + 86), b[2], font=font(BOLD, 64), fill=(255, 255, 255))
            d.text((pad + 36, y + 170), "Simplification.", font=font(MED, 22), fill=(170, 160, 150))
            y += 250
        elif k == "seg":
            opts, sel = b[1], b[2]
            d.rounded_rectangle((pad, y, w - pad, y + 84), 42, fill=(238, 231, 224))
            sw = iw / len(opts)
            for i, o in enumerate(opts):
                x = pad + i * sw
                if o == sel:
                    d.rounded_rectangle((x + 6, y + 6, x + sw - 6, y + 78), 36, fill=INK)
                d.text((x + sw / 2, y + 42), o, font=font(SEMI, 28), fill=(255, 255, 255) if o == sel else GRAY, anchor="mm")
            y += 114
        elif k == "input":
            d.text((pad, y), b[1], font=font(MED, 26), fill=GRAY)
            y += 42
            d.rounded_rectangle((pad, y, w - pad, y + 100), 24, fill=CARD, outline=DEEP if len(b) > 3 else LINE, width=3)
            d.text((pad + 28, y + 50), b[2], font=font(BOLD, 42), fill=INK, anchor="lm")
            y += 130
        elif k == "row":
            d.rounded_rectangle((pad, y, w - pad, y + 116), 26, fill=CARD)
            _icon(d, pad + 24, y + 24, b[4] if len(b) > 4 else b[1][0])
            d.text((pad + 112, y + (34 if b[3] else 58)), b[1], font=font(SEMI, 32), fill=INK, anchor="la" if b[3] else "lm")
            if b[3]: d.text((pad + 112, y + 74), b[3], font=font(MED, 24), fill=GRAY)
            d.text((w - pad - 28, y + 58), b[2], font=font(BOLD, 32), fill=INK, anchor="rm")
            y += 136
        elif k == "budget":
            _, label, spent, total, frac, status = b
            d.rounded_rectangle((pad, y, w - pad, y + 170), 26, fill=CARD)
            d.text((pad + 28, y + 26), label, font=font(SEMI, 32), fill=INK)
            if status:
                col = STATUS[status]
                f = font(SEMI, 22)
                tw = d.textlength(status, font=f) + 32
                d.rounded_rectangle((w - pad - 28 - tw, y + 24, w - pad - 28, y + 64), 20, fill=tuple(int(c * .15 + 255 * .85) for c in col))
                d.text((w - pad - 28 - tw / 2, y + 44), status, font=f, fill=col, anchor="mm")
            d.text((pad + 28, y + 78), f"{spent} of {total}", font=font(MED, 26), fill=GRAY)
            bx0, bx1, by = pad + 28, w - pad - 28, y + 124
            d.rounded_rectangle((bx0, by, bx1, by + 18), 9, fill=(238, 231, 224))
            col = STATUS[status] if status else DEEP
            d.rounded_rectangle((bx0, by, bx0 + max(18, (bx1 - bx0) * min(frac, 1)), by + 18), 9, fill=col)
            y += 190
        elif k == "grid":
            labels, gw, gh = b[1], (iw - 24) / 2, 190
            for i, lab in enumerate(labels):
                x0 = pad + (i % 2) * (gw + 24); yy = y + (i // 2) * (gh + 24)
                hl = len(b) > 2 and lab == b[2]
                d.rounded_rectangle((x0, yy, x0 + gw, yy + gh), 28, fill=INK if hl else CARD)
                _icon(d, x0 + 28, yy + 28, lab[0])
                d.text((x0 + 28, yy + 130), lab, font=font(SEMI, 30), fill=(255, 255, 255) if hl else INK)
            rows = (len(labels) + 1) // 2
            rects.append(None)  # placeholder replaced below
            rects.pop()
            y += rows * (gh + 24) + 6
        elif k == "button":
            d.rounded_rectangle((pad, y, w - pad, y + 104), 52, fill=INK)
            d.text((w / 2, y + 52), b[1], font=font(SEMI, 32), fill=(255, 255, 255), anchor="mm")
            y += 130
        elif k == "stat3":
            for i, (lab, val) in enumerate(b[1]):
                last = i == len(b[1]) - 1
                hh = 150 if last else 124
                d.rounded_rectangle((pad, y, w - pad, y + hh), 26, fill=INK if last else CARD)
                d.text((pad + 30, y + hh / 2), lab, font=font(SEMI, 32), fill=TAUPE if last else GRAY, anchor="lm")
                d.text((w - pad - 30, y + hh / 2), val, font=font(BOLD, 52 if last else 44),
                       fill=(255, 255, 255) if last else INK, anchor="rm")
                y += hh + 20
            y += 10
        elif k == "bars":
            for lab, frac, val, *hl in b[1]:
                d.text((pad, y), lab, font=font(SEMI, 30), fill=INK)
                d.text((w - pad, y), val, font=font(BOLD, 30), fill=INK, anchor="ra")
                y += 50
                d.rounded_rectangle((pad, y, w - pad, y + 34), 17, fill=(238, 231, 224))
                d.rounded_rectangle((pad, y, pad + max(34, iw * frac), y + 34), 17, fill=DEEP if hl else INK)
                y += 70
        elif k == "big":
            d.text((pad, y), b[1], font=font(MED, 28), fill=GRAY)
            fb = font(BOLD, 86)
            while d.textlength(b[2], font=fb) > iw: fb = font(BOLD, fb.size - 4)
            d.text((pad, y + 44), b[2], font=fb, fill=INK)
            y += 44 + fb.size + 40
        elif k == "check":
            cx = w / 2
            d.ellipse((cx - 90, y, cx + 90, y + 180), fill=(220, 236, 226))
            d.line([(cx - 40, y + 92), (cx - 10, y + 122), (cx + 46, y + 62)], fill=OK, width=16, joint="curve")
            d.text((cx, y + 230), b[1], font=font(BOLD, 44), fill=INK, anchor="mm")
            d.text((cx, y + 290), b[2], font=font(MED, 28), fill=GRAY, anchor="mm")
            y += 350
        elif k == "note":
            for ln in wrap(d, b[1], font(MED, 24), iw):
                d.text((pad, y), ln, font=font(MED, 24), fill=GRAY); y += 34
            y += 16
        elif k == "gap":
            y += b[1]
        rects.append((pad, y0, w - pad, y))
    return im, rects

# ---------------------------------------------------------------- page layout
PH_W, PH_H, PH_Y = 640, 1340, 690           # phone frame (bottom runs off the frame)
SC_IN = 20
SC_W, SC_H = PH_W - 2 * SC_IN, PH_H - 2 * SC_IN
CD_W, CD_H, CD_Y = W - 2 * M, 860, 720        # explainer card

def phone_frame(c):
    frame = "dark" if c["bg"] == INK else "ink"
    col = (58, 52, 47) if frame == "dark" else INK
    L = Image.new("RGBA", (PH_W, PH_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, PH_W - 1, PH_H - 1), 92, fill=col)
    d.rounded_rectangle((SC_IN, SC_IN, PH_W - SC_IN, PH_H - SC_IN), 74, fill=(0, 0, 0, 0))
    d.rounded_rectangle((PH_W / 2 - 80, SC_IN + 16, PH_W / 2 + 80, SC_IN + 56), 20, fill=col)  # island
    return L

def mask(w, h, r):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    return m

def fade(L, a):
    if a >= 1: return L
    al = np.asarray(L.getchannel("A"), dtype=np.float32) * a
    L = L.copy(); L.putalpha(Image.fromarray(al.astype(np.uint8)))
    return L

def caption_items(c, n, total, title, sub, label):
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    maxw = W - 2 * M
    ft = font(BOLD, 78); tl = wrap(d, title, ft, maxw)
    fs = font(MED, 40); sl = wrap(d, sub, fs, maxw)[:2]
    items = [(text_layer([f"{label} · {n}/{total}"], font(SEMI, 30), c["label"], 0), 290, 0.0)]
    y = 340
    items.append((text_layer(tl, ft, c["h1"], 84), y, 0.08)); y += 84 * len(tl) + 18
    items.append((text_layer(sl, fs, c["sub"], 52), y, 0.2))
    return items

def frames(c, video, scenes_text, step_durs=None):
    """scenes_text: hook/outro scenes from make_tip_videos.make_scenes (steps removed)."""
    bg = background(c)
    mode = video.get("frame", "phone")
    steps = video["steps"]
    hook, outro = scenes_text[0], scenes_text[-1]
    if mode == "phone":
        sw, sh, ox, oy, rad = SC_W, SC_H, (W - PH_W) // 2 + SC_IN, PH_Y + SC_IN, 74
    else:
        sw, sh, ox, oy, rad = CD_W, CD_H, M, CD_Y, 48
    if mode == "phone":
        screens = [render_screen(sw, sh, s["screen"], pad=40) for s in steps]
    else:  # explainer card: draw smaller, scale up so type reads large
        K = 1.35
        screens = []
        for s in steps:
            im_, rr = render_screen(int(sw / K), int(sh / K), s["screen"], pad=44)
            screens.append((im_.resize((sw, sh), Image.LANCZOS),
                            [tuple(v * K for v in r) if r else r for r in rr]))
    smask = mask(sw, sh, rad)
    pf = phone_frame(c) if mode == "phone" else None
    shadow = Image.new("RGBA", (sw + 40, sh + 40), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((20, 30, sw + 20, sh + 30), rad, fill=(0, 0, 0, 60))
    if step_durs is None:
        step_durs = [video.get("step_dur", 4.8)] * len(steps)
    timeline = [("text", hook)] + [("step", i) for i in range(len(steps))] + [("text", outro)]
    total = hook["dur"] + sum(step_durs) + outro["dur"]
    T = 0.0
    for kind, s in timeline:
        dur = s["dur"] if kind == "text" else step_durs[s]
        n = int(round(dur * FPS))
        if kind == "step":
            caps = caption_items(c, s + 1, len(steps), steps[s]["title"], steps[s]["sub"], video["label"])
        for f in range(n):
            t = f / FPS
            im = bg.copy()
            out = 1.0 - ease((t - (dur - 0.25)) / 0.25) if t > dur - 0.25 else 1.0
            if kind == "text":
                for layer, y, delay in s["items"]:
                    p = ease((t - delay) / 0.55); a = p * out
                    if a > 0:
                        L = fade(layer, a); im.paste(L, (M, int(y + (1 - p) * 50)), L)
            else:
                for layer, y, delay in caps:
                    p = ease((t - delay) / 0.5)
                    a = p * (1.0 - ease((t - (dur - 0.2)) / 0.2) if t > dur - 0.2 else 1.0)
                    if a > 0:
                        L = fade(layer, a); im.paste(L, (M, int(y + (1 - p) * 40)), L)
                # device enters on the first step, leaves on the last
                rise = (1 - ease(t / 0.7)) * 900 if s == 0 else 0
                if s == len(steps) - 1 and t > dur - 0.45:
                    rise = ease((t - (dur - 0.45)) / 0.45) * 900
                # screen push transition
                scr = screens[s][0]
                if s > 0 and t < 0.45:
                    p = ease(t / 0.45)
                    comp = Image.new("RGBA", (sw, sh), APP_BG + (255,))
                    comp.paste(screens[s - 1][0], (int(-p * sw * 0.35), 0))
                    nw = scr.copy(); comp.paste(nw, (int((1 - p) * sw), 0))
                    scr = comp
                else:
                    scr = scr.copy()
                tap = steps[s].get("tap")
                if tap is not None and 2.4 <= t <= 3.4:
                    r = screens[s][1][tap]
                    if r:
                        cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
                        if "tap_x" in steps[s]: cx = r[0] + (r[2] - r[0]) * steps[s]["tap_x"]
                        q = (t - 2.4) / 1.0
                        rr = 30 + 60 * ease(q)
                        ov = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
                        ImageDraw.Draw(ov).ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(201, 172, 156, int(170 * (1 - q))))
                        ImageDraw.Draw(ov).ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=(22, 22, 22, int(90 * (1 - q))))
                        scr = Image.alpha_composite(scr, ov)
                yy = int(oy + rise)
                im.paste(shadow, (ox - 20, yy - 20), shadow)
                im.paste(scr, (ox, yy), smask)
                if pf is not None:
                    im.paste(pf, (ox - SC_IN, yy - SC_IN), pf)
            prog = (T + t) / total
            ImageDraw.Draw(im).rectangle((0, 0, int(W * prog), 8), fill=c["h2"])
            yield im
        T += dur

# ---------------------------------------------------------------- music bed
SR = 44100
def music_bed(seconds, seed=7):
    """Calm pad + soft pluck arpeggio, Cmaj7 - Am7 - Fmaj7 - G6, ~84 bpm feel. Stereo float32."""
    n = int(seconds * SR); t = np.arange(n) / SR
    mid = lambda m: 440.0 * 2 ** ((m - 69) / 12)
    chords = [[48, 55, 59, 64], [45, 52, 55, 60], [41, 48, 52, 57], [43, 50, 52, 59]]
    bar = 2.86
    L = np.zeros(n, np.float32); R = np.zeros(n, np.float32)
    nb = int(math.ceil(seconds / bar)) + 1
    for b in range(nb):
        ch = chords[b % 4]; t0 = b * bar
        i0, i1 = int(max(0, t0 - 0.2) * SR), min(n, int((t0 + bar + 1.2) * SR))
        if i0 >= n: break
        tt = t[i0:i1] - t0
        env = np.clip((tt + 0.2) / 0.9, 0, 1) * np.clip((bar + 1.2 - tt) / 1.4, 0, 1)
        for j, m in enumerate(ch):
            f = mid(m + 12)
            v = (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt + 0.3)) * env * 0.05
            v2 = np.sin(2 * np.pi * f * 1.003 * tt) * env * 0.03
            L[i0:i1] += v + v2 * (0.5 + 0.1 * j); R[i0:i1] += v + v2 * (0.9 - 0.1 * j)
        f = mid(ch[0] - 12 + 12)
        sub = np.sin(2 * np.pi * f * tt) * env * 0.06
        L[i0:i1] += sub; R[i0:i1] += sub
        # pluck arpeggio on 8ths
        arp = ch[1:] + [ch[0] + 12, ch[2] + 12, ch[1] + 12, ch[3], ch[2]]
        step = bar / 8
        for k in range(8):
            s0 = t0 + k * step; a0 = int(s0 * SR)
            if a0 >= n: break
            a1 = min(n, a0 + int(1.2 * SR)); tp = t[a0:a1] - s0
            f = mid(arp[k] + 24)
            v = np.sin(2 * np.pi * f * tp) * np.exp(-tp * 5.5) * 0.035 * min(1, tp[-1] * 50 if len(tp) else 1)
            v *= np.clip(tp / 0.004, 0, 1)
            pan = 0.35 + 0.3 * (k % 2)
            L[a0:a1] += v * (1 - pan) * 1.4; R[a0:a1] += v * pan * 1.4
    # gentle 1-pole low-pass for warmth
    def lp(x, a=0.35):
        y = np.empty_like(x); acc = 0.0
        # vectorised approximation: blend with shifted copies
        y = x.copy()
        for _ in range(2): y[1:] = a * y[1:] + (1 - a) * y[:-1]
        return y
    L, R = lp(L), lp(R)
    fade_in = np.clip(t / 1.0, 0, 1); fade_out = np.clip((seconds - t) / 1.8, 0, 1)
    L *= fade_in * fade_out; R *= fade_in * fade_out
    peak = max(np.abs(L).max(), np.abs(R).max(), 1e-6)
    g = 0.32 / peak
    return np.stack([L * g, R * g], axis=1).astype(np.float32)

def add_music(src, dst, vo_track=None):
    """Mux the music bed under src. vo_track: mono float32 24 kHz voice track (same length) -> bed is lowered
    under the voice and the mix is loudness-normalised for YouTube (-14 LUFS)."""
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                         "-of", "csv=p=0", src]).decode().strip())
    raw = dst + ".pcm"
    music_bed(dur).tofile(raw)
    tmp = dst + ".tmp.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw]
    if vo_track is None:
        cmd += ["-map", "0:v", "-map", "1:a"]
    else:
        vraw = dst + ".vo.pcm"
        vo_track.astype(np.float32).tofile(vraw)
        cmd += ["-f", "f32le", "-ar", str(VO_SR), "-ac", "1", "-i", vraw, "-filter_complex",
                "[2:a]aresample=44100,pan=stereo|c0=c0|c1=c0[v];[1:a]volume=0.38[m];"
                "[m][v]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                "-map", "0:v", "-map", "[a]"]
    cmd += ["-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", tmp]
    subprocess.run(cmd, check=True)
    os.remove(raw)
    if vo_track is not None: os.remove(vraw)
    os.replace(tmp, dst)

# ---------------------------------------------------------------- voiceover timing
VO_SR, VO_LEAD, VO_TAIL = 24000, 0.45, 0.75

def load_vo(vodir, name, n):
    clips = []
    for i in range(n):
        p = os.path.join(vodir, f"{name}-s{i}.f32")
        if not os.path.exists(p): raise SystemExit(f"missing voiceover clip {p} (run make_voiceover.py)")
        clips.append(np.fromfile(p, dtype=np.float32))
    return clips

def fit(default, clip):
    return max(default, round(VO_LEAD + len(clip) / VO_SR + VO_TAIL, 2))

def vo_track(durs, clips):
    total = sum(durs)
    out = np.zeros(int(total * VO_SR) + VO_SR, np.float32)
    t = 0.0
    for d, c in zip(durs, clips):
        a = int((t + VO_LEAD) * VO_SR); out[a:a + len(c)] += c; t += d
    return out[:int(total * VO_SR)]

def encode(outdir, name, frame_iter, vo=None):
    tmp = os.path.join(outdir, f".{name}.silent.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for im in frame_iter:
        p.stdin.write(im.convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() != 0: raise SystemExit(f"ffmpeg failed for {name}")
    add_music(tmp, os.path.join(outdir, f"{name}.mp4"), vo)
    os.remove(tmp)

def render_tip(outdir, tip, vodir, out_name):
    """Re-render a make_tip_videos video (content.json entry) with scene lengths fitted to its voiceover."""
    import make_tip_videos as tv
    c = V[tip["variant"]]
    scenes = tv.make_scenes(c, tip["label"], tip["hook"], [tuple(s) for s in tip["steps"]], tip["outro"])
    clips = load_vo(vodir, tip["file"], len(scenes))
    for s, clip in zip(scenes, clips): s["dur"] = fit(s["dur"], clip)
    encode(outdir, out_name, tv.frames(c, scenes), vo_track([s["dur"] for s in scenes], clips))

# ---------------------------------------------------------------- render
def render(outdir, video, stills=False, vodir=None):
    c = V[video["variant"]]
    sc = make_scenes(c, video["label"], video["hook"], [], video["outro"])
    name = video["file"]
    n = len(video["steps"])
    step_durs = [video.get("step_dur", 4.8)] * n
    vo = None
    if vodir:
        clips = load_vo(vodir, name, n + 2)
        sc[0]["dur"] = fit(sc[0]["dur"], clips[0]); sc[-1]["dur"] = fit(sc[-1]["dur"], clips[-1])
        step_durs = [fit(d, cl) for d, cl in zip(step_durs, clips[1:-1])]
        vo = vo_track([sc[0]["dur"]] + step_durs + [sc[-1]["dur"]], clips)
    if stills:
        starts = np.cumsum([sc[0]["dur"]] + step_durs)
        marks = [sc[0]["dur"] * 0.7] + [starts[i] - step_durs[i] + 3.0 for i in range(n)] + [starts[-1] + sc[-1]["dur"] * 0.7]
        want = {int(m * FPS): i for i, m in enumerate(marks)}
        for fi, im in enumerate(frames(c, video, sc, step_durs)):
            if fi in want: im.save(os.path.join(outdir, f"{name}-s{want[fi]}.png"))
        return
    encode(outdir, name, frames(c, video, sc, step_durs), vo)

if __name__ == "__main__":
    if sys.argv[1] == "--music":
        add_music(sys.argv[2], sys.argv[3]); sys.exit()
    import json
    out, cj = sys.argv[1], sys.argv[2]
    args = sys.argv[3:]
    vodir = os.path.join(out, "vo") if "--vo" in args else None
    only = [a for a in args if not a.startswith("--")]
    data = json.load(open(cj))
    if "--tips" in args:
        # cj is the week's content.json: re-render tip videos with voiceover as <file>-yt.mp4
        for t in data["videos"]:
            if only and t["file"] not in only: continue
            render_tip(out, t, vodir or os.path.join(out, "vo"), t["file"] + "-yt")
            print("done", t["file"] + "-yt", flush=True)
        sys.exit()
    for v in data["walkthroughs"]:
        if only and v["file"] not in only: continue
        render(out, v, stills="--frames" in sys.argv, vodir=vodir)
        print("done", v["file"], flush=True)
