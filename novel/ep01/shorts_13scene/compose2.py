import json, subprocess, sys, os, time
TH = {"en": "e44a346f-image.png", "jp": "5d5895c6-image.png", "ko": "0506fb1c-image.png"}
END = 3.0
def enc(rate): return ["-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-b:v", f"{rate}k", "-maxrate", f"{int(rate*1.5)}k", "-bufsize", f"{rate*2}k",
                       "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.2", "-g", "60", "-bf", "0", "-an"]
def ff(ins, fc, out, rate):
    if os.path.exists(out): return
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[o]", *enc(rate), out + ".tmp.mp4"], check=True)
    os.rename(out + ".tmp.mp4", out)
def run(L):
    T = json.load(open(f"tl_{L}.json")); d = f"layers/{L}"; sd = f"seg/{L}"; os.makedirs(sd, exist_ok=True)
    total = 1.0 + sum(s["dur"] for s in T) + END; rate = int(86e6 * 8 / total / 1000) - 180; t = time.time()
    ff(["-loop", "1", "-framerate", "30", "-t", "1.0", "-i", f"/mnt/user-data/uploads/{TH[L]}"], ["[0:v]scale=2160:3840:flags=lanczos,setsar=1,fps=30,format=yuv420p[o]"], f"{sd}/00.mp4", rate)
    for s in T:
        n = s["n"]; D = s["dur"]; ins = ["-i", f"bg/b{n:02d}.mp4", "-i", f"{d}/s{n:02d}_base.png"]
        fc = [f"[0:v]trim=duration={D},setpts=PTS-STARTPTS[bg]", f"[1:v]format=rgba,loop=-1:1:0,fps=30,trim=duration={D},fade=in:st=0:d=0.3:alpha=1[ba]", "[bg][ba]overlay=format=auto[x0]"]
        last = "x0"
        for j, c in enumerate(s["chunks"]):
            ins += ["-i", f"{d}/s{n:02d}_c{j}.png"]; t0 = max(0.0, c["t0"] - 0.12); t1 = D if j == len(s["chunks"]) - 1 else c["t1"] + 0.3
            fc.append(f"[{j+2}:v]format=rgba,loop=-1:1:0,fps=30,trim=duration={t1-t0:.3f},fade=in:st=0:d=0.25:alpha=1,setpts=PTS-STARTPTS+{t0:.3f}/TB[c{j}]")
            fc.append(f"[{last}][c{j}]overlay=eof_action=pass:format=auto[x{j+1}]"); last = f"x{j+1}"
        fo = f",fade=out:st={D-0.15:.3f}:d=0.15" if n != 13 else ""
        fc.append(f"[{last}]format=yuv420p,fade=in:st=0:d=0.15{fo}[o]")
        ff(ins, fc, f"{sd}/{n:02d}.mp4", rate); print(L, n, round(time.time() - t), flush=True)
    D13 = T[-1]["dur"]
    ff(["-ss", f"{D13:.3f}", "-i", "bg/b13.mp4", "-i", f"{d}/end.png"],
       [f"[0:v]trim=duration={END},setpts=PTS-STARTPTS[bg]", f"[1:v]format=rgba,loop=-1:1:0,fps=30,trim=duration={END},fade=in:st=0:d=0.5:alpha=1[eo]",
        f"[bg][eo]overlay=format=auto,format=yuv420p,fade=out:st={END-0.6}:d=0.6[o]"], f"{sd}/99.mp4", rate)
    # audio
    ains = []; afc = ["anullsrc=r=48000:cl=stereo,atrim=duration=1.0[a0]"]; labs = ["[a0]"]
    for i, s in enumerate(T, 1):
        ains += ["-i", s["audio"]]; ms = int(s["a_off"] * 1000)
        afc.append(f"[{i-1}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},apad,atrim=duration={s['dur']}[a{i}]"); labs.append(f"[a{i}]")
    afc.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={END}[ae]"); labs.append("[ae]")
    afc.append("".join(labs) + f"concat=n={len(labs)}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ains, "-filter_complex", ";".join(afc), "-map", "[a]", "-c:a", "aac", "-b:a", "160k", f"{sd}/audio.m4a"], check=True)
    segs = [f"{sd}/00.mp4"] + [f"{sd}/{s['n']:02d}.mp4" for s in T] + [f"{sd}/99.mp4"]
    open(f"{sd}/list.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in segs))
    out = f"out/epic_fury_ep01_shorts_{L}.mp4"; os.makedirs("out", exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{sd}/list.txt", "-i", f"{sd}/audio.m4a", "-map", "0:v", "-map", "1:a",
                    "-c", "copy", "-movflags", "+faststart", "-shortest", out + ".tmp.mp4"], check=True)
    os.rename(out + ".tmp.mp4", out); print("FINAL", L, round(total, 1), "s", round(os.path.getsize(out) / 1e6, 1), "MB", round(time.time() - t), "s", flush=True)
for L in sys.argv[1:]: run(L)
