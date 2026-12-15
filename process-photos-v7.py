#!/usr/bin/env python3
"""v7: 全部照片檔名 -v7 破除快取。舊44張沿用v6裁切圖改名；
新增雲端batch2 75張（115106~115900，Chrome截圖113511排除）逐張目視定位：
有黑標籤49張選標籤下方叢集（種類標籤確認），無標籤26張選同場景對應叢
（模板比對確認同框位）或最清楚一叢（種類推測）。裁切放大、遮黑標籤，
紅圈座標輸出 photo-coords-v7.json，並產生驗證拼圖 verify-circles-v7-*.jpg。"""
from PIL import Image, ImageDraw, ImageFont
import json, os, glob, shutil, random

ROOT = os.path.dirname(os.path.abspath(__file__))
BATCH2 = os.path.expanduser("~/workspace/shiba-location-android/docs/mushroom-templates/cloud-20261215-batch2")
font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 20)
font_s = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 16)

# (時間, 種類, 標籤確認True/推測False, cx%, cy%) 依時間序 photo-045 起
NEW = [
 ("115106","大黃蘑菇",False,40,66),("115110","大黃蘑菇",True,40,66),
 ("115115","一般水晶蘑菇",True,18,59.5),("115121","一般水晶蘑菇",False,18,59.5),
 ("115133","一般電蘑菇",True,24,26.5),
 ("115142","一般毒蘑菇",True,53,77),("115149","一般毒蘑菇",False,53,77),
 ("115213","小灰蘑菇",True,45,69.5),("115217","小灰蘑菇",False,45,69.5),
 ("115225","大紫蘑菇",False,55,44.5),("115230","大紫蘑菇",True,55,44.5),
 ("115243","大粉紅蘑菇",False,52,54),("115247","大粉紅蘑菇",True,52,54),
 ("115256","大水蘑菇",False,47,72.5),("115301","大水蘑菇",True,47,72.5),
 ("115310","一般黃蘑菇",False,37,71.5),("115314","一般黃蘑菇",True,37,71.5),
 ("115322","一般水蘑菇",True,17,46),("115328","一般水蘑菇",False,68,69.5),
 ("115337","一般水蘑菇",True,70,55.5),("115341","一般水蘑菇",False,70,55.5),
 ("115401","一般電蘑菇",False,77,69),("115406","一般電蘑菇",True,77,69),
 ("115410","一般火蘑菇",True,62,19),("115415","一般紫蘑菇",True,32,37),
 ("115420","一般灰蘑菇",True,43,37.5),("115424","一般火蘑菇",True,73,61),
 ("115435","一般紅蘑菇",False,36,56.5),("115438","一般紅蘑菇",True,36,56.5),
 ("115443","一般灰蘑菇",True,68,63),("115447","一般活動蘑菇",True,52,74.5),
 ("115456","一般火蘑菇",False,58,39.5),("115500","一般藍蘑菇",True,66,45.5),
 ("115504","一般火蘑菇",True,58,39.5),("115510","小紅蘑菇",True,66,19),
 ("115526","一般水晶蘑菇",False,24,72.5),("115530","一般水晶蘑菇",True,24,72.5),
 ("115534","一般粉紅蘑菇",True,68,26),("115537","一般火蘑菇",True,13,22),
 ("115546","小白蘑菇",False,32,54),("115551","小白蘑菇",True,32,54),
 ("115555","小藍蘑菇",True,76,20.5),
 ("115604","一般水晶蘑菇",False,21.5,46.5),("115607","一般水晶蘑菇",True,21.5,46.5),
 ("115611","一般火蘑菇",True,32,54.5),("115615","一般毒蘑菇",True,44,38),
 ("115618","一般白蘑菇",True,29,31),
 ("115627","小黃蘑菇",False,30,55),("115630","小黃蘑菇",True,30,55),
 ("115637","一般火蘑菇",False,14,41.5),
 ("115646","一般活動蘑菇",False,28,51.5),("115651","一般活動蘑菇",True,28,51.5),
 ("115700","一般電蘑菇",False,37,60.5),("115703","小灰蘑菇",True,62,21.5),
 ("115710","一般水蘑菇",False,30,66.5),("115714","一般水蘑菇",True,30,66.5),
 ("115719","一般火蘑菇",True,68,52.5),("115722","一般紅蘑菇",True,53,32),
 ("115731","一般活動蘑菇",False,42,40.5),("115735","一般活動蘑菇",True,42,40.5),
 ("115739","一般白蘑菇",True,55,62),("115744","小冰藍蘑菇",True,12,46.5),
 ("115751","大灰蘑菇",False,18,61),("115755","一般毒蘑菇",True,63,40),
 ("115759","大灰蘑菇",True,18,61),
 ("115806","一般電蘑菇",False,78,65.5),("115811","一般電蘑菇",True,78,65.5),
 ("115815","一般水蘑菇",True,71,14.5),("115820","一般火蘑菇",True,76,37.5),
 ("115832","一般電蘑菇",False,42,35.5),("115836","一般電蘑菇",True,42,35.5),
 ("115848","大紫蘑菇",False,45,40),("115852","大紫蘑菇",True,45,40),
 ("115856","一般活動蘑菇",True,42,44),("115900","一般紅蘑菇",True,27,36),
]
assert len(NEW)==75, len(NEW)

