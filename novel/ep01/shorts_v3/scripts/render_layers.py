import json, sys, os, asyncio
sys.path.insert(0, os.path.dirname(__file__))
from strings import S; import tpl
from playwright.async_api import async_playwright
W = "/home/claude/work"
import base64
BG = "data:image/jpeg;base64," + base64.b64encode(open(W + "/src/cover_bg.jpg","rb").read()).decode()
async def main(langs):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=2)
        async def shot(html, out, transparent=True):
            await pg.set_content(html, wait_until="load"); await pg.evaluate("document.fonts.ready")
            await pg.screenshot(path=out, omit_background=transparent, type="png" if transparent else "jpeg", **({} if transparent else {"quality": 92}))
        for L in langs:
            s = S[L]; d = f"{W}/layers/{L}"; os.makedirs(d, exist_ok=True)
            T = json.load(open(f"{W}/timeline_{L}.json"))
            for i, seg in enumerate(T):
                if seg["kind"] == "cover": await shot(tpl.page(tpl.cover(s, "shorts"), s), f"{d}/s{i:02d}_base.png")
                elif seg["kind"] == "end": await shot(tpl.page(tpl.end(s), s), f"{d}/s{i:02d}_base.png")
                else:
                    await shot(tpl.page(tpl.base(seg, s), s), f"{d}/s{i:02d}_base.png")
                    for j, c in enumerate(seg["chunks"]):
                        await shot(tpl.page(tpl.chunk(c["text"], seg, s), s), f"{d}/s{i:02d}_c{j}.png")
            # platform thumbnails with the real photo baked in
            for v in ["reels", "tiktok"]:
                await shot(tpl.page(tpl.cover(s, v), s, bg=BG), f"{W}/out/epic_fury_ep01_{v}_{L}_thumb.jpg", transparent=False)
            print(L, "layers done", flush=True)
        await b.close()
asyncio.run(main(sys.argv[1:] or ["ko", "en", "jp"]))
