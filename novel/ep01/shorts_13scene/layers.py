import json, sys, os, asyncio, base64
sys.path.insert(0, "/home/claude/work/scripts"); from strings import S as STR
from playwright.async_api import async_playwright
HDR = {"ko": ("전쟁소설", "장대한 분노", "2026. 2. 28."), "en": ("MILITARY THRILLER", "EPIC FURY", "02/28/2026"), "jp": ("仮想戦記", "EPIC FURY", "2026.02.28.")}
TAG = {"ko": ("실전 상황", "소설"), "en": ("SITUATION REPORT", "NOVEL"), "jp": ("戦況", "小説")}
FONT = {"ko": ("'Noto Sans CJK KR'", "'Noto Serif CJK KR'", "keep-all"), "en": ("'Inter'", "'Noto Serif CJK JP'", "normal"), "jp": ("'Noto Sans CJK JP'", "'Noto Serif CJK JP'", "normal")}
SUB = "data:image/png;base64," + base64.b64encode(open("/mnt/user-data/uploads/b7968310-image.png", "rb").read()).decode()
def css(L):
    sans, serif, brk = FONT[L]
    return f"""*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1920px;background:transparent;overflow:hidden;font-family:{sans},sans-serif;color:#fff;word-break:{brk};line-break:strict;overflow-wrap:break-word;-webkit-font-smoothing:antialiased}}
.a{{position:absolute}}
.gt{{left:0;top:0;width:1080px;height:760px;background:linear-gradient(180deg,rgba(2,9,20,.9) 0%,rgba(2,9,20,.6) 50%,rgba(2,9,20,0) 100%)}}
.gb{{left:0;top:1180px;width:1080px;height:740px;background:linear-gradient(180deg,rgba(2,9,20,0),rgba(2,9,20,.75))}}
.hdr{{left:64px;top:252px;width:832px;display:flex;justify-content:space-between;align-items:flex-end;padding-bottom:14px;border-bottom:3px solid #f4bd3f}}
.tg{{color:#f4bd3f;font-weight:900;font-size:30px;letter-spacing:.04em}} .lg{{font-weight:900;font-size:44px;line-height:1.1;text-shadow:0 2px 8px #000}}
.mt{{color:#f4bd3f;font-weight:800;font-size:30px;white-space:nowrap;text-shadow:0 2px 6px #000}}
.top{{left:64px;top:380px;width:832px;text-align:center}}
.pill{{display:inline-block;font-weight:900;font-size:30px;padding:6px 18px;border-radius:6px;background:#d92d3a;color:#fff;letter-spacing:.04em}}
.pill.nv{{background:#06152d;border:3px solid #f4bd3f;color:#f4bd3f}}
.loc{{margin-top:16px;color:#f4bd3f;font-weight:800;font-size:40px;line-height:1.25;text-shadow:0 2px 8px #000,0 0 2px #000}}
.hd{{margin-top:12px;font-weight:900;font-size:80px;line-height:1.15;text-shadow:0 4px 14px rgba(0,0,0,.85),0 0 3px #000}}
.pn{{left:64px;width:832px;background:rgba(3,10,24,.66);border-top:6px solid #f4bd3f;border-radius:16px;padding:36px 36px 40px;text-align:center;box-shadow:0 18px 60px rgba(0,0,0,.45)}}
.tx{{font-size:77px;font-weight:700;line-height:1.38;text-shadow:0 3px 6px #000,0 0 3px #000}}
.tx.sf{{font-family:{serif},serif}}
"""
def page(L, body): return f"<!doctype html><html><head><meta charset='utf-8'><style>{css(L)}</style></head><body>{body}</body></html>"
def base(L, s):
    t, lg, dt = HDR[L]; pill = f"<span class='pill{' nv' if s['novel'] else ''}'>FICTION · {TAG[L][1 if s['novel'] else 0]}</span>"
    return page(L, f"<div class='a gt'></div><div class='a gb'></div><div class='a hdr'><div><div class='tg'>{t}</div><div class='lg'>{lg}</div></div><div class='mt'>{dt}&nbsp;&nbsp;{s['n']}/13</div></div>"
                   f"<div class='a top' id='T'>{pill}<div class='loc'>{s['loc']}</div><div class='hd'>{s['h']}</div></div>")
def chunk(L, s, text, top_end):
    return page(L, f"<div class='a pn' id='P'><div class='tx{' sf' if s['novel'] else ''}'>{text}</div></div>"
        f"<script>var p=document.getElementById('P'),lo={top_end+30},hi=1460,h=p.offsetHeight;p.style.top=Math.max(lo,Math.round(lo+(hi-lo-h)/2))+'px';"
        f"var t=p.firstChild,fs=77;while(p.offsetTop+p.offsetHeight>1470&&fs>58){{fs--;t.style.fontSize=fs+'px';h=p.offsetHeight;p.style.top=Math.max(lo,Math.round(lo+(hi-lo-h)/2))+'px';}}</script>")
def end(L):
    s = STR[L]
    return page(L, f"<div class='a gt'></div><div class='a gb' style='top:700px;height:1220px'></div>"
        f"<div class='a hdr'><div><div class='tg'>{HDR[L][0]}</div><div class='lg'>{HDR[L][1]}</div></div><div class='mt'>{HDR[L][2]}</div></div>"
        f"<div class='a' style='left:64px;top:470px;width:832px;text-align:center'><img src='{SUB}' style='width:640px'></div>"
        f"<div class='a' style='left:64px;top:820px;width:832px;text-align:center'><div class='hd' style='font-size:110px'>{s['end_title']}</div>"
        f"<div class='loc' style='margin-top:26px;font-size:46px'>{s['end_sub']}</div></div>"
        "<style>em{font-style:normal;color:#f4bd3f}</style>")
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=2)
        for L in ["ko", "en", "jp"]:
            d = f"layers/{L}"; os.makedirs(d, exist_ok=True); T = json.load(open(f"tl_{L}.json")); info = []
            for i, s in enumerate(T, 1):
                await pg.set_content(base(L, s)); await pg.evaluate("document.fonts.ready")
                te = await pg.evaluate("(()=>{var t=document.getElementById('T');return t.offsetTop+t.offsetHeight})()")
                await pg.screenshot(path=f"{d}/s{i:02d}_base.png", omit_background=True)
                for j, c in enumerate(s["chunks"]):
                    await pg.set_content(chunk(L, s, c["text"], te)); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(50)
                    r = await pg.evaluate("(()=>{var p=document.getElementById('P');return [p.offsetTop,p.offsetHeight,parseFloat(getComputedStyle(p.firstChild).fontSize)]})()")
                    info.append((i, j, te, r))
                    await pg.screenshot(path=f"{d}/s{i:02d}_c{j}.png", omit_background=True)
            await pg.set_content(end(L)); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(200)
            await pg.screenshot(path=f"{d}/end.png", omit_background=True)
            print(L, "min font", min(x[3][2] for x in info), "max bottom", max(x[3][0] + x[3][1] for x in info), flush=True)
        await b.close()
asyncio.run(main())
