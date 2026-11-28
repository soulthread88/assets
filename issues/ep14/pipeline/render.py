"""4K renderer: thumbnail intro + chapters (Ken Burns stills / 4K clips) + card, subtitles, brand.
usage: python3 render.py <script.json> <timing.json> <long|short|feed> <thumb.jpg> <out.mp4>"""
import json, os, re, subprocess, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import gfx
from PIL import Image

FMT = {'long': (3840, 2160), 'short': (2160, 3840), 'feed': (2160, 2700)}
FPS = 30; GAP = 0.35; CH_GAP = 0.9; INTRO = 3.0
POOL = {  # secondary visuals that rotate inside a chapter (bright, on-theme)
 'gavel': ['v_scale_gavel', 'lady_justice2'], 'law_book': ['law_book2', 'v_pen', 'documents'],
 'seoul_river': ['v_seoul', 'seoul_bridge', 'seoul_skyline'], 'v_scale': ['lady_justice2', 'v_scale_gavel', 'gavel'],
 'lady_justice': ['v_scale', 'justice_statue_sky', 'law_book2'], 'courthouse': ['courthouse2', 'v_sign', 'archive'],
 'paper_stack': ['documents', 'v_paperwork', 'papers'], 'v_paperwork': ['archive', 'v_sign', 'meeting_room'],
 'bverfg': ['justice_statue_sky', 'law_book', 'v_pen'], 'justice_statue_sky': ['v_scale', 'bright_office', 'korean_flag'],
 'hourglass': ['hourglass2', 'v_seoul', 'v_scale_gavel'],
}
M = {m['key']: m for m in json.load(open('assets/manifest.json'))}

def chunks(text, maxc):
    if len(text) <= maxc: return [text]
    parts = re.split(r'(?<=[,，、])\s+', text)
    out, cur = [], ''
    for p in parts:
        if cur and len(cur) + len(p) + 1 > maxc: out.append(cur); cur = p
        else: cur = (cur + ' ' + p).strip()
    if cur: out.append(cur)
    res = []
    for o in out:  # hard split very long pieces at spaces
        while len(o) > maxc * 1.25:
            cut = o.rfind(' ', 0, maxc); cut = cut if cut > 0 else maxc
            res.append(o[:cut]); o = o[cut:].strip()
        res.append(o)
    return res

def crop_png(full, path):
    im = Image.open(full); bb = im.getbbox(); im.crop(bb).save(path); return bb[0], bb[1]

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(' '.join(cmd)[:600]); print(r.stderr[-2500:]); raise SystemExit(1)

VSUB = {'law_book': 'law_book2', 'justice_statue_sky': 'lady_justice2', 'bright_office': 'documents'}

def shot_input(key, d, W, H):
    if H > W: key = VSUB.get(key, key)
    m = M[key]
    if m['kind'] == 'video':
        return ['-stream_loop', '-1', '-t', f'{d:.3f}', '-i', m['file']], \
            f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,format=yuv420p"
    zoom = 1.12
    cache = f"out/cache/{key}_{W}x{H}.png"
    if not os.path.exists(cache):
        os.makedirs('out/cache', exist_ok=True)
        gfx.cover(Image.open(m['file']), int(W * zoom), int(H * zoom)).save(cache)
    return ['-loop', '1', '-framerate', str(FPS), '-t', f'{d:.3f}', '-i', cache], \
        (f"scale={int(W*zoom)}:{int(H*zoom)}:force_original_aspect_ratio=increase,"
         f"crop={W}:{H}:x='(iw-{W})*t/{d:.3f}':y='(ih-{H})/2',setsar=1,format=yuv420p")

