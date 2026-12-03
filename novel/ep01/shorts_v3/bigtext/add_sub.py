import subprocess, json, sys, re, os
F = "/home/claude/fix"; X, Y = 68, 1290   # 4K px: left margin of the end-card text, empty band above the title (safe zone)
def kf_before(src, t):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-skip_frame", "nokey", "-show_entries", "frame=pts_time", "-of", "csv=p=0", src], text=True)
    return max(float(x) for x in out.replace(",", " ").split() if x.strip() and float(x) <= t)
for L in sys.argv[1:]:
    src = f"{F}/out/epic_fury_ep01_shorts_{L}.mp4"
    last = re.findall(r"(\d\d):(\d\d):(\d\d),(\d{3}) -->", open(f"{F}/{L}.srt").read())[-1]
    tend = int(last[0]) * 3600 + int(last[1]) * 60 + int(last[2]) + int(last[3]) / 1000 + 1.0 - 0.2  # +1 s thumbnail
    k = kf_before(src, tend - 0.5); d = f"{F}/tail_{L}"; os.makedirs(d, exist_ok=True)
    br = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=bit_rate", "-of", "csv=p=0", src], text=True).strip()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-t", f"{k:.3f}", "-map", "0:v", "-c", "copy", f"{d}/head.mp4"], check=True)
    st = tend - k + 0.4
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{k:.3f}", "-i", src, "-i", f"{F}/sub_btn.png", "-filter_complex",
        f"[1:v]format=rgba,loop=-1:1:0,fps=30,fade=in:st={st:.3f}:d=0.45:alpha=1[b];[0:v][b]overlay={X}:{Y}:shortest=1:format=auto,format=yuv420p[v]",
        "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast", "-b:v", br, "-maxrate", str(int(int(br) * 1.5)), "-bufsize", str(int(br) * 2),
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.2", "-g", "60", "-r", "30", f"{d}/tail.mp4"], check=True)
    open(f"{d}/list.txt", "w").write(f"file '{d}/head.mp4'\nfile '{d}/tail.mp4'\n")
    out = f"{F}/out2/epic_fury_ep01_shorts_{L}.mp4"; os.makedirs(f"{F}/out2", exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{d}/list.txt", "-i", src, "-map", "0:v", "-map", "1:a",
                    "-c", "copy", "-movflags", "+faststart", out], check=True)
    print(L, "keyframe", k, "end card", round(tend, 2), "->", out, round(os.path.getsize(out) / 1e6, 1), "MB")
