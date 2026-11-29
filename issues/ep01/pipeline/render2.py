"""4K renderer v2 (KO/EN/JP): thumbnail intro + chapters (slow Ken Burns stills / 4K clips), chapter card,
senior-size subtitles inside mobile safe zones. Bitrate-capped so the 50+ min longform stays < 400 MB.
usage: python3 render2.py <script.json> <timing.json> <long|short|feed> <thumb.jpg> <out.mp4>"""
import json, os, re, subprocess, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import gfx
from PIL import Image

FMT = {'long': (3840, 2160), 'short': (2160, 3840), 'feed': (2160, 2700)}
FPSMAP = {'long': 24, 'short': 30, 'feed': 30}
ENC = {'long': ['-b:v', os.environ.get('LONG_BV', '600k'), '-maxrate', '2000k', '-bufsize', '4000k'],
       'short': ['-b:v', '3500k', '-maxrate', '6000k', '-bufsize', '12000k'],
       'feed': ['-b:v', '2300k', '-maxrate', '4500k', '-bufsize', '9000k']}
INTRO = 3.0
LEAD = 0.5  # on-screen text appears ~0.5 s before its audio
M = {m['key']: m for m in json.load(open('assets/manifest.json'))}
BADV = {'law_book': 'law_book2', 'justice_statue_sky': 'lady_justice2', 'bright_office': 'documents'}

def resolve(prefixes, vertical):
    out = []
    for p in prefixes:
        ks = [k for k in M if k == p or re.fullmatch(re.escape(p) + r'(_\d+|2)?', k)]
        if vertical: ks = [BADV.get(k, k) for k in ks]
        out.append([k for k in ks if k in M] or ['gavel'])
    flat = []
    for i in range(max(len(x) for x in out)):
        for x in out:
            if i < len(x) and x[i] not in flat: flat.append(x[i])
    return flat

def chunks(text, maxc, lang):
    if len(text) <= maxc: return [text]
    if lang == 'jp':
        parts = [p for p in re.split(r'(?<=[、,])', text) if p]; join = ''
    else:
        parts = re.split(r'(?<=[,，;])\s+', text); join = ' '
    out, cur = [], ''
    for p in parts:
        if cur and len(cur) + len(p) + len(join) > maxc: out.append(cur); cur = p
        else: cur = (cur + join + p) if cur else p
    if cur: out.append(cur)
    res = []
    for o in out:
        while len(o) > maxc * 1.25:
            cut = o.rfind(' ', 0, maxc) if lang != 'jp' else -1
            cut = cut if cut > maxc * 0.4 else maxc
            res.append(o[:cut].strip()); o = o[cut:].strip()
        res.append(o)
    return [r for r in res if r]

def pieces(text, size, maxw, lang):
    """Prefer the whole sentence on one screen (max 2 balanced lines); otherwise split into the fewest even parts."""
    f = gfx.font(size)
    if gfx.balanced_lines(text, f, maxw): return [text]
    if lang == 'jp':
        pts = [i for i in range(1, len(text)) if text[i] not in gfx.NOBREAK_BEFORE]; pref = [i for i in pts if text[i-1] in '、,']
    else:
        pts = [i for i, c in enumerate(text) if c == ' ']; pref = [i for i in pts if i > 0 and text[i-1] in ',;:']
    for n in range(2, 8):
        cuts = []; ok = True; prev = 0
        for k in range(1, n):
            target = len(text) * k / n
            cand = [i for i in pref if i > prev + 2] or []
            near = min(cand, key=lambda i: abs(i - target)) if cand else None
            if near is None or abs(near - target) > len(text) / n * 0.35:
                near = min([i for i in pts if i > prev + 2] or [None], key=lambda i: (abs(i - target) + (gfx._jp_cost(text, i) * 30 if lang == 'jp' else 0)) if i else 1e9)
            if near is None: ok = False; break
            cuts.append(near); prev = near
        if not ok: continue
        parts = [text[a:b].strip() for a, b in zip([0] + cuts, cuts + [len(text)])]
        if all(p and gfx.balanced_lines(p, f, maxw) for p in parts): return parts
    return chunks(text, 30, lang)

def crop_png(full, path):
    im = Image.open(full); bb = im.getbbox(); im.crop(bb).save(path); return bb[0], bb[1]

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(' '.join(cmd)[:800]); print(r.stderr[-3000:]); raise SystemExit(1)