def main(script, timing, fmt, thumb, out):
    W, H = FMT[fmt]; vertical = H > W
    # platform safe zones (mobile UI never covers text): sub size, bottom, max width, center x; card top/left/maxw/scale
    SZ = {'long': dict(sub=int(H * 0.072), bottom=0.12, mw=0.84, cx=0.5, top=0.07, left=0.05, cmw=0.62, scale=0.068, maxc=34),
          'short': dict(sub=int(W * 0.074), bottom=0.30, mw=0.72, cx=0.42, top=0.15, left=0.06, cmw=0.72, scale=0.072, maxc=18),
          'feed': dict(sub=int(W * 0.07), bottom=0.13, mw=0.84, cx=0.5, top=0.07, left=0.06, cmw=0.84, scale=0.07, maxc=22)}[fmt]
    sc = json.load(open(script)); tm = json.load(open(timing))
    wd = f"out/build/{sc['id']}_{fmt}"; os.makedirs(wd, exist_ok=True)
    gfx.brand_png(W, H, f'{wd}/brand_full.png'); bx, by = crop_png(f'{wd}/brand_full.png', f'{wd}/brand.png')
    maxc = SZ['maxc']
    segs = []
    # intro: thumbnail still
    intro = f'{wd}/00_intro.mp4'
    if not os.path.exists(intro):
        run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', str(FPS), '-t', str(INTRO), '-i', thumb,
             '-vf', f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,format=yuv420p,fade=t=out:st={INTRO-0.4}:d=0.4",
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-r', str(FPS), intro])
    segs.append(intro)
    audio_list = [('silence', INTRO)]
    for ci, ch in enumerate(sc['chapters']):
        sents = [t for t in tm if t['ch'] == ci]
        events = []; t0 = 0.4
        audio_list.append(('silence', 0.4))
        for s in sents:
            parts = chunks(s['text'], maxc); tot = sum(len(p) for p in parts); tt = t0
            for p in parts:
                dd = s['dur'] * len(p) / tot; events.append((tt, tt + dd, p)); tt += dd
            audio_list.append((s['file'], s['dur'])); audio_list.append(('silence', GAP))
            t0 += s['dur'] + GAP
        D = t0 + CH_GAP - GAP; audio_list[-1] = ('silence', CH_GAP)
        seg = f'{wd}/{ci+1:02d}.mp4'
        if os.path.exists(seg): segs.append(seg); continue
        pool = [ch['visual']] + POOL.get(ch['visual'], [])
        n = max(1, min(len(pool), math.ceil(D / 16)))
        sd = D / n
        args = ['ffmpeg', '-y', '-loglevel', 'error']; fl = []
        for k in range(n):
            a, f = shot_input(pool[k], sd + 0.05, W, H); args += a; fl.append(f'[{k}:v]{f},trim=duration={sd:.3f},setpts=PTS-STARTPTS[s{k}]')
        idx = n
        fl.append(''.join(f'[s{k}]' for k in range(n)) + f'concat=n={n}:v=1:a=0[bg]')
        # overlays
        ov = []
        kick = 'ISSUE LENS EP14' + ('' if ch['title'] == 'ISSUE LENS EP14' else ' · ' + ch['title'])
        gfx.card_png(ch['card'], W, H, f'{wd}/c{ci}_full.png', kicker=kick, vertical=vertical, top=SZ['top'], left=SZ['left'], maxw=SZ['cmw'], scale=SZ['scale'])
        cx, cy = crop_png(f'{wd}/c{ci}_full.png', f'{wd}/c{ci}.png'); ov.append(('card', f'{wd}/c{ci}.png', cx, cy, 0.2, min(7.5, D)))
        for j, (a, b, txt) in enumerate(events):
            gfx.subtitle_png(txt, W, H, f'{wd}/s{ci}_{j}_full.png', size=SZ['sub'], bottom_ratio=SZ['bottom'], maxw_ratio=SZ['mw'], cx_ratio=SZ['cx'])
            sx, sy = crop_png(f'{wd}/s{ci}_{j}_full.png', f'{wd}/s{ci}_{j}.png'); ov.append(('sub', f'{wd}/s{ci}_{j}.png', sx, sy, a, b))
        last = 'bg'
        for k, (_, p, x, y, a, b) in enumerate(ov):
            args += ['-loop', '1', '-framerate', str(FPS), '-t', f'{D:.3f}', '-i', p]
            nxt = f'o{k}'
            fl.append(f"[{last}][{idx}:v]overlay={x}:{y}:enable='between(t,{a:.3f},{b:.3f})'[{nxt}]"); last = nxt; idx += 1
        fl.append(f'[{last}]fade=t=in:st=0:d=0.3,format=yuv420p[v]')
        args += ['-filter_complex', ';'.join(fl), '-map', '[v]', '-t', f'{D:.3f}', '-r', str(FPS),
                 '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', seg]
        print('render', seg, round(D, 1), 's', n, 'shots', len(events), 'subs', flush=True)
        run(args); segs.append(seg)
    # audio track
    sil = f'{wd}/sil.wav'
    lst = f'{wd}/audio.txt'
    with open(lst, 'w') as fh:
        for i, (f, d) in enumerate(audio_list):
            if f == 'silence':
                p = f'{wd}/sil_{int(d*1000)}.wav'
                if not os.path.exists(p):
                    run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', f'{d:.3f}', '-c:a', 'pcm_s16le', p])
            else:
                p = f'{wd}/a_{os.path.basename(f)}.wav'
                if not os.path.exists(p):
                    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f, '-ar', '48000', '-ac', '1', '-c:a', 'pcm_s16le', p])
            fh.write(f"file '{os.path.abspath(p)}'\n")
    run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c:a', 'pcm_s16le', f'{wd}/narr.wav'])
    vl = f'{wd}/video.txt'
    open(vl, 'w').write(''.join(f"file '{os.path.abspath(s)}'\n" for s in segs))
    run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', vl, '-i', f'{wd}/narr.wav',
         '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-af', 'loudnorm=I=-16:TP=-1.5',
         '-shortest', '-movflags', '+faststart', out])
    # SRT
    srt = out.rsplit('.', 1)[0] + '.srt'; t = INTRO; k = 1; lines = []
    def ts(x): return f'{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{int(round((x%1)*1000)):03d}'.replace(',1000', ',999')
    for ci, ch in enumerate(sc['chapters']):
        t += 0.4
        for s in [x for x in tm if x['ch'] == ci]:
            parts = chunks(s['text'], maxc); tot = sum(len(p) for p in parts); tt = t
            for p in parts:
                dd = s['dur'] * len(p) / tot; lines.append(f'{k}\n{ts(tt)} --> {ts(tt+dd)}\n{p}\n'); k += 1; tt += dd
            t += s['dur'] + GAP
        t += CH_GAP - GAP
    open(srt, 'w').write('\n'.join(lines))
    print('done', out)

if __name__ == '__main__':
    main(*sys.argv[1:6])
