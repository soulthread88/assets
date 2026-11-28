"""Build EP14 KO video pages (3) + blog pages (4). Self-contained HTML, contenteditable,
hover '교체' button (local file picker), click-to-enlarge lightbox, italic '출처:' captions."""
import json, os, html, re

EP = 'ep14'; LANG = 'ko'
IMG = 'https://raw.githubusercontent.com/soulthread88/imgs/main/issues/ep14'
VID = 'https://raw.githubusercontent.com/soulthread88/videos/main/issues/ep14'
AUD = 'https://raw.githubusercontent.com/soulthread88/audio/main/issues/ep14'
AST = 'https://raw.githubusercontent.com/soulthread88/assets/main/issues/ep14'
M = {m['key']: m for m in json.load(open('assets/manifest.json'))}
L = json.load(open('scripts/ko_longform.json')); S = json.load(open('scripts/ko_shorts.json'))
F = json.load(open('scripts/ko_feed.json')); P = json.load(open('scripts/ko_posts.json'))
e = html.escape

CSS = """
:root{--ink:#14213d;--muted:#3d4a5c;--bg:#fbfaf6;--card:#fff;--yellow:#FFE500;--red:#c81e1e;--line:#d9dde3}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:20px/1.85 'Noto Sans KR','Apple SD Gothic Neo',sans-serif;word-break:keep-all}
main{max-width:1080px;margin:0 auto;padding:28px 20px 80px;outline:none}
h1{font-size:clamp(30px,4.4vw,48px);line-height:1.3;margin:.2em 0 .4em;font-weight:900}
h2{font-size:clamp(25px,3.2vw,34px);line-height:1.4;margin:1.8em 0 .6em;font-weight:800;border-left:10px solid var(--yellow);padding-left:14px}
h3{font-size:24px;margin:1.4em 0 .4em;font-weight:800}
p{margin:.7em 0}a{color:#0b4fb3}
.kicker{display:inline-block;background:var(--red);color:#fff;font-weight:800;font-size:15px;letter-spacing:.06em;padding:4px 12px;border-radius:6px}
.lead{font-size:23px;color:var(--muted);font-weight:500}
.meta{font-size:16px;color:var(--muted)}
.media{margin:22px 0 6px}
.media-box{position:relative;display:block;width:100%;background:#eef1f4;border-radius:14px;overflow:hidden;cursor:zoom-in}
.media-box img,.media-box video{display:block;width:100%;height:auto}
.media-box.r169{aspect-ratio:16/9}.media-box.r916{aspect-ratio:9/16;max-width:460px;margin:0 auto}.media-box.r45{aspect-ratio:4/5;max-width:620px;margin:0 auto}
.media-box.r169 img,.media-box.r169 video,.media-box.r916 img,.media-box.r916 video,.media-box.r45 img,.media-box.r45 video{height:100%;object-fit:cover}
.swap-btn{position:absolute;top:12px;right:12px;z-index:3;font:800 16px 'Noto Sans KR',sans-serif;padding:9px 16px;border-radius:999px;border:2px solid #fff;background:rgba(20,33,61,.88);color:#fff;cursor:pointer;opacity:0;visibility:hidden;transform:translateY(-4px);transition:opacity .2s,transform .2s,visibility .2s}
.media-box:hover .swap-btn,.media-box:focus-within .swap-btn,.media-box.near .swap-btn{opacity:1;visibility:visible;transform:none}
.swap-btn:hover,.swap-btn:focus-visible{background:var(--red)}
.src{margin:6px 2px 22px;font-size:14px;line-height:1.5;color:#55606e}.src em{font-style:italic}
.box{background:#fff;border:2px solid var(--line);border-radius:16px;padding:18px 22px;margin:20px 0}
.box.sum{border-color:#f0c800;background:#fffbe0}
.law{background:#f3f6fb;border-left:8px solid #14213d;padding:16px 20px;border-radius:10px;font-size:19px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px}
.post{background:#fff;border:2px solid var(--line);border-radius:16px;padding:18px}
.post h3{margin-top:0}.tag{color:#0b4fb3;font-weight:700}
.thread li{margin:.4em 0}
.num{font-size:36px;font-weight:900;color:var(--red)}
.toc a{text-decoration:none}.toc li{margin:.2em 0}
table{border-collapse:collapse;width:100%;font-size:18px}td,th{border:1px solid var(--line);padding:10px;text-align:left}th{background:#f3f6fb}
.sources{font-size:16px}.sources li{margin:.3em 0}
dialog.lb{border:0;padding:0;background:transparent;max-width:96vw;max-height:94vh}
dialog.lb::backdrop{background:rgba(0,0,0,.86)}
dialog.lb img,dialog.lb video{display:block;width:90vw;max-height:90vh;object-fit:contain;border-radius:10px}
dialog.lb button{position:fixed;top:14px;right:18px;width:52px;height:52px;border-radius:50%;border:2px solid #fff;background:rgba(0,0,0,.6);color:#fff;font-size:28px;cursor:pointer}
.platform-tabs{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}.platform-tabs a{background:#14213d;color:#fff;padding:8px 16px;border-radius:999px;text-decoration:none;font-weight:700;font-size:17px}
@media(max-width:640px){body{font-size:19px}main{padding:18px 14px 60px}.swap-btn{font-size:15px;padding:8px 13px}}
@media(hover:none){.media-box.near .swap-btn{opacity:1;visibility:visible}}
"""

