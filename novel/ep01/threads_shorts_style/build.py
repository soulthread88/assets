import sys, os, json, re, subprocess, asyncio, importlib, base64
sys.path[:0] = ["/home/claude/th/build", "/home/claude/work/scripts", "/home/claude/sh"]
from data import sentences, silences, dur
TH = "/home/claude/th"; MAXC = {"ko": 50, "en": 100, "jp": 46}; SHIFT = 0.3
MOD = {"ko": "render_v2", "en": "render_en", "jp": "render_jp"}
def cues(L):
    s = open(f"{TH}/{L}.srt", encoding="utf-8").read()
    out = []
    for a, b, c, d, e, f, g, h, txt in re.findall(r"(\d\d):(\d\d):(\d\d),(\d{3}) --> (\d\d):(\d\d):(\d\d),(\d{3})\n(.*?)(?:\n\n|\Z)", s, re.S):
        out.append((int(a)*3600+int(b)*60+int(c)+int(d)/1000, int(e)*3600+int(f)*60+int(g)+int(h)/1000, txt.strip()))
    return out
def chunk(ss, L):
    out, cur = [], ""; sep = "" if L == "jp" else " "
    for s in ss:
        if cur and len(cur) + len(s) + 1 > MAXC[L]: out.append(cur); cur = s
        else: cur = (cur + sep + s) if cur else s
    if cur:
        if out and len(cur) < MAXC[L] * .35 and len(out[-1]) + len(cur) < MAXC[L] * 1.3: out[-1] += sep + cur
        else: out.append(cur)
    return out
def timeline(L):
    R = importlib.import_module(MOD[L]); K = R.K; picks = K.PLATFORMS["threads"][2]
    C = cues(L); D = dur(f"{TH}/orig/{L}.mp4"); b = [c[0] - SHIFT for c in C[1:]]  # page/end start times
    pages = []
    for k, n in enumerate(picks):
        p = R.PG[n]; t0, t1 = b[k], b[k + 1]; a0, a1, text = C[k + 1]
        wav = f"aud_{L}_{k}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a0:.3f}", "-to", f"{a1:.3f}", "-i", f"{TH}/orig/{L}.mp4", "-vn", "-ac", "1", wav], check=True)
        ch = chunk(sentences(text, L), L); AD = dur(wav); sil = silences(wav); w = [len(x) for x in ch]; acc = 0; bb = []
        for x in w[:-1]:
            acc += x; est = AD * acc / sum(w)
            cand = [q for q in sil if abs(q - est) < 2.0 and (not bb or q > bb[-1] + 1.0)]
            bb.append(min(cand, key=lambda q: abs(q - est)) if cand else est)
        bb = [0.0] + bb + [AD]; off = a0 - t0
        pages.append(dict(n=k + 1, total=len(picks), page=n, novel=p["kind"] != "news", loc=p.get("loc") or p.get("tag") or "", h=p.get("h2") or "",
                          media=p["media"], alt=p.get("alt", False), start=round(t0, 3), dur=round(t1 - t0, 3),
                          chunks=[dict(text=x, t0=round(off + bb[i], 3), t1=round(off + bb[i + 1], 3)) for i, x in enumerate(ch)]))
    return dict(cover_end=round(b[0], 3), end_start=round(b[-1], 3), total=round(D, 3), pages=pages, ui=dict(K.UI) if hasattr(K, "UI") else {})
if __name__ == "__main__":
    for L in ["ko", "en", "jp"]:
        T = timeline(L); json.dump(T, open(f"tl_{L}.json", "w"), ensure_ascii=False, indent=1)
        print(L, T["cover_end"], T["end_start"], T["total"], [(p["page"], p["dur"], len(p["chunks"]), p["h"]) for p in T["pages"]])
