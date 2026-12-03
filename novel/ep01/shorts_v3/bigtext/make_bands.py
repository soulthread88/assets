import sys, os, re, base64, subprocess, asyncio
sys.path.insert(0, os.path.dirname(__file__)); import bigtext
from playwright.async_api import async_playwright
UP = "/mnt/user-data/uploads"; F = "/home/claude/fix"
SRC = {"ko": "2441f3e9-epic_fury_ep01_shorts_ko.html", "en": "edc7abe9-epic_fury_ep01_shorts_en.html", "jp": "c84c67ae-epic_fury_ep01_shorts_jp.html"}
os.makedirs(f"{F}/html", exist_ok=True); os.makedirs(f"{F}/bands", exist_ok=True); os.makedirs(f"{F}/stills", exist_ok=True)
def still(url):
    out = f"{F}/stills/" + re.sub(r"[^A-Za-z0-9_.]", "_", url.split("/")[-1]) + ".jpg"
    if not os.path.exists(out):
        subprocess.run(["ffmpeg", "-v", "error", "-y", *(["-ss", "2"] if url.endswith(".mp4") else []), "-i", url, "-frames:v", "1", "-vf", "scale=2160:-2", "-q:v", "3", out], check=True)
    return "data:image/jpeg;base64," + base64.b64encode(open(out, "rb").read()).decode()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=2)
        for L, fn in SRC.items():
            page = open(f"{UP}/{fn}", encoding="utf-8").read()
            new, counts = bigtext.fix_page(page); print(L, "edits per slide", counts)
            open(f"{F}/html/epic_fury_ep01_shorts_{L}.html", "w", encoding="utf-8").write(new)
            for i, d in enumerate(bigtext.docs(new)):
                if "id='S'" not in d: continue          # cover / end card stay as in the original video
                # row media → still frame (the band is laid over the original video)
                m = re.search(r'<(img|video) data-media[^>]*src="([^"]+)"', d)
                d = re.sub(r'<video data-media[^>]*src="[^"]+"></video>|<img data-media[^>]*src="[^"]+">',
                           f'<img alt="" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-1" src="{still(m.group(2))}">', d, count=1)
                await pg.set_content(d, wait_until="load"); await pg.evaluate("document.fonts.ready")
                await pg.evaluate("dispatchEvent(new Event('load'))"); await pg.wait_for_timeout(300)
                h = await pg.evaluate("[document.getElementById('S').offsetTop, document.getElementById('S').offsetHeight, parseFloat(getComputedStyle(document.getElementById('T')).fontSize)]")
                await pg.screenshot(path=f"{F}/bands/{L}_s{i}.png", omit_background=True)
                print(L, i, "top,h,caption px", h, flush=True)
        await b.close()
asyncio.run(main())
