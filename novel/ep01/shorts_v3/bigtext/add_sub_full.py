import subprocess, sys, re, os
F = "/home/claude/fix"; X, Y = 68, 1290
for L in sys.argv[1:]:
    src = f"{F}/out/epic_fury_ep01_shorts_{L}.mp4"
    last = re.findall(r"(\d\d):(\d\d):(\d\d),(\d{3}) -->", open(f"{F}/{L}.srt").read())[-1]
    tend = int(last[0]) * 3600 + int(last[1]) * 60 + int(last[2]) + int(last[3]) / 1000 + 1.0 - 0.2
    br = int(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=bit_rate", "-of", "csv=p=0", src], text=True))
    out = f"{F}/out2/epic_fury_ep01_shorts_{L}.mp4"; tmp = out[:-4] + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", f"{F}/sub_btn.png", "-filter_complex",
        f"[1:v]format=rgba,loop=-1:1:0,fps=30,fade=in:st={tend+0.4:.3f}:d=0.45:alpha=1[b];[0:v][b]overlay={X}:{Y}:shortest=1:format=auto,format=yuv420p[v]",
        "-map", "[v]", "-map", "0:a", "-c:a", "copy", "-c:v", "libx264", "-preset", "veryfast", "-b:v", str(br), "-maxrate", str(int(br * 1.5)), "-bufsize", str(br * 2),
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.2", "-g", "60", "-r", "30", "-movflags", "+faststart", tmp], check=True)
    os.rename(tmp, out); print(L, round(os.path.getsize(out) / 1e6, 1), "MB", flush=True)