JS = """
(function(){
 var input=document.createElement('input');input.type='file';input.accept='image/*,video/*';input.hidden=true;document.body.appendChild(input);
 var target=null;
 var lb=document.createElement('dialog');lb.className='lb';lb.innerHTML='<button type="button" aria-label="닫기">×</button><div class="lbc"></div>';document.body.appendChild(lb);
 lb.addEventListener('click',function(){lb.close();lb.querySelector('.lbc').innerHTML='';});
 function media(box){return box.querySelector('img,video');}
 function openLB(box){var m=media(box);if(!m)return;var c=lb.querySelector('.lbc');c.innerHTML='';var n;
  if(m.tagName==='VIDEO'){n=document.createElement('video');n.src=m.currentSrc||m.src;n.controls=true;n.autoplay=true;n.playsInline=true;}
  else{n=document.createElement('img');n.src=m.currentSrc||m.src;n.alt=m.alt||'';}
  c.appendChild(n);lb.showModal?lb.showModal():lb.setAttribute('open','');}
 input.addEventListener('change',function(){var f=input.files&&input.files[0];if(!f||!target)return;
  var url=URL.createObjectURL(f),old=media(target),n;
  if(f.type.indexOf('video')===0){n=document.createElement('video');n.controls=true;n.playsInline=true;n.preload='metadata';}
  else{n=document.createElement('img');n.alt=f.name;}
  n.src=url;if(old)old.replaceWith(n);else target.prepend(n);
  var cap=target.parentNode.querySelector('.src em');if(cap)cap.textContent='출처: 사용자 제공 파일 ('+f.name+')';
  input.value='';});
 document.querySelectorAll('.media-box').forEach(function(box){
  var b=document.createElement('button');b.type='button';b.className='swap-btn';b.textContent='🔄 교체';b.setAttribute('contenteditable','false');b.setAttribute('aria-label','이미지·영상 교체');box.appendChild(b);
  box.setAttribute('contenteditable','false');box.tabIndex=0;
  b.addEventListener('click',function(ev){ev.stopPropagation();ev.preventDefault();target=box;input.click();});
  box.addEventListener('click',function(ev){if(b.contains(ev.target))return;var m=media(box);if(m&&m.tagName==='VIDEO'&&ev.target===m&&ev.offsetY>m.clientHeight-48)return;ev.preventDefault();openLB(box);});
  box.addEventListener('keydown',function(ev){if(ev.target===box&&(ev.key==='Enter'||ev.key===' ')){ev.preventDefault();openLB(box);}});
  var t;box.addEventListener('touchstart',function(){box.classList.add('near');clearTimeout(t);t=setTimeout(function(){box.classList.remove('near');},3500);},{passive:true});
  box.addEventListener('pointermove',function(ev){if(ev.pointerType==='mouse')box.classList.add('near');});
  box.addEventListener('pointerleave',function(){box.classList.remove('near');});
 });
})();
"""

