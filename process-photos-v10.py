#!/usr/bin/env python3
"""v10: batch4 31張(8983/8984已在v9不重複)全上站，舊133改名-v10。直接傳圖為IMG_8970/8971檢視截圖，與雲端同圖不重複。"""
from PIL import Image, ImageDraw, ImageFont
import json, os, shutil, random, re, base64
ROOT=os.path.dirname(os.path.abspath(__file__))
BATCH=os.path.expanduser("~/workspace/shiba-location-android/docs/mushroom-templates/cloud-20261215-batch4")
font=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",20)
font_s=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",16)
NEW=[
 ("IMG_8961.PNG","大水蘑菇",False,70,46,"scene-b4-water"),
 ("IMG_8963.PNG","大水蘑菇",False,70,46,"scene-b4-water"),
 ("IMG_8964.PNG","大紫蘑菇",False,55,31,"scene-b4-purple"),
 ("IMG_8965.PNG","大紫蘑菇",True,55,31.5,"scene-b4-purple"),
 ("IMG_8968.PNG","一般冰藍蘑菇",True,71,20,"scene-b4-iceblue-a"),
 ("IMG_8969.PNG","一般冰藍蘑菇",False,71,20,"scene-b4-iceblue-a"),
 ("IMG_8970.PNG","一般冰藍蘑菇",False,72,76,"scene-b4-iceblue-b"),
 ("IMG_8971.PNG","一般冰藍蘑菇",True,72,76,"scene-b4-iceblue-b"),
 ("IMG_8972.PNG","一般水蘑菇",True,24,49,"scene-b4-nwater"),
 ("IMG_8973.PNG","一般水蘑菇",False,24,49,"scene-b4-nwater"),
 ("IMG_8974.PNG","一般粉紅蘑菇",False,43,57.5,"scene-b4-pink-a"),
 ("IMG_8975.PNG","一般粉紅蘑菇",False,24,81.5,"scene-b4-pink-b"),
 ("IMG_8976.PNG","大藍蘑菇",True,46,68,"scene-b4-blue-a"),
 ("IMG_8977.PNG","大藍蘑菇",False,76,50,"scene-b4-blue-a"),
 ("IMG_8978.PNG","一般紅蘑菇",False,12,48,"scene-b4-red"),
 ("IMG_8979.PNG","一般紅蘑菇",True,12,48,"scene-b4-red"),
 ("IMG_8980.PNG","大藍蘑菇",True,58,39,"scene-b4-blue-b"),
 ("IMG_8985.PNG","大水晶蘑菇",False,55,46,"scene-b4-crystal"),
 ("IMG_8986.PNG","大水晶蘑菇",True,42,49,"scene-b4-crystal"),
 ("IMG_8987.PNG","大水晶蘑菇",False,57,23,"scene-b4-crystal"),
 ("IMG_8988.PNG","大水晶蘑菇",False,82,61,"scene-b4-crystal"),
 ("IMG_8989.PNG","大水晶蘑菇",True,78,63,"scene-b4-crystal"),
 ("IMG_8990.PNG","巨大活動蘑菇",False,50,50,"scene-b4-giant"),
 ("IMG_8991.PNG","巨大活動蘑菇",True,50,50,"scene-b4-giant"),
 ("IMG_8992.PNG","巨大活動蘑菇",False,14,39,"scene-b4-giant"),
 ("IMG_8993.PNG","巨大活動蘑菇",False,65,26,"scene-b4-giant"),
 ("IMG_8994.PNG","巨大活動蘑菇",True,65,20,"scene-b4-giant"),
 ("IMG_8995.PNG","大藍蘑菇",False,22,47,"scene-b4-blue-c"),
 ("IMG_8996.PNG","大藍蘑菇",True,25,50,"scene-b4-blue-c"),
 ("IMG_8997.PNG","一般水晶蘑菇",False,58,79,"scene-b4-ncrystal"),
 ("IMG_8998.PNG","一般水晶蘑菇",True,65,80,"scene-b4-ncrystal"),
]
DISTRACTORS={
 "大水蘑菇":["一般水蘑菇","大冰藍蘑菇","一般冰藍蘑菇","大藍蘑菇"],
 "大紫蘑菇":["一般紫蘑菇","小紫蘑菇","大粉紅蘑菇","大毒蘑菇"],
 "一般冰藍蘑菇":["大冰藍蘑菇","小冰藍蘑菇","一般藍蘑菇","一般水蘑菇"],
 "一般水蘑菇":["大水蘑菇","一般冰藍蘑菇","一般藍蘑菇","大水晶蘑菇"],
 "一般粉紅蘑菇":["大粉紅蘑菇","小粉紅蘑菇","一般活動蘑菇","一般紫蘑菇"],
 "大藍蘑菇":["一般藍蘑菇","小藍蘑菇","大冰藍蘑菇","大水蘑菇"],
 "一般紅蘑菇":["大紅蘑菇","小紅蘑菇","一般火蘑菇","一般粉紅蘑菇"],
 "大水晶蘑菇":["一般水晶蘑菇","大冰藍蘑菇","一般冰藍蘑菇","大毒蘑菇"],
 "巨大活動蘑菇":["一般活動蘑菇","大白蘑菇","一般白蘑菇","大粉紅蘑菇"],
 "一般水晶蘑菇":["大水晶蘑菇","一般冰藍蘑菇","大冰藍蘑菇","一般水蘑菇"],
}
def candidates(n,species):
 pool=DISTRACTORS[species]; cand=[pool[(n+i)%len(pool)] for i in range(3)]+[species]
 random.Random(n*7919).shuffle(cand); return cand
