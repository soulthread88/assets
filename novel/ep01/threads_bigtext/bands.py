import sys, os, asyncio, base64, importlib, json
sys.path[:0] = ["/home/claude/th/build", "/home/claude/fix/scripts"]
import bigtext
from playwright.async_api import async_playwright
MOD = {"ko": "render_v2", "en": "render_en", "jp": "render_jp"}
VH = 1350; LIM = 0.99; CENTER = 0.45
def still(key, alt):
    f = f"stills/{key}{'_alt' if alt and os.path.exists(f'stills/{key}_alt.jpg') else ''}.jpg"
    return "data:image/jpeg;base64," + base64.b64encode(open(f, "rb").read()).decode()
async def main():
    os.makedirs("bands", exist_ok=True); info = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width": 1080, "height": VH}, device_scale_factor=2)
        for L, m in MOD.items():
            R = importlib.import_module(m); K = R.K; picks = K.PLATFORMS["threads"][2]
            for i, n in enumerate(picks, 1):
                page = R.PG[n]; h, _ = bigtext.fix_doc(R.page_html(page, "band", VH))
                img = f'<img alt="" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-1" src="{still(page["media"], page.get("alt"))}">'
                h = h.replace("</style>", ".row{padding:30px 34px 34px!important}.caption{line-height:1.25!important}.meta{margin-bottom:8px!important}.novel-heading .scene-tag{font-size:34px!important}.novel-heading h2{font-size:34px!important}.novel-heading{margin-bottom:18px!important}</style>", 1)
                h = h.replace('<section class="row" id="M">', '<section class="row" id="M">' + img, 1)
                await pg.set_content(h, wait_until="networkidle"); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(200)
                r = await pg.evaluate("""([H,lim,c])=>{const S=document.getElementById('S');const T=document.getElementById('T');let el=T.querySelector('p')||T;
                    let fs=parseFloat(getComputedStyle(el).fontSize);while(S.offsetHeight>H*lim&&fs>44){fs-=1;el.style.fontSize=fs+'px';}
                    S.style.top=Math.max(0,Math.round(H*c-S.offsetHeight/2))+'px';return [S.offsetTop,S.offsetHeight,fs];}""", [VH, LIM, CENTER])
                await pg.screenshot(path=f"bands/{L}_p{i}.png", omit_background=True); info[f"{L}_p{i}"] = r; print(L, i, n, "top,h,font", r, flush=True)
        await b.close()
    json.dump(info, open("bands/info.json", "w"))
asyncio.run(main())