def src_line(key):
    m = M[key]
    return f"출처: {m['source']} · {e(m['author'])} ({m['license']}) — {m['page']}"

def img_box(key, alt, ratio='r169'):
    m = M[key]
    if m['kind'] == 'video':
        inner = f'<video src="{VID}/broll/{key}.mp4" poster="{IMG}/broll/{key}.jpg" muted loop playsinline preload="metadata" aria-label="{e(alt)}"></video>'
    else:
        inner = f'<img src="{IMG}/img/{key}.jpg" alt="{e(alt)}" loading="lazy">'
    return (f'<figure class="media"><div class="media-box {ratio}">{inner}</div>'
            f'<p class="src"><em>{src_line(key)}</em></p></figure>')

def thumb_box(name, alt, ratio, bgkey):
    return (f'<figure class="media"><div class="media-box {ratio}"><img src="{IMG}/thumbs/issue-ep14-{name}-ko-thumb.jpg" alt="{e(alt)}" loading="lazy"></div>'
            f'<p class="src"><em>출처: 이슈렌즈 제작 썸네일 (배경 {src_line(bgkey).replace("출처: ","")})</em></p></figure>')

def video_box(file, poster, ratio, alt, note):
    return (f'<figure class="media"><div class="media-box {ratio}"><video src="{file}" poster="{poster}" controls playsinline preload="metadata" aria-label="{e(alt)}"></video></div>'
            f'<p class="src"><em>출처: {note}</em></p></figure>')

def page(title, desc, body, canonical=''):
    return f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{IMG}/thumbs/issue-ep14-youtube-ko-thumb.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;800;900&display=swap" rel="stylesheet">
