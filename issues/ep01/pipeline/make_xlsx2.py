import json, re, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
M = json.load(open('assets/manifest.json')); C = json.load(open('assets/candidates.json'))
q = {(x['kind'], str(x['id'])): x['q'] for x in C if x['site'].startswith('Pexels')}
use = {}
for lang in ('ko', 'en', 'jp', 'de'):
    for f in ('longform', 'shorts', 'feed'):
        for c in json.load(open(f'scripts/{lang}_{f}.json'))['chapters']:
            for p in c.get('visuals', []):
                for k in M:
                    key = k['key']
                    if key == p or re.fullmatch(re.escape(p) + r'(_\d+|2)?', key):
                        use.setdefault(key, set()).add(f'{f}')
wb = Workbook(); ws = wb.active; ws.title = '이미지·영상 목록'
ws.append(['번호', '키', '종류', '제목(설명)', '영문 프롬프트 / 검색어', '원본 해상도', '원본 웹 주소', '원본 파일 주소', 'GitHub 경로', '출처', '작가', '라이선스', '사용 위치(ko·en·jp 공통)'])
for i, m in enumerate(M, 1):
    pid = re.search(r'(\d+)/?$', m['page']).group(1)
    pr = m.get('prompt') or q.get(('photo' if m['kind'] == 'image' else 'video', pid), '')
    gh = f"soulthread88/imgs/issues/ep01/img/{m['key']}.jpg" if m['kind'] == 'image' else f"soulthread88/videos/issues/ep01/broll/{m['key']}.mp4"
    ws.append([i, m['key'], '이미지' if m['kind'] == 'image' else '영상', m['title'], f'{pr}, bright, photo-realistic, cinematic, 3840x2160 4K',
               f"{m['w']}×{m['h']}", m['page'], m['src'], gh, m['source'], m['author'], m['license'], ', '.join(sorted(use.get(m['key'], {'예비'})))])
ws2 = wb.create_sheet('썸네일'); ws2.append(['번호', '언어', '플랫폼', '파일명', '해상도', '배경 소재 키', 'GitHub 경로', '출처'])
T = [('youtube', 'courthouse', 3840, 2160), ('facebook', 'lady_justice2', 3840, 2160), ('x', 'gavel', 3840, 2160), ('shorts', 'lady_justice', 2160, 3840),
     ('reels', 'gavel_b_1', 2160, 3840), ('tiktok', 'paper_stack', 2160, 3840), ('threads', 'law_book2', 2160, 2700), ('instagram_feed', 'hourglass', 2160, 2700)]
n = 0
for lang in ('ko', 'en', 'jp', 'de'):
    for p, b, w, h in T:
        n += 1; fn = f'issues-ep01-{p}-{lang}-thumb.jpg'
        ws2.append([n, lang, p, fn, f'{w}×{h}', b, f'soulthread88/imgs/issues/ep01/thumbs/{fn}', 'ISSUES 제작자 제공 썸네일'])
ws3 = wb.create_sheet('영상·오디오'); ws3.append(['번호', '언어', '형식', '플랫폼', '파일명', '해상도', '길이(초)', '용량(MB)', '저장 위치', '나레이션'])
D = json.load(open('out/video3/durations.json')) if os.path.exists('out/video3/durations.json') else {}
NARR = {'ko': 'Typecast 인화', 'en': 'Microsoft Edge 무료 음성 Ava (en-US-AvaMultilingualNeural)', 'jp': 'Microsoft Edge 무료 음성 Nanami (ja-JP-NanamiNeural)', 'de': 'Microsoft Edge 무료 음성 Seraphina (de-DE-SeraphinaMultilingualNeural)'}
n = 0
for lang in ('ko', 'en', 'jp', 'de'):
    for f, pl, res in (('long', 'YouTube · Facebook · X', '3840×2160'), ('shorts', 'Shorts · Reels · TikTok', '2160×3840'), ('threads', 'Threads · Instagram Feed', '2160×2700')):
        n += 1; vid = f'issues-ep01-{f}-{lang}'; d = D.get(vid, {})
        loc = (f'G:\\내 드라이브\\ai\\github\\issues\\ep01\\{lang}\\video (4K 원본) / soulthread88/videos/issues/ep01/{vid}-preview720.mp4 (미리보기)' if f == 'long'
               else f'soulthread88/videos/issues/ep01/{vid}.mp4 + G: 드라이브 issues\\ep01\\{lang}\\video')
        ws3.append([n, lang, f, pl, vid + '.mp4', res, d.get('dur'), d.get('mb'), loc, NARR[lang]])
ws4 = wb.create_sheet('요약'); ws4.append(['항목', '값'])
ws4.append(['이미지 수', "=COUNTIF('이미지·영상 목록'!C:C,\"이미지\")"]); ws4.append(['영상 소재 수', "=COUNTIF('이미지·영상 목록'!C:C,\"영상\")"])
ws4.append(['썸네일 수', '=COUNTA(썸네일!C:C)-1']); ws4.append(['MP4 수', "=COUNTA('영상·오디오'!E:E)-1"])
ws4.append(['비고', '모든 소재는 Pexels(Pexels License) 3840px 이상 원본. Wikimedia Commons는 요청 제한(HTTP 429), Pixabay 무료 API는 1280px 미리보기만 제공해 4K 기준 미달로 제외. 실제 한국 기관이 아닌 외국 건물 사진(미국 법원 등)은 일반 이미지로만 사용하고 출처에 장소를 밝힘. 한국어 나레이션은 Typecast 인화. 영어·일본어·독일어는 요청에 따라 무료 음성인 Microsoft Edge 신경망 음성(Ava, Nanami, Seraphina)을 사용.'])
hdr = PatternFill('solid', fgColor='14213D'); thin = Side(style='thin', color='CCCCCC')
for s in (ws, ws2, ws3, ws4):
    for row in s.iter_rows():
        for c in row:
            c.font = Font(name='Arial', size=10, bold=c.row == 1, color='FFFFFF' if c.row == 1 else '000000')
            if c.row == 1: c.fill = hdr
            c.alignment = Alignment(vertical='top', wrap_text=True); c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
    s.freeze_panes = 'A2'
for s, w in ((ws, [6, 16, 7, 40, 40, 12, 40, 40, 46, 12, 18, 14, 24]), (ws2, [6, 6, 14, 36, 12, 14, 56, 34]), (ws3, [6, 6, 10, 22, 34, 12, 10, 10, 60, 18]), (ws4, [14, 90])):
    for i, x in enumerate(w, 1): s.column_dimensions[get_column_letter(i)].width = x
wb.save('out/issues-ep01-assets.xlsx'); print('ok')
