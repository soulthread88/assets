import json, requests, subprocess, asyncio, re, os, sys
S = json.load(open("scenes.json"))
TC = os.environ["TYPECAST_API_KEY"]
def clean(t): return re.sub(r"\s*—\s*", " ", t).strip()
def ko(i, text):
    out = f"tts/ko_{i:02d}.mp3"
    if os.path.exists(out): return
    r = requests.post("https://api.typecast.ai/v1/text-to-speech", headers={"X-API-KEY": TC},
        json={"voice_id": "tc_6296a815b958a8ed9610b189", "text": text, "model": "ssfm-v30", "language": "kor",
              "prompt": {"emotion_preset": "normal"}, "output": {"audio_format": "mp3", "audio_tempo": 1.0}}, timeout=120)
    if not r.ok: print("TC", r.status_code, r.text[:300]); sys.exit(1)
    open(out, "wb").write(r.content)
async def edge(L, i, text):
    import edge_tts
    out = f"tts/{L}_{i:02d}.mp3"
    if os.path.exists(out): return
    v = {"en": "en-US-BrianNeural", "jp": "ja-JP-KeitaNeural"}[L]
    await edge_tts.Communicate(text, v, rate=("+12%" if L=="jp" else "-4%")).save(out)
for L in ["ko", "en", "jp"]:
    for i, s in enumerate(S[L], 1):
        t = clean(" ".join(s["text"]))
        if L == "ko": ko(i, t)
        else: asyncio.run(edge(L, i, t))
    ds = [float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"tts/{L}_{i:02d}.mp3"])) for i in range(1, 14)]
    print(L, [round(d,1) for d in ds], "sum", round(sum(ds),1))
