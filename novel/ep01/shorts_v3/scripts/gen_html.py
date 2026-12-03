"""Rebuild the three shorts web pages from the uploaded originals: same site chrome & scripts, new slides
(thumbnail-first, +10pt type, platform safe zones, captions synced to narration via postMessage)."""
import json, sys, os, html, re
sys.path.insert(0, os.path.dirname(__file__))
from strings import S; import tpl
W = "/home/claude/work"; UP = "/mnt/user-data/uploads"
SRC = {"ko": "2441f3e9-epic_fury_ep01_shorts_ko.html", "en": "edc7abe9-epic_fury_ep01_shorts_en.html", "jp": "c84c67ae-epic_fury_ep01_shorts_jp.html"}
RAW = "https://raw.githubusercontent.com/soulthread88"
V3 = f"{RAW}/videos/main/novel/ep01/shorts_v3/source"
IMG = f"{RAW}/imgs/main/novel/ep01"
meta = json.load(open(f"{W}/src/pexels_meta.json"))
CRED_IMG = {"img_b2_prep": ("U.S. Air Force (DVIDS) · Public domain", "https://commons.wikimedia.org/wiki/File:A_B-2_Spirit_stealth_bomber_prepares_to_take_off_during_Operation_Epic_Fury_(9573730).jpg", "Wikimedia Commons"),
            "img_spruance": ("U.S. Navy · NAVCENT Public Affairs · Public domain", "https://commons.wikimedia.org/wiki/File:USS_Spruance_launching_Tomahawk_during_Operation_Epic_Fury.jpg", "Wikimedia Commons")}
def murl(m): return f"{IMG}/platform_ko/{m[4:]}.jpg" if m.startswith("img:") else f"{V3}/{m}.mp4"
def mtag(m, z, inner_style=""):
    st = f"position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:{z};{inner_style}"
    if m.startswith("img:"): return f'<img data-media alt="" style="{st}" src="{murl(m)}">'
    return f'<video data-media autoplay muted loop playsinline preload="metadata" style="{st}" src="{murl(m)}"></video>'
def credit(ms):
    out = []
    for m in ms:
        if m.startswith("img:"): a, u, n = CRED_IMG[m[4:]]
        else: a, u, n = meta[m]["author"].strip() + " · Pexels License (free)", meta[m]["url"], "Pexels"
        out.append(f'{html.escape(a)} · <a href="{u}" target="_blank" rel="noopener">{n}</a>')
    return " / ".join(out)
SYNC = ("<script>var C=[].slice.call(document.querySelectorAll('.ck'));function show(t){var k=0;C.forEach(function(c,i){if(t>=+c.dataset.t0-0.15)k=i;});"
        "C.forEach(function(c,i){c.style.opacity=(i===k)?1:0;});}show(0);addEventListener('message',function(e){if(e.data&&e.data.t!=null)show(e.data.t);});"
        "C.forEach(function(c){var lo=620,hi=1460,h=c.offsetHeight;c.style.top=Math.max(lo,Math.min(hi-h,Math.round(lo+(hi-lo-h)*0.38)))+'px';});</script>")
