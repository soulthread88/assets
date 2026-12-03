import json, os, asyncio, base64, sys
sys.path.insert(0, "/home/claude/work/scripts")
from playwright.async_api import async_playwright
HDR = {"ko": ("전쟁소설", "장대한 분노", "2026. 2. 28."), "en": ("WAR NOVEL", "EPIC FURY", "02/28/2026"), "jp": ("戦争小説", "EPIC FURY", "2026.02.28.")}
TAG = {"ko": ("실전 상황", "소설"), "en": ("SITUATION REPORT", "NOVEL"), "jp": ("戦況", "小説")}
SUBT = {"ko": "성벽이 무너지는 날", "en": "The Day the Walls Came Down", "jp": "城壁が崩れる日"}
FONT = {"ko": ("'Noto Sans CJK KR'", "'Noto Serif CJK KR'", "keep-all"), "en": ("'Inter'", "'Noto Serif CJK JP'", "normal"), "jp": ("'Noto Sans CJK JP'", "'Noto Serif CJK JP'", "normal")}
def css(L):
    sans, serif, brk = FONT[L]
    return f"""*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1350px;background:transparent;overflow:hidden;font-family:{sans},sans-serif;color:#fff;word-break:{brk};line-break:strict;overflow-wrap:break-word;-webkit-font-smoothing:antialiased}}
.a{{position:absolute}}
.gt{{left:0;top:0;width:1080px;height:560px;background:linear-gradient(180deg,rgba(2,9,20,.9) 0%,rgba(2,9,20,.6) 55%,rgba(2,9,20,0) 100%)}}
.gb{{left:0;top:900px;width:1080px;height:450px;background:linear-gradient(180deg,rgba(2,9,20,0),rgba(2,9,20,.7))}}
.hdr{{left:64px;top:52px;width:952px;display:flex;justify-content:space-between;align-items:flex-end;padding-bottom:14px;border-bottom:3px solid #f4bd3f}}
.tg{{color:#f4bd3f;font-weight:900;font-size:30px;letter-spacing:.04em}} .lg{{font-weight:900;font-size:44px;line-height:1.1;text-shadow:0 2px 8px #000}}
.mt{{color:#f4bd3f;font-weight:800;font-size:30px;white-space:nowrap;text-shadow:0 2px 6px #000}}
.top{{left:64px;top:176px;width:952px;text-align:center}}
.pill{{display:inline-block;font-weight:900;font-size:30px;padding:6px 18px;border-radius:6px;background:#d92d3a;color:#fff;letter-spacing:.04em}}
.pill.nv{{background:#06152d;border:3px solid #f4bd3f;color:#f4bd3f}}
.loc{{margin-top:14px;color:#f4bd3f;font-weight:800;font-size:40px;line-height:1.25;text-shadow:0 2px 8px #000,0 0 2px #000}}
.hd{{margin-top:10px;font-weight:900;font-size:80px;line-height:1.15;text-shadow:0 4px 14px rgba(0,0,0,.85),0 0 3px #000}}
.pn{{left:64px;width:952px;background:rgba(3,10,24,.66);border-top:6px solid #f4bd3f;border-radius:16px;padding:36px 40px 40px;text-align:center;box-shadow:0 18px 60px rgba(0,0,0,.45)}}
.tx{{font-size:77px;font-weight:700;line-height:1.38;text-shadow:0 3px 6px #000,0 0 3px #000}}
.tx.sf{{font-family:{serif},serif}}"""
def page(L, body): return f"<!doctype html><html><head><meta charset='utf-8'><style>{css(L)}</style></head><body>{body}</body></html>"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
        for L in ["ko", "en", "jp"]:
            T = json.load(open(f"tl_{L}.json")); d = f"layers/{L}"; os.makedirs(d, exist_ok=True); last_h = SUBT[L]; mins = []
            for s in T["pages"]:
                h = s["h"] or (last_h if s["novel"] else SUBT[L]); last_h = h if s["novel"] else last_h
                pill = f"<span class='pill{' nv' if s['novel'] else ''}'>FICTION · {TAG[L][1 if s['novel'] else 0]}</span>"
                t, lg, dt = HDR[L]
                await pg.set_content(page(L, f"<div class='a gt'></div><div class='a gb'></div><div class='a hdr'><div><div class='tg'>{t}</div><div class='lg'>{lg}</div></div><div class='mt'>{dt}&nbsp;&nbsp;{s['n']}/{s['total']}</div></div>"
                                          f"<div class='a top' id='T'>{pill}<div class='loc'>{s['loc']}</div><div class='hd'>{h}</div></div>"))
                await pg.evaluate("document.fonts.ready"); await pg.screenshot(path=f"{d}/p{s['n']}_base.png", omit_background=True)
                te = await pg.evaluate("(()=>{var t=document.getElementById('T');return t.offsetTop+t.offsetHeight})()")
                for j, c in enumerate(s["chunks"]):
                    await pg.set_content(page(L, f"<div class='a pn' id='P'><div class='tx{' sf' if s['novel'] else ''}'>{c['text']}</div></div>"
                        f"<script>var p=document.getElementById('P'),t=p.firstChild,lo={te+30},hi=1300,fs=77;function pos(){{var h=p.offsetHeight;p.style.top=Math.max(lo,Math.round(lo+(hi-lo-h)/2))+'px';}}pos();"
                        f"while(p.offsetTop+p.offsetHeight>1310&&fs>58){{fs--;t.style.fontSize=fs+'px';pos();}}</script>"))
                    await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(30)
                    mins.append(await pg.evaluate("parseFloat(getComputedStyle(document.getElementById('P').firstChild).fontSize)"))
                    await pg.screenshot(path=f"{d}/p{s['n']}_c{j}.png", omit_background=True)
            print(L, "min font", min(mins), flush=True)
        await b.close()
asyncio.run(main())
