import json, sys, os, subprocess, time
W = "/home/claude/work"; FPS = 30
def is_img(m): return m.startswith("img:")
def src(m): return f"{W}/src/{m[4:]}.jpg" if is_img(m) else f"{W}/src/{m}.mp4"
def bg_chain(idx, m, dur, label, pan_dir=1):
    """scale-to-cover + slow pan + grade, exactly `dur` seconds"""
    if is_img(m):
        pre = f"[{idx}:v]loop=-1:1:0,fps={FPS},"
        sc = "scale=-2:4224"           # photos: oversize → pan across
    else:
        pre = f"[{idx}:v]setpts=1.25*PTS,fps={FPS},"
        sc = "scale=2376:4224:force_original_aspect_ratio=increase"
    x = f"(iw-2160)*({'t' if pan_dir>0 else f'({dur}-t)'}/{dur})"
    y = f"(ih-3840)*0.5"
    return (f"{pre}{sc},crop=2160:3840:x='{x}':y='{y}',trim=duration={dur},setpts=PTS-STARTPTS,"
            f"eq=contrast=1.07:saturation=0.9:brightness=-0.025,vignette=angle=PI/5,format=yuv420p[{label}]")
def render_seg(L, i, seg, rate):
    d = f"{W}/layers/{L}"; out = f"{W}/seg/{L}/s{i:02d}.mp4"
    if os.path.exists(out): return out
    os.makedirs(os.path.dirname(out), exist_ok=True)
    D = seg["dur"]; ins = []; fc = []
    media = seg["media"]
    for m in media:
        ins += (["-i", src(m)] if is_img(m) else ["-stream_loop", "-1", "-i", src(m)])
    if len(media) == 2:
        half = round(D / 2, 3); da, db = round(half + 0.45, 3), round(D - half + 0.45, 3)
        fc.append(bg_chain(0, media[0], da, "a", 1)); fc.append(bg_chain(1, media[1], db, "b", -1))
        fc.append(f"[a][b]xfade=transition=fade:duration=0.9:offset={round(half - 0.45, 3)},trim=duration={D}[bg]")
    else:
        fc.append(bg_chain(0, media[0], D, "bg", 1))
    k = len(media)
    ins += ["-i", f"{d}/s{i:02d}_base.png"]; base = k; k += 1
    fade_base = "" if seg["kind"] == "cover" else ",fade=in:st=0:d=0.5:alpha=1"
    fc.append(f"[{base}:v]format=rgba,loop=-1:1:0,fps={FPS},trim=duration={D}{fade_base}[ov0]")
    fc.append("[bg][ov0]overlay=format=auto[v0]"); last = "v0"
    for j, c in enumerate(seg.get("chunks", [])):
        ins += ["-i", f"{d}/s{i:02d}_c{j}.png"]
        t0 = max(0.0, c["t0"] - 0.15); t1 = D if j == len(seg["chunks"]) - 1 else c["t1"] + 0.35
        fc.append(f"[{k}:v]format=rgba,loop=-1:1:0,fps={FPS},trim=duration={round(t1 - t0, 3)},fade=in:st=0:d=0.3:alpha=1,setpts=PTS-STARTPTS+{t0}/TB[c{j}]")
        fc.append(f"[{last}][c{j}]overlay=eof_action=pass:format=auto[v{j+1}]"); last = f"v{j+1}"; k += 1
    tail = f",fade=out:st={round(D - 0.3, 3)}:d=0.3" if seg["kind"] != "end" else f",fade=out:st={round(D - 0.8, 3)}:d=0.8"
    if seg["kind"] not in ("cover",): tail = f",fade=in:st=0:d=0.25" + tail
    fc.append(f"[{last}]format=yuv420p{tail}[vout]")
    tmp = out[:-4] + ".tmp.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[vout]", "-t", str(D), "-r", str(FPS),
           "-c:v", "libx264", "-preset", "veryfast", "-b:v", rate, "-maxrate", rate.replace("k", "") and str(int(int(rate[:-1]) * 1.5)) + "k",
           "-bufsize", str(int(int(rate[:-1]) * 2)) + "k", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.2", "-g", "60",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-an", tmp]
    t = time.time(); subprocess.run(cmd, check=True); os.rename(tmp, out)
    print(L, i, seg["kind"], D, "s in", round(time.time() - t), "s", flush=True); return out
def audio(L, T):
    out = f"{W}/seg/{L}/narration.m4a"; parts = []; ins = []
    for i, s in enumerate(T):
        ins += ["-i", s["audio"]]
        ms = int(s["a_off"] * 1000)
        parts.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},apad,atrim=duration={s['dur']}[a{i}]")
    fc = ";".join(parts) + ";" + "".join(f"[a{i}]" for i in range(len(T))) + f"concat=n={len(T)}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=9[a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[a]", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", out], check=True)
    return out
def main(L, only=None):
    T = json.load(open(f"{W}/timeline_{L}.json")); total = sum(s["dur"] for s in T)
    rate = f"{int(86e6 * 8 / total / 1000) - 200}k"
    segs = [render_seg(L, i, s, rate) for i, s in enumerate(T) if only is None or i in only]
    if only is not None: return
    a = audio(L, T)
    lst = f"{W}/seg/{L}/list.txt"; open(lst, "w").write("".join(f"file '{p}'\n" for p in segs))
    final = f"{W}/out/epic_fury_ep01_shorts_{L}.mp4"; tmp = final[:-4] + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy",
                    "-movflags", "+faststart", "-shortest", tmp], check=True)
    os.rename(tmp, final); print("FINAL", final, round(os.path.getsize(final) / 1e6, 1), "MB", rate, flush=True)
if __name__ == "__main__":
    L = sys.argv[1]; only = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
    main(L, only)