<style>{CSS}</style></head>
<body><main contenteditable="true" spellcheck="false">
{body}
</main><script>{JS}</script></body></html>"""

LAW = """<div class="law"><b>형법 제123조의2(법왜곡)</b><br>
형사사건의 재판에 관여하는 법관, 공소를 제기하거나 유지하는 검사 또는 범죄수사에 관한 직무를 수행하는 자가 타인에게 위법 또는 부당하게 이익을 주거나 권익을 해할 목적으로 재판 또는 수사 중인 형사사건에 관하여 다음 각 호의 어느 하나에 해당하는 행위를 한 경우에는 10년 이하의 징역과 10년 이하의 자격정지에 처한다.<br>
1. 법령의 적용 요건이 충족되지 아니함을 알면서도 이를 적용하거나, 적용되어야 할 법령임을 알면서도 이를 적용하지 아니하여 의도적으로 재판 및 수사의 결과에 영향을 미친 경우. 다만, 법령 해석의 합리적 범위에서 이루어진 재량적 판단은 이에 해당하지 아니한다.<br>
2. 사건에 관한 증거를 인멸, 은닉, 위조 또는 변조하거나 위조 또는 변조된 증거를 그 사정을 알면서 재판 또는 수사에 사용한 경우<br>
3. 폭행, 협박, 위계, 그 밖의 방법으로 위법하게 증거를 수집하거나, 적법한 증거가 존재하지 아니함을 알면서도 범죄사실을 인정한 경우</div>
<p class="src"><em>출처: 형법 일부개정 법률 제21450호(2026.3.12 공포·시행), 조문 인용 — 로톡 정리본 및 법무부 공포 알림</em></p>"""

SUMMARY = """<div class="box sum"><b>한눈에 보기</b><ul>
<li>형법 제123조의2 ‘법왜곡죄’ — 2026.2.26 국회 통과(재석 170·찬성 163·반대 3·기권 4), 3.12 공포·시행</li>
<li>형사사건의 법관·검사·수사관이 고의·목적을 갖고 법을 비틀거나 증거를 조작·위법 수집하면 10년 이하 징역+10년 이하 자격정지</li>
<li>시행 6개월(9.12)까지 피고소·피고발 1만3,953명, 경찰관 3,971명(28.5%) 최다 · 법관 529명(7.24 기준)</li>
<li>‘1호’ 조희대 대법원장 고발 → 7.2 각하(형벌불소급) · 5월 초 기준 혐의 인정 송치 0건</li>
</ul></div>"""

def sources_html():
    return '<h2>출처</h2><ol class="sources">' + ''.join(f'<li><a href="{u}" target="_blank" rel="noopener">{e(t)}</a></li>' for t, u in L['sources']) + '</ol>'

CH_IMG = ['gavel', 'law_book', 'seoul_river', 'v_scale', 'lady_justice', 'courthouse', 'paper_stack', 'v_paperwork', 'bverfg', 'justice_statue_sky', 'hourglass']

def script_section(sc, heading):
    out = [f'<h2>{heading}</h2>']
    for c in sc['chapters']:
        out.append(f'<h3>{e(c["title"])}</h3><p class="meta">화면 카드: {e(c["card"]).replace(chr(10)," / ")}</p><p>{e(c["text"])}</p>')
    return ''.join(out)

def posts_section(keys):
    names = {'youtube': 'YouTube', 'facebook': 'Facebook', 'x': 'X (Twitter)', 'shorts': 'YouTube Shorts', 'reels': 'Instagram Reels',
             'tiktok': 'TikTok', 'threads': 'Threads', 'instagram_feed': 'Instagram Feed'}
    ratio = {'youtube': 'r169', 'facebook': 'r169', 'x': 'r169', 'shorts': 'r916', 'reels': 'r916', 'tiktok': 'r916', 'threads': 'r45', 'instagram_feed': 'r45'}
    bg = {'youtube': 'courthouse', 'facebook': 'lady_justice2', 'x': 'gavel', 'shorts': 'lady_justice', 'reels': 'lady_justice2', 'tiktok': 'paper_stack', 'threads': 'law_book', 'instagram_feed': 'hourglass'}
    out = ['<h2>플랫폼별 썸네일 · 게시 문구</h2><div class="platform-tabs">' + ''.join(f'<a href="#p-{k}">{names[k]}</a>' for k in keys) + '</div>']
    for k in keys:
        p = P[k]; parts = [f'<div class="post" id="p-{k}"><h3>{names[k]}</h3>', thumb_box(k, f'{names[k]} 썸네일', ratio[k], bg[k])]
        if 'title' in p: parts.append(f'<p><b>제목:</b> {e(p["title"])}</p>')
        if 'body' in p: parts.append('<p>' + e(p['body']).replace('\n', '<br>') + '</p>')
        for lk in ('thread', 'posts'):
            if lk in p: parts.append('<ol class="thread">' + ''.join(f'<li>{e(x)}</li>' for x in p[lk]) + '</ol>')
        if 'tags' in p: parts.append(f'<p class="tag">{e(p["tags"])}</p>')
        parts.append('</div>'); out.append(''.join(parts))
    return ''.join(out)

def video_page(kind):
    if kind == 'longform':
        sc, keys, ratio = L, ['youtube', 'facebook', 'x'], 'r169'
        vid = video_box(f'{VID}/issue-ep14-longform-ko-preview.mp4', f'{IMG}/thumbs/issue-ep14-youtube-ko-thumb.jpg', ratio, 'Longform 영상',
                        '이슈렌즈 제작 영상 (3840×2160). 4K 원본 MP4는 용량 때문에 Google Drive(G:) 보관 — 업로드 후 ‘교체’로 바꿔 넣으세요')
        h = 'issue ep14 [YouTube Longform · Facebook · X] [ko]'
    elif kind == 'shorts':
        sc, keys, ratio = S, ['shorts', 'reels', 'tiktok'], 'r916'
        vid = video_box(f'{VID}/issue-ep14-shorts-ko.mp4', f'{IMG}/thumbs/issue-ep14-shorts-ko-thumb.jpg', ratio, 'Shorts 영상', '이슈렌즈 제작 영상 (2160×3840)')
        h = 'issue ep14 [Shorts · Instagram Reels · TikTok] [ko]'
    else:
        sc, keys, ratio = F, ['threads', 'instagram_feed'], 'r45'
        vid = video_box(f'{VID}/issue-ep14-feed-ko.mp4', f'{IMG}/thumbs/issue-ep14-instagram_feed-ko-thumb.jpg', ratio, 'Feed 영상', '이슈렌즈 제작 영상 (2160×2700)')
        h = 'issue ep14 [Threads · Instagram Feed] [ko]'
    body = (f'<span class="kicker">ISSUE LENS · EP14 · KO</span><h1>{e(sc["title"])}</h1><p class="meta">{h} · 2026.11.29 기준 · 확인된 보도·공식 자료 기반</p>'
            + vid + SUMMARY + posts_section(keys) + script_section(sc, '대본 (나레이션: Typecast ‘인화’)')
            + f'<h2>자막 파일</h2><p><a href="{AST}/subtitles/{sc["id"]}.srt">{sc["id"]}.srt 내려받기</a></p>' + sources_html())
    return page(f'{sc["title"]} | {h}', '법왜곡죄(형법 제123조의2) 시행 9개월 — 조문, 국회 통과, 찬반 논리, 1호 고발 각하, 고소 통계, 독일 비교', body)

def article(variant):
    ch = L['chapters']
    intro = {
     'wordpress': '<p class="lead">형법 제123조의2, 이른바 ‘법왜곡죄’가 시행된 지 9개월이 지났습니다. 이 글은 조문 전문부터 국회 통과 과정, 찬반 논리, 현장 통계, 독일 사례까지 확인된 보도와 공식 자료를 바탕으로 정리한 해설입니다.</p>',
     'substack': '<p class="lead">안녕하세요, 이슈렌즈입니다. 이번 주에는 많은 분들이 궁금해하신 ‘법왜곡죄’를 다룹니다. 판사도 고소당하는 법, 9개월 동안 무슨 일이 있었을까요? 커피 한 잔 하시며 천천히 읽어 주세요.</p>',
     'naver': '<p class="lead">📌 요즘 뉴스에 자주 나오는 <b>법왜곡죄</b>! 어렵게 느껴지시죠? 어르신들도 한 번에 이해하시도록 쉽고 크게 정리했습니다.</p>',
     'tistory': '<p class="lead">법왜곡죄(형법 제123조의2)의 조문, 입법 과정, 찬반 쟁점, 시행 9개월 통계를 항목별로 정리했습니다. 목차를 눌러 필요한 부분만 보셔도 됩니다.</p>'}[variant]
    toc = '<div class="box toc"><b>목차</b><ol>' + ''.join(f'<li><a href="#s{i}">{e(c["title"])}</a></li>' for i, c in enumerate(ch) if i) + '</ol></div>'
    parts = [f'<span class="kicker">ISSUE LENS · EP14</span><h1>{e(L["title"])}</h1><p class="meta">글 이슈렌즈 · 2026년 11월 29일 기준 · 출처는 글 끝에 정리</p>',
             thumb_box('youtube' if variant != 'naver' else 'facebook', '법왜곡죄 9개월 썸네일', 'r169', 'courthouse' if variant != 'naver' else 'lady_justice2'), intro, SUMMARY]
    if variant in ('wordpress', 'tistory'): parts.append(toc)
    parts.append(video_box(f'{VID}/issue-ep14-shorts-ko.mp4', f'{IMG}/thumbs/issue-ep14-shorts-ko-thumb.jpg', 'r916', '법왜곡죄 3분 요약 영상', '이슈렌즈 제작 Shorts 영상 (2160×3840)'))
    for i, c in enumerate(ch):
        if i == 0: continue
        parts.append(f'<h2 id="s{i}">{e(c["title"])}</h2>')
        parts.append(img_box(CH_IMG[i], c['card'].replace('\n', ' · ')))
        if i == 1: parts.append(LAW)
        txt = c['text']
        if variant == 'naver':
            sents = re.split(r'(?<=[.?!])\s+', txt)
            parts.append('<p>' + '</p><p>'.join(e(s) for s in sents) + '</p>')
        else:
            parts.append(f'<p>{e(txt)}</p>')
        if i == 6:
            parts.append('<table><tr><th>기준일</th><th>건수·인원</th><th>내용</th></tr>'
                         '<tr><td>3.12~3.25</td><td>44건 · 118명</td><td>시행 2주, 하루 약 4명꼴</td></tr>'
                         '<tr><td>5월 초</td><td>5,805건</td><td>혐의 인정 송치 0건, 비신분자 59.6%</td></tr>'
                         '<tr><td>7.24</td><td>812건 · 1만2,892명</td><td>경찰 3,535 · 검사 727 · 법관 529 · 수사관·특사경 167, 9,326명 종결</td></tr>'
                         '<tr><td>9.12 (6개월)</td><td>1만3,953명</td><td>경찰관 3,971명(28.5%) 최다</td></tr></table>'
                         '<p class="src"><em>출처: 헤럴드경제·경향신문·세계일보·트윅24 보도(경찰청 집계) 재구성</em></p>')
    if variant == 'wordpress':
        parts.append('<h2>자주 묻는 질문</h2><h3>판결이 틀리면 판사가 처벌받나요?</h3><p>아닙니다. 법령 해석의 합리적 범위 안에서 한 재량적 판단은 처벌 대상이 아니며, 고의와 목적이 입증되어야 합니다.</p>'
                     '<h3>법 시행 전 판결도 고소할 수 있나요?</h3><p>헌법 제13조 제1항의 형벌불소급 원칙에 따라 시행(2026.3.12) 전 행위에는 적용되지 않습니다. 조희대 대법원장 고발도 이 이유로 각하됐습니다.</p>')
    if variant == 'substack':
        parts.append('<div class="box"><b>이번 주 생각해 볼 질문</b><p>판사와 검사의 고의적 잘못에 책임을 묻는 일과, 판결에 불만인 사람의 무분별한 고소를 막는 일 — 두 가지를 함께 지키려면 어떤 장치가 필요할까요? 답장으로 의견을 보내 주세요.</p></div>')
    if variant == 'naver':
        parts.append('<div class="box sum"><b>✅ 세 줄 요약</b><ol><li>판사·검사·경찰이 일부러 법을 비틀면 최대 징역 10년</li><li>6개월 동안 1만3,953명이 고소·고발됐지만 송치는 거의 없음</li><li>찬성 “사법에도 책임” vs 반대 “기준 모호·판사 위축”</li></ol></div>')
    if variant == 'tistory':
        parts.append('<p class="tag">태그: 법왜곡죄, 형법123조의2, 사법개혁3법, 재판소원, 대법관증원, 조희대, 형벌불소급, 독일형법339조</p>')
    parts.append(sources_html())
    title = f'{L["title"]} | issue ep14 [{variant.capitalize()} blog] [ko]'
    return page(title, '법왜곡죄 시행 9개월 해설 — 조문 전문, 국회 통과, 찬반, 통계, 독일 비교', ''.join(parts))

if __name__ == '__main__':
    od = 'out/html/issues/ep14/ko'
    os.makedirs(f'{od}/video', exist_ok=True); os.makedirs(f'{od}/blog', exist_ok=True)
    for k in ('longform', 'shorts', 'feed'):
        open(f'{od}/video/issue-ep14-{k}-ko.html', 'w').write(video_page(k))
    for v in ('wordpress', 'substack', 'naver', 'tistory'):
        open(f'{od}/blog/issue-ep14-{v}-ko.html', 'w').write(article(v))
    print('ok')
