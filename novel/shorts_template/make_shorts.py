#!/usr/bin/env python3
"""EPIC FURY Shorts video template — one command per episode.

Input (same structure as EP01):
  htmls/novels/novel_{kr,en,jp}_shorts_epNN.html   13-ish <main class="sh-stage"> scenes
  imgs/novel/epNN/platform_{ko,en,jp}/epic_fury_epNN_shorts_{L}.png   thumbnail (first 1 s)
Output: out/epNN/epic_fury_epNN_shorts_{L}.mp4 (2160x3840, 30 fps, <=3 min, <100 MB) + .srt

  python3 make_shorts.py --ep 02                 # all languages, full render
  python3 make_shorts.py --ep 02 --lang ko        # one language
  python3 make_shorts.py --ep 02 --preview        # stop after a frame contact sheet (fast check)
  python3 make_shorts.py --ep 02 --upload /home/claude   # also commit to the cloned repos under that folder

Env: TYPECAST_API_KEY (Korean narration, Typecast 'Inhwa'). English/Japanese use free Edge voices.
Needs: ffmpeg, python3 (requests, Pillow, playwright, edge-tts), Google Chrome or Playwright Chromium, Noto CJK + Inter fonts.
"""
import argparse, asyncio, base64, html, json, os, re, subprocess, sys, time
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(HERE, "config.json"), encoding="utf-8"))
OWN = C["repo_owner"]; FPS = C["fps"]; W, H = C["size"]

def sh(*a, **k): return subprocess.run(list(a), check=True, **k)
def dur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
def get(url, out):
    if os.path.exists(out): return out
    r = requests.get(url, timeout=600, stream=True); r.raise_for_status()
    with open(out + ".part", "wb") as f:
        for b in r.iter_content(1 << 20): f.write(b)
    os.rename(out + ".part", out); return out

# ---------- 1. parse the shorts HTML ----------
def parse(L, ep, wd):
    name = C["langs"][L]["html"].format(ep=ep)
    f = get(C["html_url"].format(owner=OWN, html=name), f"{wd}/{name}")
    s = open(f, encoding="utf-8").read()
    t = lambda r, p: html.unescape(re.sub("<[^>]+>", "", (re.search(r, p, re.S) or [None, ""])[1])).strip()
    hdr = (t(r'class="tag">(.*?)</span>', s), t(r'class="logo">(.*?)</span>', s), re.sub(r"\s*\d+/\d+$", "", t(r'sh-meta-row">(.*?)</div>', s)).strip())
    scenes = []
    for p in re.split(r'<main class="sh-stage', s)[1:]:
        v = re.search(r'<source src="(https://[^"]+\.mp4)"', p)
        body = re.search(r'sh-text">(.*?)</div>', p, re.S)
        scenes.append(dict(novel="sh-novel" in p[:40], loc=t(r'sh-scene-tag">(.*?)</div>', p), h=t(r'sh-heading">(.*?)</h2>', p),
                           text=[html.unescape(re.sub("<[^>]+>", "", x)).strip() for x in re.findall(r"<p[^>]*>(.*?)</p>", body.group(1), re.S)] if body else [],
                           video=v.group(1) if v else None))
    return hdr, scenes

_tree = None
def media(url, wd):
    """HTML points at soulthread88.github.io/videos/...; fall back to finding the file by name in the videos repo."""
    global _tree
    base = os.path.basename(url); out = f"{wd}/media/{base}"; os.makedirs(f"{wd}/media", exist_ok=True)
    if os.path.exists(out): return out
    tries = [url, url.replace(f"https://{OWN}.github.io/videos/", f"https://raw.githubusercontent.com/{OWN}/videos/main/")]
    for u in tries:
        try: return get(u, out)
        except Exception: pass
    if _tree is None:
        _tree = [x["path"] for x in requests.get(f"https://api.github.com/repos/{OWN}/videos/git/trees/main?recursive=1", timeout=60).json()["tree"]]
    stem = base[:-4]
    cand = sorted([p for p in _tree if os.path.basename(p).startswith(stem) and p.endswith(".mp4")], key=len)
    if not cand: raise SystemExit(f"media not found: {url}")
    return get(f"https://raw.githubusercontent.com/{OWN}/videos/main/{cand[0]}", out)

# ---------- 2. narration ----------
def scene_text(L, s, last):
    return " ".join(s["text"]).strip()  # keep dashes and every sentence's own punctuation