def shot_input(key, d, W, H, fps, k):
    m = M[key]
    if m['kind'] == 'video':
        return ['-stream_loop', '-1', '-t', f'{d:.3f}', '-i', m['file']], \
            f"fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,format=yuv420p"
    zoom = 1.08
    zw, zh = int(W * zoom) // 2 * 2, int(H * zoom) // 2 * 2
    cache = f"out/cache/{key}_{W}x{H}_z.png"
    if not os.path.exists(cache):
        os.makedirs('out/cache', exist_ok=True)
        gfx.cover(Image.open(m['file']), zw, zh).save(cache)
    dx = zw - W; dy = zh - H
    xs = f"2*trunc({dx}*t/{d:.3f}/2)" if k % 2 == 0 else f"2*trunc({dx}*(1-t/{d:.3f})/2)"
    ys = f"{dy // 4 * 2}"
    return ['-i', cache], (f"format=yuv420p,loop=loop=-1:size=1:start=0,setpts=N/{fps}/TB,"
                           f"crop={W}:{H}:x='{xs}':y={ys},setsar=1")

def main(script, timing, fmt, thumb, out):
    W, H = FMT[fmt]; vertical = H > W; fps = FPSMAP[fmt]
    sc = json.load(open(script)); tm = json.load(open(timing)); lang = sc.get('lang', 'ko'); gfx.LANG = lang
    GAP = float(os.environ.get('GAP', '0.6')); CH_GAP = float(os.environ.get('CH_GAP', '1.6'))
    SZ = {'long': dict(sub=int(H * 0.072), bottom=0.12, mw=0.84, cx=0.5, top=0.07, left=0.05, cmw=0.62, scale=0.068, maxc=34),
          'short': dict(sub=int(W * 0.074), bottom=0.30, mw=0.72, cx=0.42, top=0.15, left=0.06, cmw=0.72, scale=0.072, maxc=18),
          'feed': dict(sub=int(W * 0.07), bottom=0.13, mw=0.84, cx=0.5, top=0.07, left=0.06, cmw=0.84, scale=0.07, maxc=22)}[fmt]
    maxc = int(SZ['maxc'] * (1.9 if lang == 'en' else 1.0))
    wd = f"out/build/{sc['id']}_{fmt}"; os.makedirs(wd, exist_ok=True)
    enc = ['-c:v', 'libx264', '-preset', 'veryfast'] + ENC[fmt] + ['-pix_fmt', 'yuv420p', '-g', str(fps * 10), '-r', str(fps)]
    segs = []
    intro = f'{wd}/00_intro.mp4'
    if not os.path.exists(intro):
        run(['ffmpeg', '-y', '-loglevel', 'error', '-i', thumb,
             '-vf', f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,format=yuv420p,loop=loop=-1:size=1:start=0,setpts=N/{fps}/TB,trim=duration={INTRO},fade=t=out:st={INTRO-0.4}:d=0.4",
             '-t', str(INTRO)] + enc + [intro])
    segs.append(intro)
    audio_list = [('silence', INTRO)]
    shot_no = 0
    for ci, ch in enumerate(sc['chapters']):
        sents = [t for t in tm if t['ch'] == ci]
        events = []; t0 = 0.4
        audio_list.append(('silence', 0.4))
        for s in sents:
            parts = pieces(s['text'], SZ['sub'], int(W * SZ['mw']), lang); tot = sum(len(p) for p in parts); tt = t0
            for p in parts:
                dd = s['dur'] * len(p) / tot; events.append([max(0.0, tt - LEAD), tt + dd, p]); tt += dd
            audio_list.append((s['file'], s['dur'])); audio_list.append(('silence', GAP))
            t0 += s['dur'] + GAP
        D = t0 + CH_GAP - GAP; audio_list[-1] = ('silence', CH_GAP)
        for k in range(len(events)):  # keep each line until the next appears (no blank flicker)
            if k + 1 < len(events): events[k][1] = max(events[k][0] + 0.3, events[k + 1][0])
            else: events[k][1] = min(D, events[k][1] + GAP)
            if k: events[k][0] = max(events[k][0], events[k - 1][1])
        seg = f'{wd}/{ci+1:02d}.mp4'
        pool = resolve(ch.get('visuals') or [ch.get('visual', 'gavel')], vertical)
        n = max(1, math.ceil(D / (18 if fmt == 'long' else 9)))
        if os.path.exists(seg): segs.append(seg); shot_no += n; continue
        sd = D / n
        args = ['ffmpeg', '-y', '-loglevel', 'error']; fl = []
        for k in range(n):
            key = pool[(k + ci) % len(pool)]
            a, f = shot_input(key, sd + 0.05, W, H, fps, shot_no + k); args += a
            fl.append(f'[{k}:v]{f},trim=duration={sd:.3f},setpts=PTS-STARTPTS[s{k}]')
        shot_no += n
        idx = n
        fl.append(''.join(f'[s{k}]' for k in range(n)) + f'concat=n={n}:v=1:a=0[bg]')
        ov = []
        kick = 'ISSUES EP01' + ('' if ch['title'] in ('ISSUE LENS EP14', 'ISSUES EP01') else ' · ' + ch['title'])
        gfx.card_png(ch['card'], W, H, f'{wd}/c{ci}_full.png', kicker=kick, vertical=vertical, top=SZ['top'], left=SZ['left'], maxw=SZ['cmw'], scale=SZ['scale'])
        cx, cy = crop_png(f'{wd}/c{ci}_full.png', f'{wd}/c{ci}.png'); ov.append((f'{wd}/c{ci}.png', cx, cy, 0.2, min(8.0, D)))
        # subtitles: one RGBA band stream (concat of PNGs with durations) instead of one overlay per line
        bandH = int(SZ['sub'] * 1.32 * 3 + SZ['sub'] * 1.0); ybot = int(H - H * SZ['bottom']) + 4; ytop = max(0, ybot - bandH)
        blank = f'{wd}/blank_band.png'
        if not os.path.exists(blank): Image.new('RGBA', (W, ybot - ytop), (0, 0, 0, 0)).save(blank)
        lines = ['ffconcat version 1.0']; tcur = 0.0
        for j, (a, b, txt) in enumerate(events):
            gfx.subtitle_png(txt, W, H, f'{wd}/s{ci}_{j}_full.png', size=SZ['sub'], bottom_ratio=SZ['bottom'], maxw_ratio=SZ['mw'], cx_ratio=SZ['cx'])
            Image.open(f'{wd}/s{ci}_{j}_full.png').crop((0, ytop, W, ybot)).save(f'{wd}/s{ci}_{j}.png'); os.remove(f'{wd}/s{ci}_{j}_full.png')
            if a > tcur + 0.001: lines += [f"file '{os.path.abspath(blank)}'", f'duration {a - tcur:.3f}']
            lines += [f"file '{os.path.abspath(wd)}/s{ci}_{j}.png'", f'duration {b - a:.3f}']; tcur = b
        lines += [f"file '{os.path.abspath(blank)}'", f'duration {max(0.1, D - tcur + 1):.3f}', f"file '{os.path.abspath(blank)}'"]
        open(f'{wd}/subs{ci}.txt', 'w').write('\n'.join(lines) + '\n')
        p, x, y, a, b = ov[0]
        args += ['-loop', '1', '-framerate', '1', '-t', f'{D+1:.3f}', '-i', p, '-f', 'concat', '-safe', '0', '-i', f'{wd}/subs{ci}.txt']
        fl.append(f"[bg][{idx}:v]overlay={x}:{y}:enable='between(t,{a:.3f},{b:.3f})'[o0]")
        fl.append(f"[{idx+1}:v]format=rgba,setpts=PTS-STARTPTS[sb];[o0][sb]overlay=0:{ytop}:eof_action=repeat[o1]")
        last = 'o1'
        fl.append(f'[{last}]fade=t=in:st=0:d=0.3,format=yuv420p[v]')
        args += ['-filter_complex', ';'.join(fl), '-map', '[v]', '-t', f'{D:.3f}'] + enc + [seg + '.tmp.mp4']
        print('render', seg, round(D, 1), 's', n, 'shots', len(events), 'subs', flush=True)
        run(args); os.rename(seg + '.tmp.mp4', seg); segs.append(seg)
    lst = f'{wd}/audio.txt'
    with open(lst, 'w') as fh:
        for f, d in audio_list:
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
         '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-af', 'loudnorm=I=-16:TP=-1.5',
         '-shortest', '-movflags', '+faststart', out])
    srt = out.rsplit('.', 1)[0] + '.srt'; t = INTRO; k = 1; lines = []
    def ts(x): return f'{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{min(999, int(round((x%1)*1000))):03d}'
    for ci, ch in enumerate(sc['chapters']):
        t += 0.4
        for s_ in [x for x in tm if x['ch'] == ci]:
            parts = pieces(s_['text'], SZ['sub'], int(W * SZ['mw']), lang); tot = sum(len(p) for p in parts); tt = t
            for p in parts:
                dd = s_['dur'] * len(p) / tot; lines.append(f'{k}\n{ts(max(0, tt - LEAD))} --> {ts(tt + dd)}\n{p}\n'); k += 1; tt += dd
            t += s_['dur'] + GAP
        t += CH_GAP - GAP
    open(srt, 'w').write('\n'.join(lines))
    # chapter list (for YouTube description)
    t = INTRO; chap = []
    for ci, ch in enumerate(sc['chapters']):
        chap.append((t, ch['title']))
        t += 0.4 + sum(x['dur'] + GAP for x in tm if x['ch'] == ci) + CH_GAP - GAP
    json.dump([[round(a, 1), b] for a, b in chap], open(out.rsplit('.', 1)[0] + '.chapters.json', 'w'), ensure_ascii=False)
    print('done', out)

if __name__ == '__main__':
    main(*sys.argv[1:6])
