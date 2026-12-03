import re, sys, subprocess, os, time
F = "/home/claude/fix"; THUMB = {"en": "e44a346f-image.png", "jp": "5d5895c6-image.png", "ko": "0506fb1c-image.png"}
TH = 1.0  # seconds the thumbnail is held as the first screen
def cues(L):
    s = open(f"{F}/{L}.srt").read()
    return [sum(float(x) * m for x, m in zip(re.split("[:,]", t)[:3], (3600, 60, 1))) + int(re.split("[:,]", t)[3]) / 1000
            for t in re.findall(r"(\d\d:\d\d:\d\d,\d{3}) -->", s)]
def run(L):
    c = cues(L); src = f"{F}/orig/{L}.mp4"
    D = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
    rate = int(86e6 * 8 / (D + TH) / 1000) - 180
    ins = ["-loop", "1", "-framerate", "30", "-t", str(TH), "-i", f"/mnt/user-data/uploads/{THUMB[L]}", "-i", src]
    fc = [f"[0:v]scale=2160:3840:flags=lanczos,setsar=1,format=yuv420p,fps=30[th]", "[1:v]setpts=PTS-STARTPTS,format=yuv420p[v0]"]
    last = "v0"
    for i in range(1, 6):
        t0 = c[i] - 0.2; t1 = c[i + 1] - 0.2
        ins += ["-i", f"{F}/bands/{L}_s{i}.png"]; k = i + 1
        fc.append(f"[{k}:v]format=rgba,loop=-1:1:0,fps=30,trim=duration={t1 - t0:.3f},fade=in:st=0:d=0.35:alpha=1,setpts=PTS-STARTPTS+{t0:.3f}/TB[b{i}]")
        fc.append(f"[{last}][b{i}]overlay=eof_action=pass:format=auto[v{i}]"); last = f"v{i}"
    fc.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={TH}[sa]")
    fc.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo[a1]")
    fc.append(f"[th][sa][{last}][a1]concat=n=2:v=1:a=1[v][a]")
    out = f"{F}/out/epic_fury_ep01_shorts_{L}.mp4"; os.makedirs(f"{F}/out", exist_ok=True); tmp = out[:-4] + ".tmp.mp4"
    t = time.time()
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-r", "30",
                    "-c:v", "libx264", "-preset", "veryfast", "-b:v", f"{rate}k", "-maxrate", f"{int(rate*1.5)}k", "-bufsize", f"{rate*2}k",
                    "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.2", "-g", "60", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", tmp], check=True)
    os.rename(tmp, out); print(L, "done", round(time.time() - t), "s", round(os.path.getsize(out) / 1e6, 1), "MB", flush=True)
for L in sys.argv[1:]: run(L)