def tts(L, ep, scenes, wd, speed=1.0):
    cfg = C["langs"][L]; os.makedirs(f"{wd}/tts", exist_ok=True); files = []
    for i, s in enumerate(scenes, 1):
        out = f"{wd}/tts/{L}_{i:02d}.mp3"; files.append(out)
        if os.path.exists(out): continue
        text = scene_text(L, s, i == len(scenes))
        if cfg["tts"] == "typecast":
            r = requests.post("https://api.typecast.ai/v1/text-to-speech", headers={"X-API-KEY": os.environ["TYPECAST_API_KEY"]},
                              json={"voice_id": cfg["voice"], "text": text, "model": "ssfm-v30", "language": cfg["tc_lang"],
                                    "prompt": {"emotion_preset": "normal"}, "output": {"audio_format": "mp3", "audio_tempo": round(speed, 2)}}, timeout=180)
            if not r.ok: raise SystemExit(f"Typecast {r.status_code}: {r.text[:300]}")
            open(out, "wb").write(r.content)
        else:
            import edge_tts
            rate = int(round(cfg["rate"] + (speed - 1) * 100))
            asyncio.run(edge_tts.Communicate(text, cfg["voice"], rate=f"{rate:+d}%").save(out))
    return files

# ---------- 3. timeline (caption chunks timed to pauses in the narration) ----------
def sentences(t, L):
    if L == "jp": return [x for x in re.findall(r"[^。]+。?", t) if x.strip()]
    p = t
    for ab in ["D.C.", "p.m.", "a.m.", "U.S.", "M/V", "Mr.", "Dr.", "No."]: p = p.replace(ab, ab.replace(".", "§"))
    return [x.replace("§", ".").strip() for x in re.split(r"(?<=[.!?])\s+", p) if x.strip()]
def chunk(ss, L):
    m = C["langs"][L]["chunk"]; sep = "" if L == "jp" else " "; out, cur = [], ""
    for s in ss:
        if cur and len(cur) + len(s) + 1 > m: out.append(cur); cur = s
        else: cur = (cur + sep + s) if cur else s
    if cur:
        if out and len(cur) < m * .35 and len(out[-1]) + len(cur) < m * 1.3: out[-1] += sep + cur
        else: out.append(cur)
    return out
PRE, LEAD = 0.5, 0.55  # captions appear 0.5 s before the words are heard
_WM = None
def _sil(f):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", f, "-af", "silencedetect=noise=-35dB:d=0.15", "-f", "null", "-"], capture_output=True, text=True).stderr
    return [(-1.0, 0.0)] + list(zip([float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r)], [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]))
def onsets(f, L, chunks):
    """Speech start of each chunk: Whisper word timestamps, then snapped to the edge of the pause before it."""
    global _WM
    import difflib, numpy as np
    from faster_whisper import WhisperModel
    if _WM is None: _WM = WhisperModel("small", device="cpu", compute_type="int8")
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    segs, _ = _WM.transcribe(a, language={"jp": "ja"}.get(L, L), word_timestamps=True, beam_size=1)
    norm = lambda x: re.sub(r"[\W_]+", "", x.lower()); wc, ws = [], []
    for sg in segs:
        for w in sg.words:
            for ch in norm(w.word): wc.append(ch); ws.append(w.start)
    sc, st = [], []
    for c in chunks: st.append(len(sc)); sc += list(norm(c))
    m = {}
    for b in difflib.SequenceMatcher(None, sc, wc, autojunk=False).get_matching_blocks():
        for k in range(b.size): m[b.a + k] = b.b + k
    S = _sil(f); out = []
    for i0 in st:
        j = next((m[i] for i in range(i0, min(i0 + 12, len(sc))) if i in m), None)
        if j is None: out.append(None); continue
        x = ws[j]
        for p, q in S:
            if p - 0.02 <= x < q - 0.02: x = q; break
        else:
            back = [q for p, q in S if x - 0.5 <= q < x]
            if back: x = max(back)
        out.append(x)
    return out