def mask_dark_labels(crop):
 w,h=crop.size; px=crop.load(); rows=[]
 for y in range(h):
  xs=[x for x in range(w) if px[x,y][0]<60 and px[x,y][1]<65 and px[x,y][2]<70]
  rows.append((len(xs),min(xs) if xs else 0,max(xs) if xs else 0))
 dr=ImageDraw.Draw(crop); y=0
 while y<h:
  if rows[y][0]>w*0.15:
   y1=y
   while y<h and rows[y][0]>w*0.08: y+=1
   y2=y
   if y2-y1>25:
    x1=min(r[1] for r in rows[y1:y2]); x2=max(r[2] for r in rows[y1:y2])
    if x2-x1>w*0.22:
     box=[max(x1-4,0),max(y1-3,0),min(x2+4,w),min(y2+3,h)]
     dr.rounded_rectangle(box,radius=10,fill=(22,50,79))
     txt="種類標籤已遮住"; tw=dr.textlength(txt,font=font)
     if box[2]-box[0]>tw+12 and box[3]-box[1]>26:
      dr.text(((box[0]+box[2]-tw)/2,(box[1]+box[3])/2-11),txt,font=font,fill=(255,255,255))
  else: y+=1
 return crop
def process(pid,path,cxp,cyp,species):
 im=Image.open(path).convert("RGB"); W,H=im.size; scale=W/1080
 if species.startswith("小"): cw,ch,d=500,575,22
 elif species.startswith("大") or species.startswith("巨大"): cw,ch,d=760,875,32
 else: cw,ch,d=640,735,27
 cw,ch=int(cw*scale),int(ch*scale)
 cx,cy=cxp/100*W,cyp/100*H
 left=int(min(max(cx-cw/2,0),W-cw)); top=int(min(max(cy-ch*0.45,0),H-ch))
 crop=mask_dark_labels(im.crop((left,top,left+cw,top+ch))).resize((660,760))
 crop.save(os.path.join(ROOT,"photos",pid+"-v10.jpg"),quality=88)
 return {"x":round((cx-left)/cw*100,1),"y":round((cy-top)/ch*100,1),"d":d}
out={}
old=json.load(open(os.path.join(ROOT,"photo-coords-v9.json")))
for pid in sorted(old):
 shutil.copyfile(os.path.join(ROOT,"photos",pid+"-v9.jpg"),os.path.join(ROOT,"photos",pid+"-v10.jpg"))
 out[pid]={k:old[pid][k] for k in ("x","y","d")}
for i,(fn,species,labeled,cx,cy,scene) in enumerate(NEW):
 pid=f"photo-{134+i:03d}"
 out[pid]=process(pid,os.path.join(BATCH,fn),cx,cy,species)
 out[pid].update({"file":fn,"species":species,"labelConfirmed":labeled,"scene":scene,"candidates":candidates(134+i,species)})
json.dump(out,open(os.path.join(ROOT,"photo-coords-v10.json"),"w"),ensure_ascii=False,indent=1)
html=open(os.path.join(ROOT,"index.html")).read()
html=html.replace("-v9.jpg","-v10.jpg").replace("檔名加 -v9 破除快取","檔名加 -v10 破除快取")
if "photo-134" not in html:
 entries=""
 for i,(fn,species,labeled,cx,cy,scene) in enumerate(NEW):
  pid=f"photo-{134+i:03d}"; c=out[pid]
  cand=",".join(json.dumps(s,ensure_ascii=False) for s in c["candidates"])
  entries+=f'{{id:"{pid}",src:"photos/{pid}-v10.jpg",scene:"{scene}",x:{c["x"]},y:{c["y"]},d:{c["d"]},candidates:[{cand}]}},\n'
 html=re.sub(r'(\{id:"photo-133"[^\n]*)(\n)',r'\1\2'+entries,html,count=1)
open(os.path.join(ROOT,"index.html"),"w").write(html)
print("total",len(out))
ids=[f"photo-{134+i:03d}" for i in range(len(NEW))]
for page in range((len(ids)+11)//12):
 batch=ids[page*12:(page+1)*12]
 mont=Image.new("RGB",(4*330,3*406),"white"); md=ImageDraw.Draw(mont)
 for i,pid in enumerate(batch):
  im=Image.open(os.path.join(ROOT,"photos",pid+"-v10.jpg")).resize((330,380))
  c=out[pid]; cx,cy,r=c["x"]/100*330,c["y"]/100*380,c["d"]/100*330/2
  dr=ImageDraw.Draw(im); dr.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(255,59,48),width=5); dr.ellipse([cx-3,cy-3,cx+3,cy+3],fill=(255,59,48))
  ox,oy=(i%4)*330,(i//4)*406; mont.paste(im,(ox,oy+26))
  md.text((ox+8,oy+5),f"{pid} {c['species']} {'標籤' if c['labelConfirmed'] else '推測'} {c['file']}",fill=(0,0,0),font=font_s)
 mont.save(os.path.join(ROOT,f"verify-circles-v10-{page+1}.jpg"),quality=88)
 print("montage",page+1)
# single-file txt with embedded photos
html=open(os.path.join(ROOT,"index.html")).read()
def repl(m):
 p=os.path.join(ROOT,m.group(1))
 im=Image.open(p); im.thumbnail((360,420)); import io; buf=io.BytesIO(); im.save(buf,'JPEG',quality=72)
 return 'src:"data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode()+'"'
single=re.sub(r'src:"(photos/photo-\d+-v10\.jpg)"',repl,html)
open(os.path.expanduser("~/workspace/your_files/蘑菇標注網站-v10.txt"),"w").write(single)
print("single",len(single))
