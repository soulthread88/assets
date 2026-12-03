import json, re, subprocess, sys
sys.path.insert(0, "/home/claude/work/scripts")
from data import sentences, silences, dur
S = json.load(open("scenes.json"))
MAXC = {"ko": 50, "en": 100, "jp": 46}
GAP = {"ko": (0.3, 0.45), "en": (0.3, 0.4), "jp": (0.15, 0.2)}
def chunk(ss, L):
    out, cur = [], ""; sep = "" if L == "jp" else " "
    for s in ss:
        if cur and len(cur) + len(s) + 1 > MAXC[L]: out.append(cur); cur = s
        else: cur = (cur + sep + s) if cur else s
    if cur:
        if out and len(cur) < MAXC[L] * 0.35 and len(out[-1]) + len(cur) < MAXC[L] * 1.3: out[-1] += sep + cur
        else: out.append(cur)
    return out
def times(chunks, f):
    D = dur(f); sil = silences(f); w = [len(c) for c in chunks]; T = sum(w); acc = 0; b = []
    for x in w[:-1]:
        acc += x; est = D * acc / T
        cand = [s for s in sil if abs(s - est) < 2.0 and (not b or s > b[-1] + 1.0)]
        b.append(min(cand, key=lambda s: abs(s - est)) if cand else est)
    b = [0.0] + b + [D]; return D, list(zip(b[:-1], b[1:]))
for L in ["ko", "en", "jp"]:
    lead, tail = GAP[L]; segs = []
    for i, s in enumerate(S[L], 1):
        text = re.sub(r"\s*—\s*", " ", " ".join(s["text"])).strip()
        text = re.sub(r"\s+1화 끝\..*$|\s+End of Episode 1.*$|\s+第1話.*終.*$", "", text) if i == 13 else text
        ss = sentences(text, L); ch = chunk(ss, L); f = f"tts/{L}_{i:02d}.mp3"; D, tt = times(ch, f)
        segs.append(dict(n=i, novel=s["novel"], loc=s["loc"], h=s["h"], audio=f, a_off=lead, dur=round(lead + D + tail, 3),
                         chunks=[dict(text=c, t0=round(lead + a, 3), t1=round(lead + b, 3)) for c, (a, b) in zip(ch, tt)]))
    json.dump(segs, open(f"tl_{L}.json", "w"), ensure_ascii=False, indent=1)
    print(L, round(sum(x["dur"] for x in segs) + 1 + 3, 1), [len(x["chunks"]) for x in segs])
print(S["en"][12]["text"], S["jp"][12]["text"])
