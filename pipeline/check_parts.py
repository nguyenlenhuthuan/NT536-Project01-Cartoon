# Ảnh kiểm tra mảnh cắt: xếp các mảnh lên nền XÁM, ghi tên + kích thước dưới mỗi mảnh.
# Nền xám để thấy ngay: chỗ nào trong suốt (lộ xám), chỗ nào còn trắng.
# Chạy sau cut.py:
#   python3 pipeline/check_parts.py                                   → output/check_parts.png  (mọi sheet trong sheets.yaml + 8 đầu talk)
#   python3 pipeline/check_parts.py --out output/check_new.png --cols 6 fx.png props_tech.png props_trees2.png
#                                                            → chỉ các sheet được nêu tên
import os, sys, yaml
from PIL import Image, ImageDraw, ImageFont

from paths import ROOT, SHEETS_YAML
os.chdir(ROOT)                   # đường dẫn bên dưới tính từ thư mục gốc dự án
FONT = next((f for f in ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial Bold.ttf",
                         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"] if os.path.exists(f)), None)

# ---- tham số dòng lệnh
args = sys.argv[1:]; out, COLS, sheets = "output/check_parts.png", 4, []
while args:
    a = args.pop(0)
    if a == "--out": out = args.pop(0)
    elif a == "--cols": COLS = int(args.pop(0))
    else: sheets.append(a)

EXPR = ["neutral", "grin", "surprised", "think", "nervous", "wink", "angry", "tired"]
# Danh sách nhóm: (tiêu đề, [tên mảnh]) – lấy đúng thứ tự khai báo trong sheets.yaml
cfg = yaml.safe_load(open(SHEETS_YAML, encoding="utf-8"))
groups = [(fname, [n for row in c["rows"] for n in row]) for fname, c in cfg.items() if not sheets or fname in sheets]
if not sheets:
    groups.append(("heads_talk.png", [f"head_{e}_talk" for e in EXPR]))

PAD, LABEL, TOTAL_W = 20, 64, 2420                    # lề, chỗ ghi tên, bề ngang ảnh
CW = (TOTAL_W - PAD * (COLS + 1)) // COLS; CH = int(CW * 0.76)     # kích thước ô chứa mảnh
f_name, f_head = ImageFont.truetype(FONT, 26 if COLS <= 4 else 22), ImageFont.truetype(FONT, 34)
GRAY, DARK = (128, 128, 128), (30, 30, 30)

# Tính chiều cao ảnh trước, rồi vẽ
total = sum(60 + ((len(names) + COLS - 1) // COLS) * (CH + LABEL + PAD) for _, names in groups) + PAD
sheet = Image.new("RGB", (TOTAL_W, total), GRAY); d = ImageDraw.Draw(sheet)
y = PAD
for title, names in groups:
    d.text((PAD, y), f"{title} – {len(names)} mảnh", font=f_head, fill="white"); y += 60
    for k, nm in enumerate(names):
        cx, cy = PAD + (k % COLS) * (CW + PAD), y + (k // COLS) * (CH + LABEL + PAD)
        path = f"assets/parts/{nm}.png"
        if not os.path.exists(path):                  # thiếu mảnh → ô đỏ
            d.rectangle((cx, cy, cx + CW, cy + CH), outline=(220, 40, 40), width=6); d.text((cx + 20, cy + 20), "THIẾU", font=f_head, fill=(220, 40, 40))
        else:
            im = Image.open(path).convert("RGBA"); w0, h0 = im.size
            s = min(CW / w0, CH / h0, 1.0)            # chỉ thu nhỏ cho vừa ô, không phóng to
            im = im.resize((max(1, int(w0 * s)), max(1, int(h0 * s))), Image.LANCZOS)
            sheet.paste(im, (cx + (CW - im.width) // 2, cy + (CH - im.height) // 2), im)
            nm = f"{nm}  ({w0}x{h0})"
        d.text((cx + CW / 2 - d.textlength(nm, font=f_name) / 2, cy + CH + 12), nm, font=f_name, fill=DARK)
    y += ((len(names) + COLS - 1) // COLS) * (CH + LABEL + PAD)

os.makedirs(os.path.dirname(out) or ".", exist_ok=True); sheet.save(out)
print("OK", out, sheet.size)
