"""Kepper voiceovers: one clip per scene from vo.json, using the local Kokoro TTS model (no network at run time).
Setup (once per machine): pip install --break-system-packages kokoro-onnx soundfile, and download
kokoro-v1.0.onnx + voices-v1.0.bin from https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
Usage: python3 make_voiceover.py WEEKDIR WEEKDIR/vo.json MODEL_DIR [name ...] [--voice af_heart]
Writes WEEKDIR/vo/<name>-s<N>.f32 (mono float32, 24 kHz), read by make_walkthrough_videos.py --vo."""
import os, sys, json
import numpy as np
from kokoro_onnx import Kokoro

SR = 24000

def trim(x, thr=0.01):
    idx = np.where(np.abs(x) > thr)[0]
    if not len(idx): return x
    a, b = max(0, idx[0] - int(0.03 * SR)), min(len(x), idx[-1] + int(0.08 * SR))
    return x[a:b]

if __name__ == "__main__":
    week, cfg, model = sys.argv[1], sys.argv[2], sys.argv[3]
    args = sys.argv[4:]
    data = json.load(open(cfg))
    voice = args[args.index("--voice") + 1] if "--voice" in args else data.get("voice", "af_heart")
    only = [a for a in args if not a.startswith("--") and a != voice]
    k = Kokoro(os.path.join(model, "kokoro-v1.0.onnx"), os.path.join(model, "voices-v1.0.bin"))
    out = os.path.join(week, "vo"); os.makedirs(out, exist_ok=True)
    for name, lines in data["videos"].items():
        if only and name not in only: continue
        for i, line in enumerate(lines):
            samples, sr = k.create(line, voice=voice, speed=1.0, lang="en-us")
            assert sr == SR
            x = trim(np.asarray(samples, dtype=np.float32))
            x = x / max(np.abs(x).max(), 1e-6) * 0.89
            x.astype(np.float32).tofile(os.path.join(out, f"{name}-s{i}.f32"))
        print("vo", name, flush=True)