DISTRACTORS = {
 "大黃蘑菇":["一般黃蘑菇","小黃蘑菇","大電蘑菇","一般電蘑菇"],
 "一般水晶蘑菇":["大水晶蘑菇","一般冰藍蘑菇","大冰藍蘑菇","一般水蘑菇"],
 "一般電蘑菇":["大電蘑菇","一般黃蘑菇","大黃蘑菇","小黃蘑菇"],
 "一般毒蘑菇":["大毒蘑菇","一般活動蘑菇","一般白蘑菇","一般藍蘑菇"],
 "小灰蘑菇":["一般灰蘑菇","大灰蘑菇","小白蘑菇","一般白蘑菇"],
 "大紫蘑菇":["一般紫蘑菇","小紫蘑菇","大粉紅蘑菇","一般粉紅蘑菇"],
 "大粉紅蘑菇":["一般粉紅蘑菇","小粉紅蘑菇","大紫蘑菇","一般活動蘑菇"],
 "大水蘑菇":["一般水蘑菇","大冰藍蘑菇","一般冰藍蘑菇","大藍蘑菇"],
 "一般黃蘑菇":["大黃蘑菇","小黃蘑菇","一般電蘑菇","大電蘑菇"],
 "一般水蘑菇":["大水蘑菇","一般冰藍蘑菇","小藍蘑菇","一般藍蘑菇"],
 "一般火蘑菇":["大火蘑菇","一般紅蘑菇","大紅蘑菇","一般活動蘑菇"],
 "一般紫蘑菇":["大紫蘑菇","小紫蘑菇","一般粉紅蘑菇","小粉紅蘑菇"],
 "一般灰蘑菇":["大灰蘑菇","小灰蘑菇","一般白蘑菇","小白蘑菇"],
 "一般紅蘑菇":["大紅蘑菇","小紅蘑菇","一般火蘑菇","大火蘑菇"],
 "一般活動蘑菇":["巨大活動蘑菇","一般白蘑菇","大白蘑菇","一般毒蘑菇"],
 "一般藍蘑菇":["大藍蘑菇","小藍蘑菇","一般水蘑菇","大水蘑菇"],
 "小紅蘑菇":["一般紅蘑菇","大紅蘑菇","小粉紅蘑菇","一般火蘑菇"],
 "一般粉紅蘑菇":["大粉紅蘑菇","小粉紅蘑菇","一般活動蘑菇","一般紫蘑菇"],
 "小白蘑菇":["一般白蘑菇","大白蘑菇","小灰蘑菇","一般活動蘑菇"],
 "小藍蘑菇":["一般藍蘑菇","大藍蘑菇","小冰藍蘑菇","一般水蘑菇"],
 "一般白蘑菇":["大白蘑菇","小白蘑菇","一般活動蘑菇","一般灰蘑菇"],
 "小黃蘑菇":["一般黃蘑菇","大黃蘑菇","一般電蘑菇","小白蘑菇"],
 "小冰藍蘑菇":["一般冰藍蘑菇","大冰藍蘑菇","小藍蘑菇","一般水晶蘑菇"],
 "大灰蘑菇":["一般灰蘑菇","小灰蘑菇","大白蘑菇","一般白蘑菇"],
}

def candidates(pid_num, species):
    pool = DISTRACTORS[species]
    picks = [pool[(pid_num+i) % len(pool)] for i in range(3)]
    cand = picks + [species]
    random.Random(pid_num*7919).shuffle(cand)  # 正確位置打散
    return cand

