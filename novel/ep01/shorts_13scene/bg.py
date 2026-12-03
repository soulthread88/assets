import json, subprocess, os
T = {L: json.load(open(f"tl_{L}.json")) for L in ["ko", "en", "jp"]}
os.makedirs("bg", exist_ok=True)
for n in range(1, 14):
    D = max(T[L][n - 1]["dur"] for L in T) + 0.3 + (3.2 if n == 13 else 0)
    out = f"bg/b{n:02d}.mp4"
    if os.path.exists(out): continue
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", f"media/s{n:02d}.mp4", "-filter_complex",
        f"[0:v]setpts=1.5*PTS,fps=30,scale=2160:3840:flags=lanczos,setsar=1,trim=duration={D:.3f},setpts=PTS-STARTPTS,"
        "eq=contrast=1.05:saturation=0.93:brightness=-0.02,vignette=angle=PI/5,format=yuv420p[v]", "-map", "[v]", "-an",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-g", "30", out + ".tmp.mp4"], check=True)
    os.rename(out + ".tmp.mp4", out); print(n, round(D, 1), flush=True)
