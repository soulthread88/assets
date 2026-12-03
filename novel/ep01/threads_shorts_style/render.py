import json, subprocess, sys, os, time
TH = "/home/claude/th"; W, H = 2160, 2700
SRC = {"img_b2_prep": f"{TH}/stills/img_b2_prep.jpg", "img_ford_deck": f"{TH}/stills/img_ford_deck.jpg", "vid_analyst": "vid_analyst.mp4"}
def run(L):
    T = json.load(open(f"tl_{L}.json")); sd = f"seg/{L}"; os.makedirs(sd, exist_ok=True); d = f"layers/{L}"
    tot = 1.0 + T["total"]; rate = min(6000, int(86e6 * 8 / tot / 1000) - 180)
    enc = ["-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-b:v", f"{rate}k", "-maxrate", f"{int(rate*1.5)}k", "-bufsize", f"{rate*2}k",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.2", "-g", "60", "-bf", "0", "-an"]
    def ff(ins, fc, out):
        if os.path.exists(out): return
        subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[o]", *enc, out + ".tmp.mp4"], check=True); os.rename(out + ".tmp.mp4", out)
    t = time.time(); o = f"{TH}/orig/{L}.mp4"
    ff(["-loop", "1", "-framerate", "30", "-t", "1.0", "-i", f"{TH}/orig/{L}_thumb.jpg"], [f"[0:v]scale={W}:{H}:flags=lanczos,setsar=1,fps=30,format=yuv420p[o]"], f"{sd}/00.mp4")
    ff(["-i", o], [f"[0:v]trim=duration={T['cover_end']},setpts=PTS-STARTPTS,format=yuv420p[o]"], f"{sd}/01.mp4")
    for s in T["pages"]:
        D = s["dur"]; m = s["media"]; src = SRC[m]; rev = s["alt"]
        if m.startswith("img"):
            ins = ["-loop", "1", "-framerate", "30", "-t", f"{D + .2:.3f}", "-i", src]
            x = f"(iw-{W})*({'(1-t/%.3f)' % D if rev else 't/%.3f' % D})*0.6+(iw-{W})*0.2"
            bg = f"[0:v]scale=-2:2900,crop={W}:{H}:x='{x}':y='(ih-{H})/2',trim=duration={D},setpts=PTS-STARTPTS"
        else:
            ins = ["-stream_loop", "-1", "-ss", "3" if rev else "0", "-i", src]
            bg = f"[0:v]setpts=1.25*PTS,fps=30,scale=-2:{H},crop={W}:{H}:x='(iw-{W})/2+(iw-{W})*0.15*({'-' if rev else ''}t/{D:.3f})':y=0,trim=duration={D},setpts=PTS-STARTPTS"
        fc = [bg + ",eq=contrast=1.05:saturation=0.93:brightness=-0.03,vignette=angle=PI/5,format=yuv420p[bg]"]
        ins += ["-i", f"{d}/p{s['n']}_base.png"]
        fc += [f"[1:v]format=rgba,loop=-1:1:0,fps=30,trim=duration={D},fade=in:st=0:d=0.3:alpha=1[ba]", "[bg][ba]overlay=format=auto[x0]"]; lab = "x0"
        for j, c in enumerate(s["chunks"]):
            ins += ["-i", f"{d}/p{s['n']}_c{j}.png"]; t0 = max(0.0, c["t0"] - 0.12); t1 = D if j == len(s["chunks"]) - 1 else c["t1"] + 0.3
            fc += [f"[{j+2}:v]format=rgba,loop=-1:1:0,fps=30,trim=duration={t1-t0:.3f},fade=in:st=0:d=0.25:alpha=1,setpts=PTS-STARTPTS+{t0:.3f}/TB[c{j}]",
                   f"[{lab}][c{j}]overlay=eof_action=pass:format=auto[x{j+1}]"]; lab = f"x{j+1}"
        fc.append(f"[{lab}]format=yuv420p,fade=in:st=0:d=0.2,fade=out:st={D-0.2:.3f}:d=0.2[o]")
        ff(ins, fc, f"{sd}/p{s['n']}.mp4"); print(L, "page", s["n"], round(time.time() - t), flush=True)
    ED = T["total"] - T["end_start"]
    ff(["-ss", f"{T['end_start']:.3f}", "-i", o, "-i", "/home/claude/fix/sub_btn.png"],
       [f"[0:v]trim=duration={ED:.3f},setpts=PTS-STARTPTS[bg]", f"[1:v]format=rgba,loop=-1:1:0,fps=30,trim=duration={ED:.3f},fade=in:st=0.5:d=0.45:alpha=1[sb]",
        "[bg][sb]overlay=68:430:format=auto,format=yuv420p[o]"], f"{sd}/99.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", o, "-filter_complex", "anullsrc=r=48000:cl=stereo,atrim=duration=1.0[s];[0:a]aresample=48000,aformat=channel_layouts=stereo[a];[s][a]concat=n=2:v=0:a=1[o]",
                    "-map", "[o]", "-c:a", "aac", "-b:a", "160k", f"{sd}/audio.m4a"], check=True)
    segs = [f"{sd}/00.mp4", f"{sd}/01.mp4"] + [f"{sd}/p{s['n']}.mp4" for s in T["pages"]] + [f"{sd}/99.mp4"]
    open(f"{sd}/list.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in segs))
    out = f"out/epic_fury_ep01_threads_{L}.mp4"; os.makedirs("out", exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{sd}/list.txt", "-i", f"{sd}/audio.m4a", "-map", "0:v", "-map", "1:a",
                    "-c", "copy", "-movflags", "+faststart", "-shortest", out + ".tmp.mp4"], check=True); os.rename(out + ".tmp.mp4", out)
    print("FINAL", L, round(os.path.getsize(out) / 1e6, 1), "MB", round(time.time() - t), "s", flush=True)
for L in sys.argv[1:]: run(L)
