#!/usr/bin/env python3
"""v15: 00:43-00:50批次8張全上站，舊175改名-v15"""
from PIL import Image, ImageDraw, ImageFont
import json, os, shutil, random, re, base64
ROOT=os.path.dirname(os.path.abspath(__file__))
BATCH=os.path.expanduser("~/workspace/user/files")
font=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",20)
font_s=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",16)
NEW=[
 ("A21F2110-A215-4CA8-98C9-A0F5402AFD9E-photo-D6F27122-7A28-444F-87BE-AC1D8F6476A3.jpg","一般活動蘑菇",False,65,44.5,"scene-b9-river"),
 ("AF0E23D7-6350-4D17-96C0-71F1C31D0640-photo-FCAFF4EC-59FD-4C58-B21F-668CB14BB1BE.jpg","大水晶蘑菇",False,18,38,"scene-b9-crystal"),
 ("1EAE0AEA-A897-4236-A912-AC2C837D3CDB-photo-AFE64C95-916E-4508-A922-70FECBD836E3.jpg","大水晶蘑菇",False,84,57,"scene-b9-crystal"),
 ("9814664E-E875-4472-9B94-F0BF4092A468-photo-9EE2AACB-A69C-4C80-B280-5101D22FAB95.jpg","大電蘑菇",False,55,45,"scene-b9-electric"),
 ("2112757E-54E6-4E14-8253-F8A6E6F14659-photo-EF9EA9E6-5B87-44AF-8C0C-D39B6A519475.jpg","大水晶蘑菇",False,10,64,"scene-b9-crystal2"),
 ("A0D50A14-F119-4DF6-8D26-93248BD1F031-photo-DD545164-655B-4E92-8837-FA706230707A.jpg","大電蘑菇",False,70,60,"scene-b9-electric2"),
 ("FADB700B-459D-43C2-9AB4-B1B9442B4FD5-photo-9BDBB967-4518-4E4B-B2C5-01CCBC8C076B.jpg","一般水蘑菇",False,77,30,"scene-b9-water"),
 ("A27B7E2C-F70D-4B6F-B357-62BEA7FD03D0-photo-C67E019C-D733-4BFD-BEE1-AC1F455FAC79.jpg","一般水蘑菇",True,77,30,"scene-b9-water"),
]
DISTRACTORS={"一般活動蘑菇":["巨大活動蘑菇","大白蘑菇","一般白蘑菇","大粉紅蘑菇"],"大水晶蘑菇":["一般水晶蘑菇","大冰藍蘑菇","一般冰藍蘑菇","大毒蘑菇"],"大電蘑菇":["一般電蘑菇","大黃蘑菇","一般黃蘑菇","小黃蘑菇"],"一般水蘑菇":["大水蘑菇","一般冰藍蘑菇","一般藍蘑菇","大水晶蘑菇"]}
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
 crop.save(os.path.join(ROOT,"photos",pid+"-v15.jpg"),quality=88)
 return {"x":round((cx-left)/cw*100,1),"y":round((cy-top)/ch*100,1),"d":d}
out={}
old=json.load(open(os.path.join(ROOT,"photo-coords-v14.json")))
for pid in sorted(old):
 shutil.copyfile(os.path.join(ROOT,"photos",pid+"-v14.jpg"),os.path.join(ROOT,"photos",pid+"-v15.jpg"))
 out[pid]={k:old[pid][k] for k in ("x","y","d")}
for i,(fn,species,labeled,cx,cy,scene) in enumerate(NEW):
 pid=f"photo-{176+i:03d}"
 out[pid]=process(pid,os.path.join(BATCH,fn),cx,cy,species)
 out[pid].update({"file":fn,"species":species,"labelConfirmed":labeled,"scene":scene,"candidates":candidates(176+i,species)})
json.dump(out,open(os.path.join(ROOT,"photo-coords-v15.json"),"w"),ensure_ascii=False,indent=1)
html=open(os.path.join(ROOT,"index.html")).read()
html=html.replace("-v14.jpg","-v15.jpg").replace("檔名加 -v14 破除快取","檔名加 -v15 破除快取")
if "photo-176" not in html:
 entries=""
 for i,(fn,species,labeled,cx,cy,scene) in enumerate(NEW):
  pid=f"photo-{176+i:03d}"; c=out[pid]
  cand=",".join(json.dumps(s,ensure_ascii=False) for s in c["candidates"])
  entries+=f'{{id:"{pid}",src:"photos/{pid}-v15.jpg",scene:"{scene}",x:{c["x"]},y:{c["y"]},d:{c["d"]},candidates:[{cand}]}},\n'
 html=re.sub(r'(\{id:"photo-175"[^\n]*)(\n)',r'\1\2'+entries,html,count=1)
open(os.path.join(ROOT,"index.html"),"w").write(html)
print("total",len(out))
ids=[f"photo-{176+i:03d}" for i in range(len(NEW))]
for page in range((len(ids)+11)//12):
 batch=ids[page*12:(page+1)*12]
 mont=Image.new("RGB",(4*330,3*406),"white"); md=ImageDraw.Draw(mont)
 for i,pid in enumerate(batch):
  im=Image.open(os.path.join(ROOT,"photos",pid+"-v15.jpg")).resize((330,380))
  c=out[pid]; cx,cy,r=c["x"]/100*330,c["y"]/100*380,c["d"]/100*330/2
  dr=ImageDraw.Draw(im); dr.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(255,59,48),width=5); dr.ellipse([cx-3,cy-3,cx+3,cy+3],fill=(255,59,48))
  ox,oy=(i%4)*330,(i//4)*406; mont.paste(im,(ox,oy+26))
  md.text((ox+8,oy+5),f"{pid} {c['species']} {'標籤' if c['labelConfirmed'] else '推測'} {c['file']}",fill=(0,0,0),font=font_s)
 mont.save(os.path.join(ROOT,f"verify-circles-v15-{page+1}.jpg"),quality=88)
 print("montage",page+1)
# single-file txt with embedded photos
html=open(os.path.join(ROOT,"index.html")).read()
def repl(m):
 p=os.path.join(ROOT,m.group(1))
 im=Image.open(p); im.thumbnail((360,420)); import io; buf=io.BytesIO(); im.save(buf,'JPEG',quality=72)
 return 'src:"data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode()+'"'
single=re.sub(r'src:"(photos/photo-\d+-v15\.jpg)"',repl,html)
open(os.path.expanduser("~/workspace/your_files/蘑菇標注網站-v15.txt"),"w").write(single)
print("single",len(single))
