#!/usr/bin/env python3
"""v6: 快取破除檔名 photo-XXX-v6.jpg；既有16張沿用v5目視座標，
新增雲端28張（37張扣除非蘑菇1張、已上網站8張）逐張目視定位裁切、遮種類標籤。
總數44張。紅圈座標輸出 photo-coords-v6.json，並產生驗證拼圖。"""
from PIL import Image, ImageDraw, ImageFont
import json, os, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
CLOUD = os.path.expanduser("~/workspace/shiba-location-android/docs/mushroom-templates/cloud-20261215")
font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 20)
font_s = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 16)

# 既有16: id:(cx%,cy%,d,標籤框%或None) 來源 source-photos 540x1170（v5目視核對）
OLD = {
 "photo-001": (24, 83.5, 24, (8,74,38,79.5)),
 "photo-002": (64, 28, 24, (45,19,68,24)),
 "photo-003": (25, 62.5, 24, (10,54,33,59.5)),
 "photo-004": (56, 55, 30, (43,46,68,51)),
 "photo-005": (35, 56.5, 34, (17,47,50,52.5)),
 "photo-006": (87, 68.5, 34, None),
 "photo-007": (85, 65, 34, None),
 "photo-008": (43, 56, 28, None),
 "photo-009": (52, 76, 32, (35,66,63,71.5)),
 "photo-010": (83, 72, 24, (68,62,94,67.5)),
 "photo-011": (68, 65, 24, (40,53,88,61)),
 "photo-012": (50, 23.5, 30, (33,13.5,65,18.5)),
 "photo-013": (66, 75, 30, (42,63,90,71.5)),
 "photo-014": (52, 46.5, 24, (32,37,62,42.5)),
 "photo-015": (46, 41.5, 36, (23,31,62,36.5)),
 "photo-016": (52, 50, 30, (38,41,68,46)),
}
# 新增28: id:(雲端時間,cx%,cy%,d,正確種類,candidates)
NEW = {
 "photo-017": ("104146",53,54,30,"一般水蘑菇",["一般冰藍蘑菇","大水蘑菇","一般水蘑菇","小藍蘑菇"]),
 "photo-018": ("104151",25,61,24,"小冰藍蘑菇",["小藍蘑菇","小冰藍蘑菇","一般水蘑菇","一般冰藍蘑菇"]),
 "photo-019": ("104155",65,27,24,"小紅蘑菇",["小粉紅蘑菇","一般紅蘑菇","大紅蘑菇","小紅蘑菇"]),
 "photo-020": ("104200",21,83,24,"小紫蘑菇",["小紫蘑菇","一般紫蘑菇","小粉紅蘑菇","大紫蘑菇"]),
 "photo-021": ("104606",37,57,32,"一般活動蘑菇",["一般白蘑菇","一般活動蘑菇","巨大活動蘑菇","一般毒蘑菇"]),
 "photo-022": ("104610",37,57,32,"一般活動蘑菇",["巨大活動蘑菇","一般毒蘑菇","一般白蘑菇","一般活動蘑菇"]),
 "photo-023": ("105046",86,49,28,"一般火蘑菇",["一般火蘑菇","大火蘑菇","一般紅蘑菇","大紅蘑菇"]),
 "photo-024": ("105052",86,49,28,"一般火蘑菇",["大紅蘑菇","一般紅蘑菇","大火蘑菇","一般火蘑菇"]),
 "photo-025": ("105105",32,47,26,"一般白蘑菇",["小白蘑菇","一般活動蘑菇","一般白蘑菇","大白蘑菇"]),
 "photo-026": ("105113",32,47,26,"一般白蘑菇",["一般白蘑菇","大白蘑菇","小白蘑菇","一般毒蘑菇"]),
 "photo-027": ("105746",60,47,26,"一般火蘑菇",["大火蘑菇","一般火蘑菇","一般紅蘑菇","一般活動蘑菇"]),
 "photo-028": ("105753",82,42,26,"一般火蘑菇",["一般紅蘑菇","大紅蘑菇","一般活動蘑菇","一般火蘑菇"]),
 "photo-029": ("105803",55,44,26,"一般火蘑菇",["一般火蘑菇","一般粉紅蘑菇","大火蘑菇","一般紅蘑菇"]),
 "photo-030": ("105809",57,35,22,"小紫蘑菇",["一般紫蘑菇","小粉紅蘑菇","小紫蘑菇","大紫蘑菇"]),
 "photo-031": ("105813",57,35,22,"小紫蘑菇",["小紫蘑菇","大紫蘑菇","一般紫蘑菇","小粉紅蘑菇"]),
 "photo-032": ("105818",44,70,26,"一般水晶蘑菇",["大水晶蘑菇","一般冰藍蘑菇","一般水晶蘑菇","大冰藍蘑菇"]),
 "photo-033": ("105826",42,69,26,"一般水晶蘑菇",["一般水晶蘑菇","大冰藍蘑菇","大水晶蘑菇","一般冰藍蘑菇"]),
 "photo-034": ("105833",57,57,26,"一般水蘑菇",["小藍蘑菇","一般水蘑菇","大水蘑菇","一般冰藍蘑菇"]),
 "photo-035": ("105838",62,57,26,"一般水蘑菇",["一般冰藍蘑菇","大水蘑菇","小藍蘑菇","一般水蘑菇"]),
 "photo-036": ("105848",17,44,24,"一般火蘑菇",["一般火蘑菇","一般紅蘑菇","大火蘑菇","一般活動蘑菇"]),
 "photo-037": ("105858",53,24,24,"一般火蘑菇",["大紅蘑菇","大火蘑菇","一般火蘑菇","一般紅蘑菇"]),
 "photo-038": ("105909",46,42,30,"大電蘑菇",["一般黃蘑菇","大電蘑菇","一般電蘑菇","大黃蘑菇"]),
 "photo-039": ("105925",76,42,24,"一般粉紅蘑菇",["小粉紅蘑菇","一般粉紅蘑菇","大粉紅蘑菇","一般活動蘑菇"]),
 "photo-040": ("105934",35,65,24,"一般紫蘑菇",["小紫蘑菇","大紫蘑菇","一般紫蘑菇","小粉紅蘑菇"]),
 "photo-041": ("105943",64,69,26,"一般活動蘑菇",["一般活動蘑菇","一般白蘑菇","巨大活動蘑菇","一般毒蘑菇"]),
 "photo-042": ("105951",49,65,24,"一般紫蘑菇",["一般紫蘑菇","小粉紅蘑菇","小紫蘑菇","大紫蘑菇"]),
 "photo-043": ("105959",25,52,22,"小藍蘑菇",["小冰藍蘑菇","一般藍蘑菇","小藍蘑菇","一般水蘑菇"]),
 "photo-044": ("110007",52,48,26,"一般電蘑菇",["大電蘑菇","一般黃蘑菇","小黃蘑菇","一般電蘑菇"]),
}

