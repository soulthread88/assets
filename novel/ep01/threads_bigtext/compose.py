import re, sys, subprocess, os, time
TH = 1.0; X, Y = 68, 430
def cues(L):
    s = open(f"{L}.srt").read()
    return [int(a) * 3600 + int(b) * 60 + int(c) + int(d) / 1000 for a, b, c, d in re.findall(r"(\d\d):(\d\d):(\d\d),(\d{3}) -->", s)]
def run(L):
    c = cues(L); src = f"orig/{L}.mp4"
    D = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
    rate = min(5000, int(86e6 * 8 / (D + TH) / 1000) - 180)
    ins = ["-loop", "1", "-framerate", "30", "-t", str(TH), "-i", f"orig/{L}_thumb.jpg", "-i", src]
    fc = ["[0:v]scale=2160:2700:flags=lanczos,setsar=1,format=yuv420p,fps=30[th]", "[1:v]setpts=PTS-STARTPTS,format=yuv420p[v0]"]; last = "v0"
    for i in range(1, 6):
        t0 = c[i] - 0.25; t1 = c[i + 1] - 0.25; k = i + 1
        ins += ["-i", f"bands/{L}_p{i}.png"]
        fc += [f"[{k}:v]format=rgba,loop=-1:1:0,fps=30,trim=duration={t1 - t0:.3f},fade=in:st=0:d=0.35:alpha=1,setpts=PTS-STARTPTS+{t0:.3f}/TB[b{i}]",
               f"[{last}][b{i}]overlay=eof_action=pass:format=auto[v{i}]"]; last = f"v{i}"
    ins += ["-i", "/home/claude/fix/sub_btn.png"]; te = c[6] + 0.2
    fc += [f"[7:v]format=rgba,loop=-1:1:0,fps=30,trim=duration={D - te:.3f},fade=in:st=0:d=0.45:alpha=1,setpts=PTS-STARTPTS+{te:.3f}/TB[sb]",
           f"[{last}][sb]overlay={X}:{Y}:eof_action=pass:format=auto,format=yuv420p[vm]",
           f"anullsrc=r=48000:cl=stereo,atrim=duration={TH}[sa]", "[1:a]aresample=48000,aformat=channel_layouts=stereo[a1]", "[th][sa][vm][a1]concat=n=2:v=1:a=1[v][a]"]
    out = f"out/epic_fury_ep01_threads_{L}.mp4"; os.makedirs("out", exist_ok=True); t = time.time()
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-r", "30",
                    "-c:v", "libx264", "-preset", "veryfast", "-b:v", f"{rate}k", "-maxrate", f"{int(rate * 1.5)}k", "-bufsize", f"{rate * 2}k",
                    "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.2", "-g", "60", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out + ".tmp.mp4"], check=True)
    os.rename(out + ".tmp.mp4", out); print(L, round(time.time() - t), "s", round(os.path.getsize(out) / 1e6, 1), "MB", flush=True)
for L in sys.argv[1:]: run(L)