def timeline(L, scenes, files):
    lead, tail = C["langs"][L]["gap"]; lead = max(lead, LEAD); strip = C["langs"][L].get("strip"); T = []
    for i, (s, f) in enumerate(zip(scenes, files), 1):
        text = scene_text(L, s, i == len(scenes))
        if i == len(scenes) and strip: text = re.sub(strip, "", text).strip() or text
        ch = chunk(sentences(text, L), L); D = dur(f); o = onsets(f, L, ch)
        for k in range(len(o)):  # fill any unmatched chunk proportionally
            if o[k] is None: o[k] = D * sum(len(c) for c in ch[:k]) / sum(len(c) for c in ch)
        dd = round(lead + D + tail, 3); t0 = [max(0.0, round(lead + x - PRE, 3)) for x in o]
        T.append(dict(n=i, total=len(scenes), novel=s["novel"], loc=s["loc"], h=s["h"], audio=f, a_off=lead, dur=dd, video=s["video"],
                      chunks=[dict(text=c, t0=t0[k], t1=(round(t0[k + 1] - 0.05, 3) if k + 1 < len(ch) else dd)) for k, c in enumerate(ch)]))
    return T
def total_sec(T): return C["thumb_sec"] + sum(s["dur"] for s in T) + C["end_sec"]

# ---------- 4. overlay layers (HTML → transparent 4K PNG) ----------
def css(L):
    c = C["langs"][L]; f = C["font_px"]
    return f"""*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1920px;background:transparent;overflow:hidden;font-family:'{c["sans"]}',sans-serif;color:#fff;word-break:{c["word_break"]};line-break:strict;overflow-wrap:break-word;-webkit-font-smoothing:antialiased}}
.a{{position:absolute}} em{{font-style:normal;color:#f4bd3f}}
.gt{{left:0;top:0;width:1080px;height:760px;background:linear-gradient(180deg,rgba(2,9,20,.9) 0%,rgba(2,9,20,.6) 50%,rgba(2,9,20,0) 100%)}}
.gb{{left:0;top:1180px;width:1080px;height:740px;background:linear-gradient(180deg,rgba(2,9,20,0),rgba(2,9,20,.75))}}
.hdr{{left:64px;top:252px;width:832px;display:flex;justify-content:space-between;align-items:flex-end;padding-bottom:14px;border-bottom:3px solid #f4bd3f}}
.tg{{color:#f4bd3f;font-weight:900;font-size:30px;letter-spacing:.04em}} .lg{{font-weight:900;font-size:{f["brand"]}px;line-height:1.1;text-shadow:0 2px 8px #000}}
.mt{{color:#f4bd3f;font-weight:800;font-size:30px;white-space:nowrap;text-shadow:0 2px 6px #000}}
.top{{left:64px;top:380px;width:832px;text-align:center}}
.pill{{display:inline-block;font-weight:900;font-size:{f["pill"]}px;padding:6px 18px;border-radius:6px;background:#d92d3a;color:#fff;letter-spacing:.04em}}
.pill.nv{{background:#06152d;border:3px solid #f4bd3f;color:#f4bd3f}}
.loc{{margin-top:16px;color:#f4bd3f;font-weight:800;font-size:{f["loc"]}px;line-height:1.25;text-shadow:0 2px 8px #000,0 0 2px #000}}
.hd{{margin-top:12px;font-weight:900;font-size:{f["heading"]}px;line-height:1.15;text-shadow:0 4px 14px rgba(0,0,0,.85),0 0 3px #000}}
.pn{{left:64px;width:832px;background:rgba(3,10,24,.66);border-top:6px solid #f4bd3f;border-radius:16px;padding:36px 36px 40px;text-align:center;box-shadow:0 18px 60px rgba(0,0,0,.45)}}
.tx{{font-size:{f["body"]}px;font-weight:700;line-height:1.38;text-shadow:0 3px 6px #000,0 0 3px #000}}
.tx.sf{{font-family:'{c["serif"]}',serif}}"""
def page(L, body): return f"<!doctype html><html><head><meta charset='utf-8'><style>{css(L)}</style></head><body>{body}</body></html>"
def header(hdr, right): return f"<div class='a hdr'><div><div class='tg'>{hdr[0]}</div><div class='lg'>{hdr[1]}</div></div><div class='mt'>{right}</div></div>"
async def layers(L, ep, hdr, T, wd, sub_png):
    from playwright.async_api import async_playwright
    c = C["langs"][L]; f = C["font_px"]; d = f"{wd}/layers/{L}"; os.makedirs(d, exist_ok=True)
    sub = "data:image/png;base64," + base64.b64encode(open(sub_png, "rb").read()).decode()
    async with async_playwright() as p:
        exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
        b = await p.chromium.launch(executable_path=exe)
        pg = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=W / 1080)
        async def shot(htm, out):
            await pg.set_content(htm); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(40)
            await pg.screenshot(path=out, omit_background=True)
        for s in T:
            pill = f"<span class='pill{' nv' if s['novel'] else ''}'>FICTION · {c['tag'][1 if s['novel'] else 0]}</span>"
            await shot(page(L, "<div class='a gt'></div><div class='a gb'></div>" + header(hdr, f"{hdr[2]}&nbsp;&nbsp;{s['n']}/{s['total']}") +
                            f"<div class='a top' id='T'>{pill}<div class='loc'>{s['loc']}</div><div class='hd'>{s['h']}</div></div>"), f"{d}/s{s['n']:02d}_base.png")
            te = await pg.evaluate("(()=>{var t=document.getElementById('T');return t.offsetTop+t.offsetHeight})()")
            for j, ch in enumerate(s["chunks"]):
                await shot(page(L, f"<div class='a pn' id='P'><div class='tx{' sf' if s['novel'] else ''}'>{ch['text']}</div></div>"
                    f"<script>var p=document.getElementById('P'),t=p.firstChild,lo={te + 30},hi=1460,fs={f['body']};"
                    f"function pos(){{var h=p.offsetHeight;p.style.top=Math.max(lo,Math.round(lo+(hi-lo-h)/2))+'px';}}pos();"
                    f"while(p.offsetTop+p.offsetHeight>1470&&fs>{f['body_min']}){{fs--;t.style.fontSize=fs+'px';pos();}}</script>"), f"{d}/s{s['n']:02d}_c{j}.png")
        nxt = int(ep) + 1
        await shot(page(L, "<div class='a gt'></div><div class='a gb' style='top:700px;height:1220px'></div>" + header(hdr, hdr[2]) +
            f"<div class='a' style='left:64px;top:470px;width:832px;text-align:center'><img src='{sub}' style='width:640px'></div>"
            f"<div class='a' style='left:64px;top:820px;width:832px;text-align:center'><div class='hd' style='font-size:110px'>{c['end_title'].format(next=nxt)}</div>"
            f"<div class='loc' style='margin-top:26px;font-size:46px'>{c['end_sub']}</div></div>"), f"{d}/end.png")
        await b.close()

