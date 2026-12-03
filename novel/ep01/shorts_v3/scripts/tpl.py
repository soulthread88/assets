"""HTML for overlay layers, 1080x1920 CSS px (rendered at DPR 2 → 2160x3840).
Safe zone for Shorts/Reels/TikTok: text kept inside x 64–896, y 250–1460."""
SAFE = dict(l=64, r=184, t=250, b=460)
def css(s):
    return f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1920px;background:transparent;overflow:hidden;font-family:{s['font']},'Noto Sans CJK KR',sans-serif;color:#fff;
 -webkit-font-smoothing:antialiased;word-break:{s['brk']};line-break:strict;overflow-wrap:break-word}}
.abs{{position:absolute}}
.gtop{{left:0;top:0;width:1080px;height:640px;background:linear-gradient(180deg,rgba(2,9,20,.86) 0%,rgba(2,9,20,.55) 45%,rgba(2,9,20,0) 100%)}}
.gbot{{left:0;top:1260px;width:1080px;height:660px;background:linear-gradient(180deg,rgba(2,9,20,0),rgba(2,9,20,.72))}}
.hdr{{left:64px;top:252px;width:832px;display:flex;justify-content:space-between;align-items:flex-end;padding-bottom:14px;border-bottom:3px solid #f4bd3f}}
.brand{{color:#f4bd3f;font-weight:900;font-size:34px;letter-spacing:.01em;line-height:1.15;text-shadow:0 2px 8px #000}}
.ep{{font-size:26px;font-weight:700;color:#fff;opacity:.92;margin-top:6px;text-shadow:0 2px 6px #000}}
.cnt{{font-size:32px;font-weight:800;color:#fff;text-shadow:0 2px 6px #000;white-space:nowrap}}
.meta{{left:64px;top:392px;width:832px}}
.tag{{display:inline-block;background:#d92d3a;color:#fff;font-weight:900;font-size:30px;letter-spacing:.03em;padding:8px 18px;border-radius:6px}}
.loc{{margin-top:14px;color:#f4bd3f;font-weight:800;font-size:34px;line-height:1.3;text-shadow:0 2px 8px #000,0 0 2px #000}}
.h2{{margin-top:8px;font-family:{s['serif']},serif;font-style:italic;font-weight:700;font-size:34px;color:#fff;text-shadow:0 2px 6px #000}}
.panel{{left:64px;width:832px;background:rgba(3,10,24,.70);border-left:9px solid #f4bd3f;border-radius:16px;padding:40px 42px 42px 40px;box-shadow:0 18px 60px rgba(0,0,0,.45)}}
.cap{{font-size:64px;font-weight:700;line-height:1.42;letter-spacing:-.005em;text-shadow:0 3px 6px #000,0 0 3px #000}}
.serifcap{{font-family:{s['serif']},serif;font-weight:700}}
em{{font-style:normal;color:#f4bd3f}}
.pills span{{display:inline-block;font-weight:900;font-size:32px;padding:8px 18px;margin:0 14px 14px 0;border-radius:6px;letter-spacing:.03em}}
.p1{{background:#d92d3a;color:#fff}} .p2{{border:3px solid #f4bd3f;color:#f4bd3f}}
.title{{font-weight:900;font-size:128px;line-height:1.1;letter-spacing:-.015em;text-shadow:0 6px 22px rgba(0,0,0,.85),0 0 4px #000}}
.sub{{margin-top:26px;color:#f4bd3f;font-weight:800;font-size:46px;line-height:1.25;text-shadow:0 3px 10px #000}}
.hook{{font-weight:800;font-size:44px;line-height:1.3;color:#fff;text-shadow:0 3px 10px #000}}
.bar{{margin-top:34px;width:300px;height:8px;background:#f4bd3f}}
.cta{{display:inline-block;margin-top:34px;background:#f4bd3f;color:#06152d;font-weight:900;font-size:40px;padding:18px 28px;border-radius:12px;line-height:1.25}}
.frame{{left:26px;top:26px;width:1028px;height:1868px;border:6px solid rgba(244,189,63,.9);border-radius:22px}}
"""
def page(body, s, bg=None):
    bgimg = f'<img src="{bg}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:brightness(.82) contrast(1.08) saturate(.9)">' if bg else ""
    return f"<!doctype html><html lang='{s['lang']}'><head><meta charset='utf-8'><style>{css(s)}</style></head><body>{bgimg}{body}</body></html>"

def base(seg, s):  # persistent layer of a story page
    if seg["kind"] == "novel":
        meta = f"<div class='tag' style='background:#06152d;border:3px solid #f4bd3f;color:#f4bd3f'>{s['novtag']}</div><div class='loc'>{seg['loc']}</div>" + (f"<div class='h2'>— {seg['h2']}</div>" if seg.get('h2') else "")
    else:
        meta = f"<div class='tag'>{s['tag']}</div><div class='loc'>{seg['loc']}</div>"
    return (f"<div class='abs gtop'></div><div class='abs gbot'></div>"
            f"<div class='abs hdr'><div><div class='brand'>{s['brand']}</div><div class='ep'>{s['ep']}</div></div><div class='cnt'>{seg['idx']} / {seg['total']}</div></div>"
            f"<div class='abs meta'>{meta}</div>")

def chunk(text, seg, s):  # caption panel, vertically centred in the safe band below the meta block
    cls = "cap serifcap" if seg["kind"] == "novel" else "cap"
    return (f"<div class='abs panel' id='P' style='top:620px'><div class='{cls}'>{text}</div></div>"
            "<script>var p=document.getElementById('P'),lo=620,hi=1460,h=p.offsetHeight;"
            "p.style.top=Math.max(lo,Math.min(hi-h,Math.round(lo+(hi-lo-h)*0.38)))+'px';</script>")

def cover(s, variant="shorts"):
    top = {"shorts": 880, "reels": 760, "tiktok": 880, "end": 880}[variant]
    extra = ""
    if variant == "reels": extra = "<div class='abs frame'></div>"
    hook = {"shorts": s["hook"], "reels": s["th_reels"], "tiktok": s["th_tiktok"]}[variant]
    hk = "<div class='abs' style='left:64px;top:300px;width:832px'><div class='hook' style='font-size:52px'>" + hook + "</div></div>" if variant == "tiktok" else \
         f"<div class='abs' style='left:64px;top:262px;width:832px'><div class='brand' style='font-size:38px'>{s['brand']}</div><div class='hook' style='margin-top:14px'>{hook}</div></div>"
    return (f"<div class='abs gtop'></div><div class='abs gbot' style='top:900px;height:1020px'></div>{extra}{hk}"
            f"<div class='abs' style='left:64px;top:{top}px;width:832px'><div class='pills'><span class='p1'>{s['pill1']}</span><span class='p2'>{s['pill2']}</span></div>"
            f"<div class='title'>{s['cover_title']}</div><div class='sub'>{s['cover_sub']}</div><div class='bar'></div></div>")

def end(s):
    return (f"<div class='abs gtop'></div><div class='abs gbot' style='top:700px;height:1220px'></div>"
            f"<div class='abs' style='left:64px;top:262px;width:832px'><div class='brand' style='font-size:38px'>{s['brand']}</div></div>"
            f"<div class='abs' style='left:64px;top:820px;width:832px'><div class='pills'><span class='p1'>FICTION</span><span class='p2'>EP 01</span></div>"
            f"<div class='title' style='font-size:120px'>{s['end_title']}</div><div class='sub'>{s['end_sub']}</div><div class='cta'>{s['cta']}</div></div>")
