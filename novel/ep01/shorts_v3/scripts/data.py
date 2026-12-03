"""Build per-language timeline: segments, caption chunks, timings (from existing narration + silence snap)."""
import sys, re, json, subprocess, importlib
A = "/home/claude/assets/novel/ep01"
sys.path[:0] = [A + "/platform_ko", A + "/platform_en/scripts"]
AUD = "/home/claude/audio/novel/ep01"
MOD = {"ko": "content_v2", "en": "content_en", "jp": "content_jp"}
PAGES = {"ko": [1, 2, 3, 4, 5, 6], "en": [1, 2, 3, 4, 5], "jp": [1, 2, 3, 4, 5]}
MEDIA = {1: ("battleship", "img:img_b2_prep"), 2: ("jet", "smoke_plume"), 3: ("smoke_tl", "phone"),
         4: ("bw_storm", "vigil"), 5: ("city_night", "storm_city"), 6: ("sky_blue", "sky_blue2")}
MAXC = {"ko": 78, "en": 150, "jp": 72}
LEAD, TAIL = 0.35, 0.55

def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))

def sentences(t, L):
    if L == "jp":
        return [s for s in re.findall(r"[^。]+。?", t) if s.strip()]
    prot = t
    for ab in ["D.C.", "p.m.", "a.m.", "U.S.", "Feb.", "Mr.", "Dr."]:
        prot = prot.replace(ab, ab.replace(".", "§"))
    ss = re.split(r"(?<=[.!?])\s+", prot)
    return [s.replace("§", ".").strip() for s in ss if s.strip()]

def chunk(ss, L):
    out, cur = [], ""
    sep = "" if L == "jp" else " "
    for s in ss:
        if cur and len(cur) + len(s) + 1 > MAXC[L]:
            out.append(cur); cur = s
        else:
            cur = (cur + sep + s) if cur else s
    if cur:
        # merge a very short tail into previous chunk
        if out and len(cur) < MAXC[L] * 0.28 and len(out[-1]) + len(cur) < MAXC[L] * 1.25: out[-1] += sep + cur
        else: out.append(cur)
    return out

def silences(f):
    r = subprocess.run(["ffmpeg", "-i", f, "-af", "silencedetect=noise=-32dB:d=0.18", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    return [((a + b) / 2) for a, b in zip(st, en)]

def times(chunks, f):
    D = dur(f); sil = silences(f)
    w = [len(c) for c in chunks]; T = sum(w); acc = 0; bounds = []
    for x in w[:-1]:
        acc += x; est = D * acc / T
        cand = [s for s in sil if abs(s - est) < 2.2 and (not bounds or s > bounds[-1] + 1.0)]
        bounds.append(min(cand, key=lambda s: abs(s - est)) if cand else est)
    b = [0.0] + bounds + [D]
    return D, [(round(b[i], 3), round(b[i + 1], 3)) for i in range(len(chunks))]

def build(L):
    K = importlib.import_module(MOD[L])
    P = {p["n"]: p for p in K.PAGES}
    segs = []
    cf = f"{AUD}/{L}_v2/ep01_{L}_cover_shorts.mp3"
    segs.append(dict(kind="cover", audio=cf, a_off=0.5, dur=round(0.5 + dur(cf) + 0.9, 3), media=["img:img_spruance"]))
    n = len(PAGES[L])
    for i, pn in enumerate(PAGES[L], 1):
        p = P[pn]; f = f"{AUD}/{L}_v2/ep01_{L}_p{pn:02d}.mp3"
        ch = chunk(sentences(p["text"], L), L); D, tt = times(ch, f)
        segs.append(dict(kind=p["kind"], n=pn, idx=i, total=n, loc=p.get("loc") or p.get("tag"), h2=p.get("h2"),
                         audio=f, a_off=LEAD, dur=round(LEAD + D + TAIL, 3), media=list(MEDIA[pn]),
                         chunks=[dict(text=c, t0=round(LEAD + a, 3), t1=round(LEAD + b, 3)) for c, (a, b) in zip(ch, tt)]))
    ef = f"{AUD}/{L}_v2/ep01_{L}_end.mp3"
    segs.append(dict(kind="end", audio=ef, a_off=0.4, dur=round(0.4 + dur(ef) + 1.8, 3), media=["sunset_sea"]))
    return segs

if __name__ == "__main__":
    for L in ["ko", "en", "jp"]:
        s = build(L); json.dump(s, open(f"timeline_{L}.json", "w"), ensure_ascii=False, indent=1)
        print(L, "total", round(sum(x["dur"] for x in s), 1), "s", [len(x.get("chunks", [])) for x in s])
        for x in s[1:2]:
            for c in x["chunks"]: print("  ", c["t0"], c["t1"], c["text"][:60])
