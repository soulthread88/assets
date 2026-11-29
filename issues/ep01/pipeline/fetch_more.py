"""Fetch extra bright 4K Pexels photos (+ a few 4K clips) for the 50+ min longform; append to manifest."""
import os, json, urllib.request, urllib.parse, time, re
from PIL import Image
K = {l.split('=', 1)[0]: l.split('=', 1)[1].strip() for l in open('/home/claude/.secrets/keys.env') if '=' in l}
UA = {'User-Agent': 'IssueLens/1.0'}
Q = {  # key prefix: query
 'courtroom': 'courtroom interior', 'court_bldg': 'supreme court building', 'library': 'law library books',
 'gavel_b': 'judge gavel wooden', 'scales': 'scales of justice', 'contract': 'legal documents signing',
 'police': 'police car city', 'parliament': 'parliament building', 'vote': 'voting ballot',
 'seoul_day': 'seoul city daytime', 'palace': 'gyeongbokgung palace', 'germany': 'karlsruhe germany',
 'berlin': 'berlin reichstag', 'taipei': 'taipei city', 'dc': 'washington dc capitol', 'london': 'london westminster',
 'tokyo': 'tokyo city day', 'news': 'newspaper reading', 'noodle': 'instant noodles', 'factory': 'food factory',
 'meeting': 'business meeting bright', 'lawyer': 'lawyer office', 'books': 'stack of books',
 'calendar': 'calendar planning', 'chart': 'statistics chart', 'magnifier': 'magnifying glass documents',
 'handshake': 'handshake', 'question': 'question mark', 'pen_sign': 'signing document pen', 'sky': 'blue sky clouds',
 'column': 'classical columns building', 'stairs': 'marble stairs building', 'keyboard': 'laptop typing bright',
 'mailbox': 'letters envelopes', 'clock': 'wall clock', 'crowd': 'city crosswalk people',
}
VQ = {'v_city': 'city timelapse day', 'v_clouds': 'clouds timelapse blue sky', 'v_typing': 'typing on laptop', 'v_books': 'library books'}

def get(url, headers={}):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={**UA, **headers}), timeout=40))

def bright(hexc):
    try:
        h = hexc.lstrip('#'); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4)); return 0.299 * r + 0.587 * g + 0.114 * b
    except Exception: return 128

man = json.load(open('assets/manifest.json')); have = {m['key'] for m in man}; seen = {m.get('page') for m in man}
os.makedirs('assets/img', exist_ok=True); os.makedirs('assets/vid', exist_ok=True)
for key, q in Q.items():
    if any(k.startswith(key + '_') or k == key for k in have):
        continue
    try:
        d = get('https://api.pexels.com/v1/search?' + urllib.parse.urlencode({'query': q, 'per_page': 30, 'orientation': 'landscape'}), {'Authorization': K['PEXELS_KEY']})
    except Exception as e:
        print('err', q, e); continue
    ph = [p for p in d.get('photos', []) if p['width'] >= 3840 and p['height'] >= 2160 and p['url'] not in seen and bright(p.get('avg_color')) >= 110]
    ph.sort(key=lambda p: -bright(p.get('avg_color')))
    for n, p in enumerate(ph[:2]):
        k = f'{key}_{n+1}'; f = f'assets/img/{k}.jpg'
        try:
            raw = urllib.request.urlopen(urllib.request.Request(p['src']['original'], headers=UA), timeout=90).read()
            open(f + '.tmp', 'wb').write(raw)
            im = Image.open(f + '.tmp').convert('RGB')
            if im.width > 5200: im = im.resize((5200, int(im.height * 5200 / im.width)), Image.LANCZOS)
            im.save(f, quality=90); os.remove(f + '.tmp')
        except Exception as e:
            print('dl err', k, e); continue
        man.append(dict(key=k, kind='image', file=f, w=p['width'], h=p['height'], page=p['url'], src=p['src']['original'], source='Pexels',
                        author=p['photographer'], license='Pexels License', title=(p.get('alt') or q)[:140], prompt=q))
        seen.add(p['url']); print('ok', k, p['width'], p['height'], round(bright(p.get('avg_color'))), flush=True)
    time.sleep(0.4)
for key, q in VQ.items():
    if key in have: continue
    try:
        d = get('https://api.pexels.com/videos/search?' + urllib.parse.urlencode({'query': q, 'per_page': 15, 'orientation': 'landscape'}), {'Authorization': K['PEXELS_KEY']})
    except Exception as e:
        print('err', q, e); continue
    for v in d.get('videos', []):
        fs = [x for x in v['video_files'] if (x.get('width') or 0) >= 3840 and (x.get('height') or 0) >= 2160]
        if not fs or v['url'] in seen or v['duration'] < 8: continue
        fsel = sorted(fs, key=lambda x: x['width'])[0]; f = f'assets/vid/{key}.mp4'
        try:
            raw = urllib.request.urlopen(urllib.request.Request(fsel['link'], headers=UA), timeout=180).read(); open(f + '.raw', 'wb').write(raw)
            # normalise to 4K 30fps, 12s max, no audio (cheap to decode later)
            os.system(f"ffmpeg -y -loglevel error -i {f}.raw -t 12 -an -vf scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,fps=30 -c:v libx264 -preset veryfast -crf 20 {f} && rm {f}.raw")
        except Exception as e:
            print('vdl err', key, e); continue
        man.append(dict(key=key, kind='video', file=f, w=fsel['width'], h=fsel['height'], page=v['url'], src=fsel['link'], source='Pexels Video',
                        author=v['user']['name'], license='Pexels License', title=q, prompt=q))
        seen.add(v['url']); print('ok video', key, flush=True); break
json.dump(man, open('assets/manifest.json', 'w'), ensure_ascii=False, indent=1)
print('manifest', len(man))
