import json,re
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter
M=json.load(open('assets/manifest.json')); C=json.load(open('assets/candidates.json'))
q={(x['kind'],str(x['id'])):x['q'] for x in C if x['site'].startswith('Pexels')}
use={}
for f in ['ko_longform','ko_shorts','ko_feed']:
    for c in json.load(open(f'scripts/{f}.json'))['chapters']:
        use.setdefault(c['visual'],[]).append(f.replace('ko_','')+': '+c['title'])
pool=eval(re.search(r'POOL = (\{.*?\n\})',open('tools/render.py').read(),re.S).group(1))
for k,v in pool.items():
    for x in v: use.setdefault(x,[]).append(f'보조 컷({k})')
wb=Workbook(); ws=wb.active; ws.title='이미지·영상 목록'
ws.append(['번호','키','종류','제목(설명)','영문 프롬프트 / 검색어','해상도','원본 웹 주소','원본 파일 주소','GitHub 경로','출처','작가','라이선스','사용 위치'])
for i,m in enumerate(M,1):
    pid=re.search(r'(\d+)/?$',m['page']).group(1); pr=q.get(('photo' if m['kind']=='image' else 'video',pid),'')
    gh=f"soulthread88/imgs/issues/ep14/img/{m['key']}.jpg" if m['kind']=='image' else f"soulthread88/videos/issues/ep14/broll/{m['key']}.mp4"
    ws.append([i,m['key'],'이미지' if m['kind']=='image' else '영상',m['title'],f'{pr}, bright, 3840x2160 4K',f"{m['w']}×{m['h']}",m['page'],m['src'],gh,m['source'],m['author'],m['license'],'; '.join(use.get(m['key'],['예비']))])
ws2=wb.create_sheet('썸네일'); ws2.append(['번호','플랫폼','파일명','해상도','배경 소재 키','GitHub 경로','출처'])
T=[('youtube','courthouse',3840,2160),('facebook','lady_justice2',3840,2160),('x','gavel',3840,2160),('shorts','lady_justice',2160,3840),('reels','lady_justice2',2160,3840),('tiktok','paper_stack',2160,3840),('threads','law_book',2160,2700),('instagram_feed','hourglass',2160,2700)]
for i,(p,b,w,h) in enumerate(T,1): ws2.append([i,p,f'issue-ep14-{p}-ko-thumb.jpg',f'{w}×{h}',b,f'soulthread88/imgs/issues/ep14/thumbs/issue-ep14-{p}-ko-thumb.jpg','이슈렌즈 제작 (배경: Pexels, Pexels License)'])
ws3=wb.create_sheet('요약'); ws3.append(['항목','값'])
ws3.append(['이미지 수',"=COUNTIF('이미지·영상 목록'!C:C,\"이미지\")"]); ws3.append(['영상 수',"=COUNTIF('이미지·영상 목록'!C:C,\"영상\")"]); ws3.append(['썸네일 수','=COUNTA(썸네일!B:B)-1'])
ws3.append(['비고','모두 3840px 이상 원본. Wikimedia Commons는 요청 제한(HTTP 429)으로 이번 회차 미사용, Pixabay 무료 API는 1280px 미리보기만 제공해 4K 기준 미달로 제외. 어두운 Pexels 영상 4건은 밝은 화면 원칙에 따라 제외.'])
hdr=PatternFill('solid',fgColor='14213D'); thin=Side(style='thin',color='CCCCCC')
for s in (ws,ws2,ws3):
    for row in s.iter_rows():
        for c in row:
            c.font=Font(name='Arial',size=10,bold=c.row==1,color='FFFFFF' if c.row==1 else '000000')
            if c.row==1: c.fill=hdr
            c.alignment=Alignment(vertical='top',wrap_text=True); c.border=Border(top=thin,bottom=thin,left=thin,right=thin)
    s.freeze_panes='A2'
for s,w in ((ws,[6,18,7,40,34,12,40,40,46,14,18,14,40]),(ws2,[6,14,34,12,14,52,34]),(ws3,[14,80])):
    for i,x in enumerate(w,1): s.column_dimensions[get_column_letter(i)].width=x
wb.save('out/issue-ep14-assets-ko.xlsx')
