import json
from strings import S
def ts(t): h=int(t//3600); m=int(t%3600//60); s=t%60; return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s-int(s))*1000)):03d}"
for L in ["ko","en","jp"]:
    T=json.load(open(f"/home/claude/work/timeline_{L}.json")); t=0; n=1; out=[]
    import re
    for seg in T:
        if seg["kind"]=="cover": txt=[(seg["a_off"], seg["dur"]-0.4, re.sub("<.*?>","",S[L]["cover_title"].replace("<br>"," ")))]
        elif seg["kind"]=="end": txt=[(seg["a_off"], seg["dur"]-0.5, re.sub("<.*?>","",S[L]["end_title"].replace("<br>"," ")))]
        else: txt=[(c["t0"],c["t1"],c["text"]) for c in seg["chunks"]]
        for a,b,x in txt: out.append(f"{n}\n{ts(t+a)} --> {ts(t+b)}\n{x}\n"); n+=1
        t+=seg["dur"]
    open(f"/home/claude/work/out/epic_fury_ep01_shorts_{L}.srt","w").write("\n".join(out)); print(L,n-1,round(t,2))
