import os,json,urllib.request,urllib.parse,sys,time
K={l.split('=',1)[0]:l.split('=',1)[1].strip() for l in open('/home/claude/.secrets/keys.env') if '=' in l}
def get(url,headers={}):
    r=urllib.request.Request(url,headers={'User-Agent':'KIND-IssueLens/1.0',**headers})
    return json.load(urllib.request.urlopen(r,timeout=30))
out=[]
PHOTO_Q=sys.argv[1].split('|') if len(sys.argv)>1 else []
for q in PHOTO_Q:
    d=get('https://api.pexels.com/v1/search?'+urllib.parse.urlencode({'query':q,'per_page':15,'orientation':'landscape'}),{'Authorization':K['PEXELS_KEY']})
    for p in d.get('photos',[]):
        if p['width']>=3840:
            out.append(dict(kind='photo',site='Pexels',q=q,id=p['id'],w=p['width'],h=p['height'],avg=p.get('avg_color'),url=p['url'],src=p['src']['original'],author=p['photographer'],alt=p.get('alt','')))
    d=get('https://api.pexels.com/videos/search?'+urllib.parse.urlencode({'query':q,'per_page':10}),{'Authorization':K['PEXELS_KEY']})
    for v in d.get('videos',[]):
        f=[x for x in v['video_files'] if (x.get('width') or 0)>=3840]
        if f:
            f=sorted(f,key=lambda x:x['width'])[0]
            out.append(dict(kind='video',site='Pexels Video',q=q,id=v['id'],w=f['width'],h=f['height'],dur=v['duration'],url=v['url'],src=f['link'],author=v['user']['name'],alt=''))
    try:
        d=get('https://pixabay.com/api/?'+urllib.parse.urlencode({'key':K['PIXABAY_KEY'],'q':q,'per_page':20,'min_width':3840,'image_type':'photo','safesearch':'true'}))
        for p in d.get('hits',[]):
            out.append(dict(kind='photo',site='Pixabay',q=q,id=p['id'],w=p['imageWidth'],h=p['imageHeight'],url=p['pageURL'],src=p.get('largeImageURL'),author=p['user'],alt=p.get('tags','')))
    except Exception as e: print('pixabay err',q,e)
    time.sleep(0.3)
json.dump(out,open('/home/claude/ep14/assets/candidates.json','w'),ensure_ascii=False,indent=1)
import collections
print(len(out),collections.Counter((o['kind'],o['site']) for o in out))
