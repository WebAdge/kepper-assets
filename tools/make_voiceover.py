"""Kepper voiceovers: one clip per scene from vo.json -> WEEKDIR/vo/<name>-s<N>.f32 (mono float32, 24 kHz),
read by make_walkthrough_videos.py --vo.

Engines (set "engine" in vo.json):
  azure  (default) Microsoft Azure Speech, Nigerian English voice en-NG-EzinneNeural.
         Needs env vars AZURE_SPEECH_KEY and AZURE_SPEECH_REGION (e.g. westeurope). Never commit the key.
         This is the only file in tools/ that uses the network, and only to call
         https://<region>.tts.speech.microsoft.com.
  kokoro Local fallback (American/British voices only): pip install kokoro-onnx soundfile, plus
         kokoro-v1.0.onnx + voices-v1.0.bin from github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
Usage: python3 make_voiceover.py WEEKDIR WEEKDIR/vo.json [MODEL_DIR] [name ...]"""
import os, sys, json, urllib.request
from xml.sax.saxutils import escape
import numpy as np

SR = 24000

def trim(x, thr=0.01):
    idx = np.where(np.abs(x) > thr)[0]
    if not len(idx): return x
    a, b = max(0, idx[0] - int(0.03 * SR)), min(len(x), idx[-1] + int(0.08 * SR))
    return x[a:b]

def azure_tts(text, voice, rate, key, region):
    ssml = (f"<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='en-NG'>"
            f"<voice name='{voice}'><prosody rate='{rate}'>{escape(text)}</prosody></voice></speak>")
    req = urllib.request.Request(
        f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1", data=ssml.encode("utf-8"),
        headers={"Ocp-Apim-Subscription-Key": key, "Content-Type": "application/ssml+xml",
                 "X-Microsoft-OutputFormat": "raw-24khz-16bit-mono-pcm", "User-Agent": "kepper-voiceover"})
    with urllib.request.urlopen(req, timeout=60) as r:
        pcm = r.read()
    return np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768.0

if __name__ == "__main__":
    week, cfg = sys.argv[1], sys.argv[2]
    data = json.load(open(cfg))
    engine = data.get("engine", "azure")
    rest = sys.argv[3:]
    model = rest.pop(0) if engine == "kokoro" else None
    only = [a for a in rest if not a.startswith("--")]
    voice = data.get("voice", "en-NG-EzinneNeural" if engine == "azure" else "af_heart")
    if engine == "azure":
        key, region = os.environ.get("AZURE_SPEECH_KEY"), os.environ.get("AZURE_SPEECH_REGION")
        if not key or not region: raise SystemExit("set AZURE_SPEECH_KEY and AZURE_SPEECH_REGION")
        say = lambda t: azure_tts(t, voice, data.get("rate", "-6%"), key, region)
    else:
        from kokoro_onnx import Kokoro
        k = Kokoro(os.path.join(model, "kokoro-v1.0.onnx"), os.path.join(model, "voices-v1.0.bin"))
        # American voices say "naira" wrong; respell for them only
        say = lambda t: np.asarray(k.create(t.replace("naira", "nyra"), voice=voice, speed=1.0, lang="en-us")[0], np.float32)
    out = os.path.join(week, "vo"); os.makedirs(out, exist_ok=True)
    for name, lines in data["videos"].items():
        if only and name not in only: continue
        for i, line in enumerate(lines):
            x = trim(say(line))
            x = x / max(np.abs(x).max(), 1e-6) * 0.89
            x.astype(np.float32).tofile(os.path.join(out, f"{name}-s{i}.f32"))
        print("vo", name, flush=True)