def mask_dark_labels(crop):
    """遮住遊戲黑色種類標籤框（及系統 toast）：找寬>22%crop寬的近黑列群組，整框塗深藍。"""
    w,h = crop.size
    px = crop.load()
    rows=[]
    for y in range(h):
        cnt=0; xs=[]
        for x in range(w):
            r,g,b = px[x,y]
            if r<60 and g<65 and b<70:
                cnt+=1; xs.append(x)
        rows.append((cnt, min(xs) if xs else 0, max(xs) if xs else 0))
    dr=ImageDraw.Draw(crop); y=0
    while y<h:
        if rows[y][0] > w*0.15:
            y1=y
            while y<h and rows[y][0] > w*0.08: y+=1
            y2=y
            if y2-y1>25:
                x1=min(r[1] for r in rows[y1:y2]); x2=max(r[2] for r in rows[y1:y2])
                if x2-x1>w*0.22:
                    box=[max(x1-4,0),max(y1-3,0),min(x2+4,w),min(y2+3,h)]
                    dr.rounded_rectangle(box,radius=10,fill=(22,50,79))
                    txt="種類標籤已遮住"; tw=dr.textlength(txt,font=font)
                    if box[2]-box[0]>tw+12 and box[3]-box[1]>26:
                        dr.text(((box[0]+box[2]-tw)/2,(box[1]+box[3])/2-11),txt,font=font,fill=(255,255,255))
        else:
            y+=1
    return crop

def process(pid, path, cxp, cyp, species):
    if species.startswith("小"): cw,ch,d = 500,575,22
    elif species.startswith("大"): cw,ch,d = 760,875,32
    elif "活動" in species: cw,ch,d = 640,735,28
    else: cw,ch,d = 640,735,27
    im=Image.open(path).convert("RGB"); W,H=im.size
    cx,cy=cxp/100*W,cyp/100*H
    left=int(min(max(cx-cw/2,0),W-cw)); top=int(min(max(cy-ch*0.45,0),H-ch))
    crop=im.crop((left,top,left+cw,top+ch))
    crop=mask_dark_labels(crop)
    crop=crop.resize((660,760))
    crop.save(os.path.join(ROOT,"photos",pid+"-v7.jpg"),quality=88)
    return {"x":round((cx-left)/cw*100,1),"y":round((cy-top)/ch*100,1),"d":d}

out={}
# 舊44: 沿用 v6 裁切圖與座標，僅改 -v7 檔名
old=json.load(open(os.path.join(ROOT,"photo-coords-v6.json")))
for pid in sorted(old):
    shutil.copyfile(os.path.join(ROOT,"photos",pid+"-v6.jpg"),
                    os.path.join(ROOT,"photos",pid+"-v7.jpg"))
    out[pid]={k:old[pid][k] for k in ("x","y","d")}
    if "species" in old[pid]:
        out[pid].update({"cloudTime":old[pid]["cloudTime"],"species":old[pid]["species"],
                         "candidates":old[pid]["candidates"]})

files={os.path.basename(f)[20:26]:f for f in glob.glob(os.path.join(BATCH2,"*Pikmin Bloom.jpg"))}
assert set(files)=={t for t,_,_,_,_ in NEW}, (set(files)^{t for t,_,_,_,_ in NEW})
for i,(t,species,labeled,cx,cy) in enumerate(NEW):
    pid=f"photo-{45+i:03d}"
    out[pid]=process(pid,files[t],cx,cy,species)
    out[pid].update({"cloudTime":t,"species":species,"labelConfirmed":labeled,
                     "candidates":candidates(45+i,species)})
json.dump(out,open(os.path.join(ROOT,"photo-coords-v7.json"),"w"),ensure_ascii=False,indent=1)
print("total",len(out),"labeled",sum(1 for v in out.values() if v.get("labelConfirmed")))

# 驗證拼圖分頁：每頁12張 4x3，縮圖330x380，紅圈=網站紅圈
ids=sorted(out)
for page in range((len(ids)+11)//12):
    batch=ids[page*12:(page+1)*12]
    mont=Image.new("RGB",(4*330,3*(380+26)),"white"); md=ImageDraw.Draw(mont)
    for i,pid in enumerate(batch):
        im=Image.open(os.path.join(ROOT,"photos",pid+"-v7.jpg")).resize((330,380))
        c=out[pid]; cx,cy,r=c["x"]/100*330,c["y"]/100*380,c["d"]/100*330/2
        dr=ImageDraw.Draw(im)
        dr.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(255,59,48),width=5)
        dr.ellipse([cx-3,cy-3,cx+3,cy+3],fill=(255,59,48))
        ox,oy=(i%4)*330,(i//4)*406
        mont.paste(im,(ox,oy+26))
        md.text((ox+8,oy+5),f"{pid} {c.get('cloudTime','')} {c.get('species','')}",fill=(0,0,0),font=font_s)
    mont.save(os.path.join(ROOT,f"verify-circles-v7-{page+1}.jpg"),quality=88)
    print("montage",page+1,batch[0],batch[-1])
