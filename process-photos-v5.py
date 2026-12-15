#!/usr/bin/env python3
"""v5: 依目視核對的蘑菇中心裁切放大、遮住遊戲種類標籤、輸出紅圈座標。
中心座標為逐張格線目視確認（蘑菇叢集正中心，非標籤/紅點）。
"""
from PIL import Image, ImageDraw, ImageFont
import json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
# id: (cx%, cy%, ring直徑%crop寬, 標籤框(x1,y1,x2,y2)%或None)
DATA = {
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
CW, CH = 330, 380  # 裁切尺寸（原圖 540x1170）
font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 17)
out = {}
for pid, (cxp, cyp, d, label) in DATA.items():
    im = Image.open(os.path.join(ROOT, "source-photos", pid + ".jpg")).convert("RGB")
    W, H = im.size
    cx, cy = cxp/100*W, cyp/100*H
    left = int(min(max(cx - CW/2, 0), W - CW))
    top = int(min(max(cy - CH*0.45, 0), H - CH))
    crop = im.crop((left, top, left+CW, top+CH))
    if label:
        x1, y1, x2, y2 = [label[0]/100*W-left, label[1]/100*H-top,
                          label[2]/100*W-left, label[3]/100*H-top]
        if x2 > 0 and y2 > 0 and x1 < CW and y1 < CH:
            dr = ImageDraw.Draw(crop)
            box = [max(x1,0), max(y1,0), min(x2,CW), min(y2,CH)]
            if box[2] <= box[0] or box[3] <= box[1]:
                box = None
            if box:
                dr.rounded_rectangle(box, radius=max(0, min(10, int((box[3]-box[1])//2)-1)), fill=(22,50,79))
                txt = "種類標籤已遮住"
                tw = dr.textlength(txt, font=font)
                if box[2]-box[0] > tw + 12 and box[3]-box[1] > 24:
                    dr.text(((box[0]+box[2]-tw)/2, (box[1]+box[3])/2 - 10),
                            txt, font=font, fill=(255,255,255))
    crop.save(os.path.join(ROOT, "photos", pid + ".jpg"), quality=88)
    out[pid] = {"x": round((cx-left)/CW*100, 1), "y": round((cy-top)/CH*100, 1), "d": d}
    print(pid, out[pid], "crop", left, top)
json.dump(out, open(os.path.join(ROOT, "photo-coords-v5.json"), "w"), ensure_ascii=False, indent=1)

# 驗證拼圖：紅圈畫在裁切圖上
cols, tw, th = 4, 330, 380
mont = Image.new("RGB", (cols*tw, 4*(th+26)), "white")
md = ImageDraw.Draw(mont)
for i, pid in enumerate(sorted(DATA)):
    im = Image.open(os.path.join(ROOT, "photos", pid + ".jpg"))
    c = out[pid]
    cx, cy, r = c["x"]/100*tw, c["y"]/100*th, c["d"]/100*tw/2
    dr = ImageDraw.Draw(im)
    dr.ellipse([cx-r, cy-r, cx+r, cy+r], outline=(255,59,48), width=5)
    dr.ellipse([cx-3, cy-3, cx+3, cy+3], fill=(255,59,48))
    ox, oy = (i % cols)*tw, (i // cols)*(th+26)
    mont.paste(im, (ox, oy+26))
    md.text((ox+8, oy+5), f"{pid} x={c['x']} y={c['y']} d={c['d']}", fill=(0,0,0), font=font)
mont.save(os.path.join(ROOT, "verify-circles-v5.jpg"), quality=88)
print("montage", mont.size)