def mask_dark_labels(crop):
    """遮住遊戲黑色種類標籤框：找寬>25%crop寬的近黑像素列群組，整框塗深藍。"""
    w,h = crop.size
    px = crop.load()
    rows=[]
    for y in range(h):
        cnt=0; xs=[]
        for x in range(w):
            r,g,b = px[x,y]
            if r<45 and g<50 and b<55:
                cnt+=1; xs.append(x)
        rows.append((cnt, min(xs) if xs else 0, max(xs) if xs else 0))
    dr=ImageDraw.Draw(crop); y=0
    while y<h:
        if rows[y][0] > w*0.12:
            y1=y
            while y<h and rows[y][0] > w*0.06: y+=1
            y2=y
            if y2-y1>18:
                x1=min(r[1] for r in rows[y1:y2]); x2=max(r[2] for r in rows[y1:y2])
                if x2-x1>w*0.18:
                    box=[max(x1-4,0),max(y1-3,0),min(x2+4,w),min(y2+3,h)]
                    dr.rounded_rectangle(box,radius=10,fill=(22,50,79))
                    txt="種類標籤已遮住"; tw=dr.textlength(txt,font=font)
                    if box[2]-box[0]>tw+12 and box[3]-box[1]>26:
                        dr.text(((box[0]+box[2]-tw)/2,(box[1]+box[3])/2-11),txt,font=font,fill=(255,255,255))
        else:
            y+=1
    return crop

