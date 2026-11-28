"""Generate narration per sentence. KO: Typecast 'Inhwa'. EN/JP: ElevenLabs.
Writes out/audio/<id>/NNN.mp3 and timing.json [{ch, i, text, file, dur}]."""
import json, os, re, sys, subprocess, time, urllib.request, hashlib

K = {l.split('=', 1)[0]: l.split('=', 1)[1].strip() for l in open('/home/claude/.secrets/keys.env') if '=' in l}
INHWA = 'tc_6296a815b958a8ed9610b189'
ELEVEN = {'en': 'nPczCjzI2devNBz1zQrb', 'jp': 'Bj4Malc5SZLoXfPtxRxH'}  # Brian, HIRO

def sentences(text):
    s = re.split(r'(?<=[.?!。！？])\s+', text.strip())
    return [x.strip() for x in s if x.strip()]

def dur(path):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]).decode())

def typecast(text, out):
    body = json.dumps({"voice_id": INHWA, "text": text, "model": "ssfm-v21", "language": "kor",
                       "prompt": {"emotion_preset": "normal", "emotion_intensity": 1.0},
                       "output": {"audio_format": "mp3", "audio_tempo": 1.0, "volume": 100}}).encode()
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
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}).encode()
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{ELEVEN[lang]}', data=body,
                                 headers={'xi-api-key': K['ELEVEN_KEY'], 'Content-Type': 'application/json'})
    open(out, 'wb').write(urllib.request.urlopen(req, timeout=120).read())

def run(script_path, lang='ko'):
    sc = json.load(open(script_path))
    od = f"out/audio/{sc['id']}"; os.makedirs(od, exist_ok=True)
    timing = []; n = 0
    for ci, ch in enumerate(sc['chapters']):
        for s in sentences(ch['text']):
            f = f'{od}/' + hashlib.md5(s.encode()).hexdigest()[:12] + '.mp3'
            if not (os.path.exists(f) and os.path.getsize(f) > 1000):
                (typecast if lang == 'ko' else lambda t, o: eleven(t, o, lang))(s, f)
            timing.append(dict(ch=ci, i=n, text=s, file=f, dur=dur(f))); n += 1
            print(n, round(timing[-1]['dur'], 2), s[:30], flush=True)
    json.dump(timing, open(f'{od}/timing.json', 'w'), ensure_ascii=False, indent=1)
    print('total', round(sum(t['dur'] for t in timing) / 60, 2), 'min')

if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'ko')