# ---------- 5. backgrounds (graded 4K loop per scene, shared by all languages) ----------
def backgrounds(TT, wd):
    os.makedirs(f"{wd}/bg", exist_ok=True); n = max(len(T) for T in TT.values())
    for i in range(1, n + 1):
        D = max(T[i - 1]["dur"] for T in TT.values() if len(T) >= i) + 0.3 + (C["end_sec"] + 0.2 if i == n else 0)
        out = f"{wd}/bg/b{i:02d}.mp4"
        if os.path.exists(out) and dur(out) >= D - 0.05: continue
        src = media(next(T[i - 1]["video"] for T in TT.values() if len(T) >= i), wd)
        sh("ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", src, "-filter_complex",
           f"[0:v]setpts=1.5*PTS,fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,trim=duration={D:.3f},setpts=PTS-STARTPTS,"
           "eq=contrast=1.05:saturation=0.93:brightness=-0.02,vignette=angle=PI/5,format=yuv420p[v]",
           "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-g", "30", out + ".tmp.mp4")
        os.rename(out + ".tmp.mp4", out); print("  bg", i, round(D, 1), flush=True)

# ---------- 6. render: one file per scene → concat copy → mux narration ----------
def render(L, ep, T, wd, thumb):
    d = f"{wd}/layers/{L}"; sd = f"{wd}/seg/{L}"; os.makedirs(sd, exist_ok=True)
    tot = total_sec(T); rate = int(C["max_mb"] * 8e6 / tot / 1000) - 180; END = C["end_sec"]
    enc = ["-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-b:v", f"{rate}k", "-maxrate", f"{int(rate * 1.5)}k", "-bufsize", f"{rate * 2}k",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.2", "-g", "60", "-bf", "0", "-an"]
    def ff(ins, fc, out):
        if os.path.exists(out): return
        sh("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[o]", *enc, out + ".tmp.mp4"); os.rename(out + ".tmp.mp4", out)
    ff(["-loop", "1", "-framerate", str(FPS), "-t", str(C["thumb_sec"]), "-i", thumb],
       [f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,fps={FPS},format=yuv420p[o]"], f"{sd}/00.mp4")
    last_n = T[-1]["n"]
    for s in T:
        n, D = s["n"], s["dur"]; ins = ["-i", f"{wd}/bg/b{n:02d}.mp4", "-i", f"{d}/s{n:02d}_base.png"]
        fc = [f"[0:v]trim=duration={D},setpts=PTS-STARTPTS[bg]", f"[1:v]format=rgba,loop=-1:1:0,fps={FPS},trim=duration={D},fade=in:st=0:d=0.3:alpha=1[ba]", "[bg][ba]overlay=format=auto[x0]"]
        lab = "x0"
        for j, c in enumerate(s["chunks"]):
            ins += ["-i", f"{d}/s{n:02d}_c{j}.png"]; t0 = c["t0"]; t1 = D if j == len(s["chunks"]) - 1 else c["t1"] + 0.3
            fc += [f"[{j + 2}:v]format=rgba,loop=-1:1:0,fps={FPS},trim=duration={t1 - t0:.3f},fade=in:st=0:d=0.25:alpha=1,setpts=PTS-STARTPTS+{t0:.3f}/TB[c{j}]",
                   f"[{lab}][c{j}]overlay=eof_action=pass:format=auto[x{j + 1}]"]; lab = f"x{j + 1}"
        fo = f",fade=out:st={D - 0.15:.3f}:d=0.15" if n != last_n else ""
        fc.append(f"[{lab}]format=yuv420p,fade=in:st=0:d=0.15{fo}[o]")
        ff(ins, fc, f"{sd}/{n:02d}.mp4"); print(f"  {L} scene {n}/{last_n}", flush=True)
    ff(["-ss", f"{T[-1]['dur']:.3f}", "-i", f"{wd}/bg/b{last_n:02d}.mp4", "-i", f"{d}/end.png"],
       [f"[0:v]trim=duration={END},setpts=PTS-STARTPTS[bg]", f"[1:v]format=rgba,loop=-1:1:0,fps={FPS},trim=duration={END},fade=in:st=0:d=0.5:alpha=1[eo]",
        f"[bg][eo]overlay=format=auto,format=yuv420p,fade=out:st={END - 0.6}:d=0.6[o]"], f"{sd}/99.mp4")
    ains, afc, labs = [], [f"anullsrc=r=48000:cl=stereo,atrim=duration={C['thumb_sec']}[a0]"], ["[a0]"]
    for i, s in enumerate(T, 1):
        ains += ["-i", s["audio"]]; ms = int(s["a_off"] * 1000)
        afc.append(f"[{i - 1}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},apad,atrim=duration={s['dur']}[a{i}]"); labs.append(f"[a{i}]")
    afc += [f"anullsrc=r=48000:cl=stereo,atrim=duration={END}[ae]", "".join(labs) + "[ae]" + f"concat=n={len(labs) + 1}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]"]
    sh("ffmpeg", "-v", "error", "-y", *ains, "-filter_complex", ";".join(afc), "-map", "[a]", "-c:a", "aac", "-b:a", "160k", f"{sd}/audio.m4a")
    segs = [f"{sd}/00.mp4"] + [f"{sd}/{s['n']:02d}.mp4" for s in T] + [f"{sd}/99.mp4"]
    open(f"{sd}/list.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in segs))
    out = f"{wd}/out/epic_fury_ep{ep}_shorts_{L}.mp4"; os.makedirs(f"{wd}/out", exist_ok=True)
    sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{sd}/list.txt", "-i", f"{sd}/audio.m4a", "-map", "0:v", "-map", "1:a",
       "-c", "copy", "-movflags", "+faststart", "-shortest", out + ".tmp.mp4"); os.rename(out + ".tmp.mp4", out)
    return out

def srt(L, ep, T, wd):
    def ts(t): return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round((t % 1) * 1000)) % 1000:03d}"
    t, n, out = C["thumb_sec"], 1, []
    for s in T:
        for c in s["chunks"]: out.append(f"{n}\n{ts(t + c['t0'])} --> {ts(t + c['t1'])}\n{c['text']}\n"); n += 1
        t += s["dur"]
    p = f"{wd}/out/epic_fury_ep{ep}_shorts_{L}.srt"; open(p, "w", encoding="utf-8").write("\n".join(out)); return p

def preview(L, T, wd, thumb):
    """Contact sheet: thumbnail + 1st caption of every 3rd scene + end card, composited on the graded backgrounds (no encode)."""
    from PIL import Image
    d = f"{wd}/layers/{L}"; ims = [Image.open(thumb).convert("RGB").resize((360, 640))]
    for s in T[::3] + [None]:
        n = s["n"] if s else T[-1]["n"]; fr = f"{wd}/tmp_bg{n}.png"
        sh("ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", f"{wd}/bg/b{n:02d}.mp4", "-frames:v", "1", fr)
        im = Image.open(fr).convert("RGBA")
        for lay in ([f"{d}/s{n:02d}_base.png", f"{d}/s{n:02d}_c0.png"] if s else [f"{d}/end.png"]): im.alpha_composite(Image.open(lay))
        ims.append(im.convert("RGB").resize((360, 640)))
    sheet = Image.new("RGB", (360 * len(ims), 640)); [sheet.paste(x, (360 * k, 0)) for k, x in enumerate(ims)]
    p = f"{wd}/out/preview_{L}.jpg"; os.makedirs(f"{wd}/out", exist_ok=True); sheet.save(p, quality=85); return p

def upload(ep, L, T, files, root):
    msg = f"EP{ep} shorts ({L}): video, subtitles, narration [make_shorts template]"
    tl = {"ko": "kr", "en": "en", "jp": "jp"}[L]; groups = {}
    def add(spec, src, **kw):
        repo, path = spec.split(":", 1); path = path.format(ep=ep, L=L, tl=tl, **kw)
        dst = os.path.join(root, repo, path); os.makedirs(os.path.dirname(dst), exist_ok=True)
        sh("cp", src, dst); groups.setdefault(repo, []).append(path)
    add(C["upload"]["video"], files["mp4"]); add(C["upload"]["srt"], files["srt"])
    for s in T: add(C["upload"]["audio"], s["audio"], n=f"{s['n']:02d}")
    for repo, paths in groups.items():
        g = os.path.join(root, repo); sh("git", "-C", g, "add", "--sparse", *paths)
        if subprocess.run(["git", "-C", g, "diff", "--cached", "--quiet"]).returncode:
            sh("git", "-C", g, "commit", "-qm", msg); sh("git", "-C", g, "-c", "push.negotiate=true", "push", "origin", "HEAD:main")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--ep", required=True); ap.add_argument("--lang", nargs="*", default=["ko", "en", "jp"])
    ap.add_argument("--work", default=os.path.join(HERE, "work")); ap.add_argument("--preview", action="store_true"); ap.add_argument("--upload")
    a = ap.parse_args(); ep = f"{int(a.ep):02d}"; wd = os.path.join(a.work, f"ep{ep}"); os.makedirs(wd, exist_ok=True); t0 = time.time()
    sub = get(C["subscribe_url"].format(owner=OWN), f"{wd}/subscribe.png")
    TT, HD, TH = {}, {}, {}
    for L in a.lang:
        hdr, scenes = parse(L, ep, wd); HD[L] = hdr
        TH[L] = get(C["thumb_url"].format(owner=OWN, ep=ep, L=L), f"{wd}/thumb_{L}.png")
        speed = 1.0
        for _ in range(4):  # keep each video inside the Shorts limit by nudging the voice speed
            files = tts(L, ep, scenes, wd, speed); T = timeline(L, scenes, files); tot = total_sec(T)
            if tot <= C["target_max_sec"]: break
            speed = round(speed * (tot - C["thumb_sec"] - C["end_sec"]) / (C["target_max_sec"] - C["thumb_sec"] - C["end_sec"] - 1), 3)
            print(f"  {L}: {tot:.1f}s too long → voice speed x{speed}"); [os.remove(f) for f in files]
        TT[L] = T; json.dump(T, open(f"{wd}/timeline_{L}.json", "w"), ensure_ascii=False, indent=1)
        print(f"{L}: {len(T)} scenes, {total_sec(T):.1f}s", flush=True)
        asyncio.run(layers(L, ep, hdr, T, wd, sub))
    backgrounds(TT, wd)
    for L in a.lang:
        if a.preview: print("preview:", preview(L, TT[L], wd, TH[L])); continue
        mp4 = render(L, ep, TT[L], wd, TH[L]); s = srt(L, ep, TT[L], wd)
        print(f"DONE {mp4}  {dur(mp4):.1f}s  {os.path.getsize(mp4) / 1e6:.1f}MB  ({time.time() - t0:.0f}s elapsed)", flush=True)
        if a.upload: upload(ep, L, TT[L], {"mp4": mp4, "srt": s}, a.upload)

if __name__ == "__main__": main()