def process(pid, path, cxp, cyp, d, cw, ch, label=None):
    im=Image.open(path).convert("RGB"); W,H=im.size
    cx,cy=cxp/100*W,cyp/100*H
    left=int(min(max(cx-cw/2,0),W-cw)); top=int(min(max(cy-ch*0.45,0),H-ch))
    crop=im.crop((left,top,left+cw,top+ch))
    if label:
        x1,y1,x2,y2=[label[0]/100*W-left,label[1]/100*H-top,label[2]/100*W-left,label[3]/100*H-top]
        if x2>0 and y2>0 and x1<cw and y1<ch:
            box=[max(x1,0),max(y1,0),min(x2,cw),min(y2,ch)]
            if box[2]>box[0] and box[3]>box[1]:
                dr=ImageDraw.Draw(crop)
                dr.rounded_rectangle(box,radius=10,fill=(22,50,79))
                txt="種類標籤已遮住"; tw=dr.textlength(txt,font=font_s)
                if box[2]-box[0]>tw+12 and box[3]-box[1]>24:
                    dr.text(((box[0]+box[2]-tw)/2,(box[1]+box[3])/2-10),txt,font=font_s,fill=(255,255,255))
    crop=mask_dark_labels(crop)
    # 統一輸出 660x760
    crop=crop.resize((660,760))
    crop.save(os.path.join(ROOT,"photos",pid+"-v6.jpg"),quality=88)
    return {"x":round((cx-left)/cw*100,1),"y":round((cy-top)/ch*100,1),"d":d}

out={}
for pid,(cx,cy,d,label) in OLD.items():
    out[pid]=process(pid,os.path.join(ROOT,"source-photos",pid+".jpg"),cx,cy,d,330,380,label)
cloud_files={os.path.basename(f)[20:26]:f for f in glob.glob(os.path.join(CLOUD,"*.jpg"))}
for pid,(t,cx,cy,d,sp,cand) in NEW.items():
    out[pid]=process(pid,cloud_files[t],cx,cy,d,660,760)
    out[pid].update({"cloudTime":t,"species":sp,"candidates":cand})
json.dump(out,open(os.path.join(ROOT,"photo-coords-v6.json"),"w"),ensure_ascii=False,indent=1)
print("total",len(out))

# 驗證拼圖分頁：每頁12張 4x3，縮圖330x380
ids=sorted(out)
for page in range((len(ids)+11)//12):
    batch=ids[page*12:(page+1)*12]
    mont=Image.new("RGB",(4*330,3*(380+26)),"white"); md=ImageDraw.Draw(mont)
    for i,pid in enumerate(batch):
        im=Image.open(os.path.join(ROOT,"photos",pid+"-v6.jpg")).resize((330,380))
        c=out[pid]; cx,cy,r=c["x"]/100*330,c["y"]/100*380,c["d"]/100*330/2
        dr=ImageDraw.Draw(im)
        dr.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(255,59,48),width=5)
        dr.ellipse([cx-3,cy-3,cx+3,cy+3],fill=(255,59,48))
        ox,oy=(i%4)*330,(i//4)*(406)
        mont.paste(im,(ox,oy+26))
        md.text((ox+8,oy+5),f"{pid} x={c['x']} y={c['y']} d={c['d']}",fill=(0,0,0),font=font_s)
    mont.save(os.path.join(ROOT,f"verify-circles-v6-{page+1}.jpg"),quality=88)
    print("montage",page+1,batch)