def slide_doc(seg, s):
    if seg["kind"] == "cover": body = tpl.cover(s, "shorts")
    elif seg["kind"] == "end": body = tpl.end(s)
    else:
        cls = "cap serifcap" if seg["kind"] == "novel" else "cap"
        cks = "".join(f"<div class='abs panel ck' data-t0='{c['t0']}' style='top:620px;transition:opacity .3s'><div class='{cls}'>{c['text']}</div></div>" for c in seg["chunks"])
        body = tpl.base(seg, s) + cks + SYNC
    doc = tpl.page(body, s)
    # web fonts for viewers without local Noto CJK / Inter
    gf = {"ko": "Noto+Sans+KR:wght@700;800;900&family=Noto+Serif+KR:wght@700", "en": "Inter:wght@700;800;900", "jp": "Noto+Sans+JP:wght@700;800;900&family=Noto+Serif+JP:wght@700"}[S_KEY]
    doc = doc.replace("<style>", f"<link rel='stylesheet' href='https://fonts.googleapis.com/css2?family={gf}&display=swap'><style>", 1)
    doc = doc.replace("'Noto Sans CJK KR'", "'Noto Sans CJK KR','Noto Sans KR'").replace("'Noto Serif CJK KR'", "'Noto Serif CJK KR','Noto Serif KR'") \
             .replace("'Noto Sans CJK JP'", "'Noto Sans CJK JP','Noto Sans JP'").replace("'Noto Serif CJK JP'", "'Noto Serif CJK JP','Noto Serif JP'")
    if seg["media"]:
        bgm = seg["media"][0]
        doc = doc.replace("<body>", "<body><div style='position:absolute;inset:0;overflow:hidden;filter:brightness(.85) contrast(1.07) saturate(.9)'>" + mtag(bgm, -1) + "</div>", 1)
    return doc
def build(L):
    global S_KEY; S_KEY = L
    s = S[L]; T = json.load(open(f"{W}/timeline_{L}.json"))
    orig = open(f"{UP}/{SRC[L]}", encoding="utf-8").read()
    head = orig[:orig.index('<main class="stage slide"')]
    tail = orig[orig.rindex("</main>") + len("</main>"):]
    aud_dir = {"ko": "ko_v2", "en": "en_v2", "jp": "jp_v2"}[L]
    lab = {"ko": ("교체", "삭제", "내레이션 재생"), "en": ("Replace", "Delete", "Play narration"), "jp": ("差し替え", "削除", "ナレーション再生")}[L]
    out = []
    for i, seg in enumerate(T):
        a = f"{RAW}/audio/main/novel/ep01/{aud_dir}/" + os.path.basename(seg["audio"])
        blur = "" if seg["kind"] == "cover" else f'<div class="blur">{mtag(seg["media"][0], 0)}</div>'
        doc = html.escape(slide_doc(seg, s), quote=True)
        out.append(f'<main class="stage slide" data-i="{i}" data-lead="{seg["a_off"]}">\n<audio class="narration" id="narr-{i}" preload="none"><source src="{a}" type="audio/mpeg"></audio>\n'
                   f'<div class="fit mbox" data-mkey="shorts3_{i:02d}" data-w="1080" data-h="1920">{blur}<iframe class="ov" title="slide {i+1}" scrolling="no" width="1080" height="1920" srcdoc="{doc}"></iframe>'
                   f'<div class="imgtools" hidden><button type="button" class="btn-rep">{lab[0]}</button><button type="button" class="btn-del">{lab[1]}</button><input type="file" accept="image/*,video/*" hidden></div>'
                   f'<button class="narr-btn" type="button" data-target="narr-{i}" aria-label="{lab[2]}"><span class="narr-icon">▶</span></button></div>\n'
                   f'<p class="credit">{credit(seg["media"])}</p>\n</main>\n')
    # caption sync: forward narration time to the slide's iframe
    sync = ("<script>\n(function(){document.querySelectorAll('audio.narration').forEach(function(a){var st=a.closest('main.stage'),f=st.querySelector('iframe'),"
            "lead=+st.dataset.lead||0;function post(){try{f.contentWindow.postMessage({t:a.currentTime+lead},'*');}catch(e){}}"
            "a.addEventListener('timeupdate',post);a.addEventListener('seeked',post);a.addEventListener('ended',function(){});});})();\n</script>\n")
    head = head.replace("2160×3840", "2160×3840 · Shorts · Reels · TikTok")
    page = head + "".join(out) + sync + tail
    page = page.replace("HormuzMedia2026__ep01_shorts_", "HormuzMedia2026__ep01_shorts3_")
    os.makedirs(f"{W}/out/html", exist_ok=True)
    open(f"{W}/out/html/epic_fury_ep01_shorts_{L}.html", "w", encoding="utf-8").write(page)
    print(L, len(page))
for L in ["ko", "en", "jp"]: build(L)
