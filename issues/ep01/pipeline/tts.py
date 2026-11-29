"""Generate narration per sentence. KO: Typecast 'Inhwa'. EN/JP/DE: Microsoft Edge free neural voices (Ava/Nanami/Seraphina).
Writes out/audio/<id>/NNN.mp3 and timing.json [{ch, i, text, file, dur}]."""
import json, os, re, sys, subprocess, time, urllib.request, hashlib

K = {l.split('=', 1)[0]: l.split('=', 1)[1].strip() for l in open('/home/claude/.secrets/keys.env') if '=' in l}
INHWA = 'tc_6296a815b958a8ed9610b189'
LC = {'en': 'en', 'jp': 'ja'}
TEMPO = float(os.environ.get('TEMPO', '1.0'))
ELEVEN = {'en': 'nPczCjzI2devNBz1zQrb', 'jp': 'Bj4Malc5SZLoXfPtxRxH'}  # Brian, HIRO

def sentences(text):
    s = re.split(r'(?<=[.?!])\s+|(?<=[。！？])', text.strip())
    return [x.strip() for x in s if x.strip()]

def dur(path):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]).decode())

TCV = {'ko': (INHWA, 'ssfm-v21', 'kor'), 'jp': ('tc_63622a97ee3708cc70012f94', 'ssfm-v30', 'jpn'),  # Daichi Inoue
       'en': ('tc_6777666645604e14c7ff8ee5', 'ssfm-v30', 'eng'), 'de': ('tc_6777666645604e14c7ff8ee5', 'ssfm-v30', 'deu'),
       'xen': (INHWA, 'ssfm-v30', 'eng'), 'xjp': (INHWA, 'ssfm-v30', 'jpn'), 'xde': (INHWA, 'ssfm-v30', 'deu')}  # 인화 cross-lingual  # Carl (fallback when ElevenLabs quota is used up)

def typecast(text, out, lang='ko'):
    vid, model, lc = TCV[lang]
    body = json.dumps({"voice_id": vid, "text": text, "model": model, "language": lc,
                       "prompt": ({"emotion_preset": "normal", "emotion_intensity": 1.0} if model == 'ssfm-v21' else {"emotion_type": "preset", "emotion_preset": "normal"}),
                       "output": {"audio_format": "mp3", "audio_tempo": TEMPO, "volume": 100}}).encode()
    req = urllib.request.Request('https://api.typecast.ai/v1/text-to-speech', data=body,
                                 headers={'X-API-KEY': K['TYPECAST_KEY'], 'Content-Type': 'application/json'})
    for a in range(4):
        try:
            b = urllib.request.urlopen(req, timeout=120).read()
            if b[:1] == b'{':
                raise RuntimeError(b[:200])
            open(out, 'wb').write(b); return
        except urllib.error.HTTPError as e:
            msg = e.read()[:200]
            if e.code in (429, 500, 502, 503): time.sleep(3 + a * 3); continue
            raise RuntimeError(f'{e.code} {msg}')
    raise RuntimeError('typecast retries exhausted')

def eleven(text, out, lang):
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2",
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "speed": float(os.environ.get("ESPEED", "0.95"))}}).encode()
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{ELEVEN[lang]}', data=body,
                                 headers={'xi-api-key': K['ELEVEN_KEY'], 'Content-Type': 'application/json'})
    open(out, 'wb').write(urllib.request.urlopen(req, timeout=180).read())

EDGE = {'en': 'en-US-AvaMultilingualNeural', 'jp': 'ja-JP-NanamiNeural', 'de': 'de-DE-SeraphinaMultilingualNeural'}
EDGE_RATE = os.environ.get('EDGE_RATE', '-5%')

def edge(text, out, lang):
    env = dict(os.environ, SSL_CERT_FILE=os.path.expanduser('~/.ccr/ca-bundle.crt'))
    cmd = ['edge-tts', '--voice', EDGE[lang], f'--rate={EDGE_RATE}', '--text', text, '--write-media', out]
    if os.environ.get('HTTPS_PROXY'): cmd += ['--proxy', os.environ['HTTPS_PROXY']]
    subprocess.run(cmd, check=True, env=env, capture_output=True, timeout=120)
    if os.path.getsize(out) < 1000: raise RuntimeError('edge empty')

def run(script_path, lang='ko'):
    sc = json.load(open(script_path))
    od = f"out/audio/{sc['id']}"; os.makedirs(od, exist_ok=True)
    items = []
    for ci, ch in enumerate(sc['chapters']):
        for s in sentences(ch['text']):
            if lang != 'ko' and os.environ.get('INHWA_ALL'):
                items.append((ci, s, f'{od}/' + hashlib.md5((s + '|inhwa30').encode()).hexdigest()[:12] + '.mp3')); continue
            if lang != 'ko':
                items.append((ci, s, f'{od}/' + hashlib.md5((s + '|edge' + EDGE_RATE).encode()).hexdigest()[:12] + '.mp3')); continue
            tag = s + (f'|t{TEMPO}' if lang != 'en' and TEMPO != 1.0 else '') + ('|tc' if lang == 'en' and os.environ.get('EN_TC') else '')
            items.append((ci, s, f'{od}/' + hashlib.md5(tag.encode()).hexdigest()[:12] + '.mp3'))
    def work(it):
        ci, s, f = it
        if not (os.path.exists(f) and os.path.getsize(f) > 1000):
            for a in range(3):
                try:
                    if lang != 'ko' and os.environ.get('INHWA_ALL'): typecast(s, f, 'x' + lang)
                    elif lang != 'ko': edge(s, f, lang)
                    else: typecast(s, f, lang)
                    break
                except Exception as e:
                    print('retry', a, e, flush=True); time.sleep(5 + a * 5)
                    if a == 2: raise
        return f
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(int(os.environ.get('WORKERS', '4'))) as ex:
        for k, _ in enumerate(ex.map(work, items)):
            if k % 25 == 0: print(k, '/', len(items), flush=True)
    timing = [dict(ch=ci, i=n, text=s, file=f, dur=dur(f)) for n, (ci, s, f) in enumerate(items)]
    json.dump(timing, open(f'{od}/timing.json', 'w'), ensure_ascii=False, indent=1)
    print('total', round(sum(t['dur'] for t in timing) / 60, 2), 'min')

if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'ko')
