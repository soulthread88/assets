import sys; sys.path.insert(0,'tools'); import gfx
T=[('youtube','courthouse',3840,2160,'landscape','판사도 고소당하는','‘법왜곡죄’ 9개월','1만3,953명 피고소','YouTube',(255,229,0)),
('facebook','lady_justice2',3840,2160,'landscape','사법에 책임인가,\n고소 폭탄인가','법왜곡죄 9개월','찬반 쟁점 총정리','Facebook',(255,229,0)),
('x','gavel',3840,2160,'landscape','법왜곡죄 시행 9개월','송치 0건의 의미','팩트체크','X',(120,230,255)),
('shorts','lady_justice',2160,3840,'portrait','판사를 고소하는 나라?','법왜곡죄 9개월','송치 0건 (5월 초)','Shorts',(255,229,0)),
('reels','lady_justice2',2160,3840,'portrait','집행유예 줬다고','재판장 고소?','실제 사례','Reels',(255,229,0)),
('tiktok','paper_stack',2160,3840,'portrait','6개월 만에','1만3,953명\n고소','법왜곡죄','TikTok',(120,230,255)),
('threads','law_book2',2160,2700,'feed','법왜곡죄','7가지 질문으로\n정리','Q&A','Threads',(255,229,0)),
('instagram_feed','hourglass',2160,2700,'feed','법왜곡죄 9개월','무엇이 달라졌나','7 Q&A','Instagram',(255,229,0))]
for name,bg,W,H,lay,l1,l2,b,pl,acc in T:
    gfx.thumbnail(f'assets/img/{bg}.jpg',W,H,f'out/thumbs/issue-ep14-{name}-ko-thumb.jpg','ISSUE LENS EP14',l1,l2,b,accent=acc,layout=lay,platform=pl)
