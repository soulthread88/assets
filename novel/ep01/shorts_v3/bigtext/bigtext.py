"""+10pt (~+13px) type for the EP01 shorts band layout. Edits the slide CSS inside each iframe srcdoc."""
import re, html
REPL = [  # (old, new) — applied to the unescaped srcdoc
 (".header{height:99px", ".header{height:132px"),
 ("font-size:26px;line-height:1.2;font-weight:800;color:var(--gold)", "font-size:36px;line-height:1.15;font-weight:800;white-space:nowrap;color:var(--gold)"),
 (".logo .l1{font-weight:800;font-size:32px", ".logo .l1{white-space:nowrap;font-weight:800;font-size:32px"),
 (".logo .l2{font-weight:700;font-size:19px", ".logo .l2{white-space:nowrap;font-weight:700;font-size:27px"),
 (".datetime .date{font-size:21px", ".datetime .date{white-space:nowrap;font-size:30px"),
 (".datetime .part{font-size:19px", ".datetime .part{white-space:nowrap;font-size:30px"),
 (".headline{height:65px", ".headline{height:92px"),
 ("padding:3px 12px;font-size:19px;font-weight:800;white-space:nowrap}", "padding:4px 14px;font-size:32px;font-weight:800;white-space:nowrap}"),
 (".headline h1{margin:0;width:100%;font-size:28px", ".headline h1{margin:0;width:100%;padding-left:120px;overflow:hidden;text-overflow:ellipsis;font-size:38px"),
 ("padding:5px 14px;font-size:22px", "padding:6px 16px;font-size:35px"),
 (".meta-loc{color:var(--gold);font-size:20px", ".meta-loc{color:var(--gold);font-size:33px"),
 ("font-size:50px;font-weight:400;line-height:1.3", "font-size:63px;font-weight:700;line-height:1.3"),
 (".breaking{height:56px", ".breaking{height:84px"),
 ("padding:3px 12px;border-radius:4px;font-size:21px", "padding:4px 14px;border-radius:5px;font-size:34px"),
 (".breaking .items{color:#fff;font-weight:600;font-size:20px", ".breaking .items{color:#fff;font-weight:700;font-size:33px"),
 ("font-size:48px;line-height:1.5;font-weight:400", "font-size:61px;line-height:1.5;font-weight:700"),
 ("font-size:38px!important", "font-size:51px!important"),
 # cover / end card
 ("top:58px;display:flex;justify-content:space-between;color:var(--gold);font-weight:800;font-size:28px", "top:58px;display:flex;justify-content:space-between;color:var(--gold);font-weight:800;font-size:41px"),
 (".pills span{display:inline-block;font-weight:800;font-size:28px", ".pills span{display:inline-block;font-weight:800;font-size:41px"),
 ("h1{margin:.42em 0 0;font-weight:900;font-size:112px", "h1{margin:.42em 0 0;font-weight:900;font-size:125px"),
 (".sub{margin-top:.55em;color:var(--gold);font-weight:700;font-size:40px", ".sub{margin-top:.55em;color:var(--gold);font-weight:700;font-size:53px"),
 # allow the taller band before auto-shrink kicks in; keep it on screen
 ("while(S.offsetHeight&gt;H*0.78&amp;&amp;fs&gt;30)", "while(S.offsetHeight&gt;H*0.86&amp;&amp;fs&gt;44)"),
 ("while(S.offsetHeight>H*0.78&&fs>30)", "while(S.offsetHeight>H*0.86&&fs>44)"),
 ("S.style.top=Math.round(H*0.41-S.offsetHeight/2)+'px'", "S.style.top=Math.max(0,Math.round(H*0.41-S.offsetHeight/2))+'px'"),
]
SRC_RE = re.compile(r'srcdoc="([^"]*)"')
def fix_doc(doc):
    n = 0
    for a, b in REPL:
        if a in doc: doc = doc.replace(a, b); n += 1
    return doc, n
def fix_page(page):
    counts = []
    def sub(m):
        d, n = fix_doc(html.unescape(m.group(1))); counts.append(n)
        return 'srcdoc="' + html.escape(d, quote=True) + '"'
    return SRC_RE.sub(sub, page), counts
def docs(page): return [html.unescape(m.group(1)) for m in SRC_RE.finditer(page)]
