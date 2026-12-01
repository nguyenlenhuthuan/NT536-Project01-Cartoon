import cv2, numpy as np, os, json
from paths import ASSETS, SHEETS_YAML
os.chdir(ASSETS)                 # mọi đường dẫn bên dưới tính từ assets/: đọc sheets/<tên>.png, ghi parts/<mảnh>.png
os.makedirs("parts", exist_ok=True)

def alpha_of(img, thr=225):
    h, w = img.shape[:2]
    nw = (img.min(axis=2) > thr).astype(np.uint8)            # 1 = pixel gần trắng
    # Bọc thêm 1px trắng quanh ảnh rồi loang 1 lần từ góc → MỌI vùng trắng chạm mép ảnh đều bị xoá.
    # (Trước đây chỉ loang từ 8 điểm trên mép nên sót túi trắng kẹt giữa mảnh và mép sheet, vd. tóc đầu cột 4.)
    # Vùng trắng kín bên trong mảnh (mắt, cửa sổ, mây) không thông ra mép nên vẫn được giữ.
    ff = cv2.copyMakeBorder(nw, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=1)
    cv2.floodFill(ff, np.zeros((h + 4, w + 4), np.uint8), (0, 0), 2)
    a = np.where(ff[1:-1, 1:-1] == 2, 0, 255).astype(np.uint8)
    return cv2.erode(a, np.ones((3, 3), np.uint8))

def comps(alpha, dil, min_area=1500):
    big = cv2.dilate(alpha, np.ones((dil, dil), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(big)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < min_area: continue
        out.append(((int(x), int(y), int(w), int(h)), i))
    return lab, out

def crop(img, alpha, lab, i, box):
    x, y, w, h = box
    m = (lab[y:y + h, x:x + w] == i); al = alpha[y:y + h, x:x + w] * m
    ys, xs = np.where(al > 0); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    return np.dstack([img[y + y0:y + y1, x + x0:x + x1], al[y0:y1, x0:x1]]), (x + x0, y + y0, x1 - x0, y1 - y0)

def save(name, rgba): cv2.imwrite(f"parts/{name}.png", rgba)

info = {}

# ---- body sheet: full, torso(old, sleeves), armL, armR, legs, legL, legR
img = cv2.imread("sheets/body.png"); al = alpha_of(img); lab, cs = comps(al, 31)
cs.sort(key=lambda c: c[0][0]); names = {}
for box, i in cs:
    x, y, w, h = box
    if x < 500: nm = "full"
    elif x < 700 and y < 500: nm = "torso_old"
    elif y < 500: nm = "armL_hang" if x < 1150 else "armR_hang"
    elif x < 1250: nm = "legs"
    elif x < 1500: nm = "legL"
    else: nm = "legR"
    rg, b = crop(img, al, lab, i, box); save(nm, rg); info[nm] = b
# bare head from the full body (fallback)
full = cv2.imread("parts/full.png", cv2.IMREAD_UNCHANGED); save("head_full", full[:400])

# ---- sleeveless torso sheet: front, side-right (no logo)
img = cv2.imread("sheets/torso.png"); al = alpha_of(img); lab, cs = comps(al, 25); cs.sort(key=lambda c: c[0][0])
for nm, (box, i) in zip(["torsoF", "torsoS_nologo"], cs):
    rg, b = crop(img, al, lab, i, box); save(nm, rg); info[nm] = b

# ---- sitting lower body
img = cv2.imread("sheets/sit.png"); al = alpha_of(img); lab, cs = comps(al, 25)
box, i = max(cs, key=lambda c: c[0][2] * c[0][3]); rg, b = crop(img, al, lab, i, box); save("sit", rg); info["sit"] = b

# ---- side sheet
img = cv2.imread("sheets/side.png"); al = alpha_of(img); lab, cs = comps(al, 9, 800)
row1 = sorted([c for c in cs if c[0][1] < 450], key=lambda c: c[0][0]); row2 = [c for c in cs if c[0][1] >= 450]
# Chân nhìn ngang đặt tên "leg_side" (KHÔNG đặt "legS"): ổ đĩa macOS không phân biệt hoa/thường
# nên legS.png sẽ ghi đè lên legs.png (2 chân đứng) của sheet body.
for nm, (box, i) in zip(["fullS", "torsoS", "armS", "leg_side", "headS_neutral", "headS_grin", "headS_talk"], row1):
    rg, b = crop(img, al, lab, i, box); save(nm, rg); info[nm] = b
rg, b = crop(img, al, lab, *max(row2, key=lambda c: c[0][2] * c[0][3])[::-1][::-1]) if False else crop(img, al, lab, row2[0][1], row2[0][0]); save("torsoS_left", rg); info["torsoS_left"] = b

# ---- heads: 2 rows x 4, touching -> split by column minima
EXPR = ["neutral", "grin", "surprised", "think", "nervous", "wink", "angry", "tired"]
for sheet, suffix in [("heads", ""), ("heads_talk", "_talk")]:
    img = cv2.imread(f"sheets/{sheet}.png"); al = alpha_of(img); H, W = al.shape
    rows = (al > 0).sum(axis=1); mid = 440 + int(np.argmin(rows[440:560]))
    for r, (y0, y1) in enumerate([(0, mid), (mid, H)]):
        band = al[y0:y1]; col = (band > 0).sum(axis=0)
        cuts = [0] + [int(np.argmin(col[c - 60:c + 60]) + c - 60) for c in [384, 768, 1152]] + [W]
        for k in range(4):
            a = band[:, cuts[k]:cuts[k + 1]]; ys, xs = np.where(a > 0)
            x0, x1, yy0, yy1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
            rg = np.dstack([img[y0 + yy0:y0 + yy1, cuts[k] + x0:cuts[k] + x1], a[yy0:yy1, x0:x1]])
            nm = "head_" + EXPR[r * 4 + k] + suffix; save(nm, rg); info[nm] = (cuts[k] + x0, y0 + yy0, x1 - x0, yy1 - yy0)

# ---- arms: row1 L (5), row2 R (5), row3 bent (4)
img = cv2.imread("sheets/arms.png"); al = alpha_of(img); lab, cs = comps(al, 15)
rows = {0: [], 1: [], 2: []}
for box, i in cs:
    y = box[1]; r = 0 if y < 330 else (1 if y < 680 else 2); rows[r].append((box, i))
HANDS = ["open", "point", "thumb", "fist", "phone"]
for r, side in [(0, "L"), (1, "R")]:
    for nm, (box, i) in zip(HANDS, sorted(rows[r], key=lambda c: c[0][0])):
        rg, b = crop(img, al, lab, i, box); save(f"arm{side}_{nm}", rg); info[f"arm{side}_{nm}"] = b
for nm, (box, i) in zip(["bentL_open", "bentL_fist", "bentR_open", "bentR_fist"], sorted(rows[2], key=lambda c: c[0][0])):
    rg, b = crop(img, al, lab, i, box); save(nm, rg); info[nm] = b

# ---- sheet prop/nền: khai báo trong sheets.yaml (tên sheet → dilate + tên mảnh theo hàng), không gắn cứng toạ độ
# Kiểu "components": tách nền trắng từ biên (alpha_of, giữ vùng trắng kín bên trong) → dilate để gom nét gần nhau
# → mỗi cụm liên thông = 1 mảnh. Đặt tên: xếp mảnh theo tâm dọc rồi chia hàng (số mảnh mỗi hàng lấy từ yaml),
# trong mỗi hàng xếp theo tâm ngang (trái → phải).
import yaml

def split_runs(profile, n, what):
    """Chia 1 dãy projection (số pixel đục theo từng dòng/cột) thành n cụm cho kiểu "grid".
    Tìm các đoạn liên tục có pixel, rồi gộp dần 2 đoạn kề nhau có khe trắng HẸP nhất cho tới khi còn đúng n cụm:
    ký hiệu gồm nhiều mảnh rời (zzz, 3 ngôi sao, confetti) có khe bên trong hẹp hơn khe giữa các ô nên được gom lại.
    Trả về (danh sách [đầu, cuối) của từng cụm, khe hẹp nhất còn giữ, khe rộng nhất đã gộp)."""
    on = np.concatenate([[0], (profile > 0).astype(np.int8), [0]]); edges = np.flatnonzero(np.diff(on))
    runs = [[int(a), int(b)] for a, b in zip(edges[::2], edges[1::2])]
    if len(runs) < n: raise SystemExit(f"{what}: chỉ tách được {len(runs)} cụm, cần {n} (các ô dính nhau, không có khe trắng)")
    merged = 0
    while len(runs) > n:
        gaps = [runs[i + 1][0] - runs[i][1] for i in range(len(runs) - 1)]; i = int(np.argmin(gaps))
        merged = max(merged, gaps[i]); runs[i][1] = runs[i + 1][1]; del runs[i + 1]
    kept = min([runs[i + 1][0] - runs[i][1] for i in range(len(runs) - 1)], default=0)
    return runs, kept, merged

def clear_white(rgba, min_area=40, box=None):
    """Xoá các vùng TRẮNG KÍN bên trong 1 mảnh: nền trắng bị nét vẽ bao kín (vd. khe giữa các cành cây) nên loang từ mép
    không tới. Chỉ bật cho mảnh KHÔNG có chi tiết trắng thật (cây, bụi) – tuyệt đối không dùng cho mây, cửa sổ, mắt.
    box = (x0, y0, x1, y1) tính theo tỉ lệ 0..1 của mảnh: chỉ xoá vùng trắng có TÂM nằm trong ô này – dùng khi mảnh vừa có lỗ cần
    xoá (lòng cuộn dây, khe dây treo tranh) vừa có chi tiết trắng thật cần giữ (cờ lê, đỉnh núi tuyết)."""
    white = ((rgba[:, :, :3].min(axis=2) > 225) & (rgba[:, :, 3] > 0)).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(white)
    h, w = white.shape
    inside = lambda i: box is None or (box[0] <= cen[i][0] / w <= box[2] and box[1] <= cen[i][1] / h <= box[3])
    kill = np.isin(lab, [i for i in range(1, n) if st[i][4] >= min_area and inside(i)]).astype(np.uint8)
    kill = cv2.dilate(kill, np.ones((3, 3), np.uint8))               # ăn thêm 1px viền nhạt quanh vùng trắng
    out = rgba.copy(); out[:, :, 3][kill > 0] = 0
    return out, int(kill.sum())

summary = []


def maybe_clear(fname, cfg, nm, rg):
    """Áp tuỳ chọn clear_white của sheet cho mảnh `nm`. Trong sheets.yaml viết 1 trong 2 kiểu:
       clear_white: [tên1, tên2]                 → xoá mọi vùng trắng kín của các mảnh đó
       clear_white: {tên1: all, tên2: [x0, y0, x1, y1]}   → all = cả mảnh; ô [..] = chỉ vùng trắng có tâm nằm trong ô (tỉ lệ 0..1)"""
    cw = cfg.get("clear_white", [])
    if nm not in cw:
        return rg
    box = cw[nm] if isinstance(cw, dict) and cw[nm] != "all" else None
    rg, npx = clear_white(rg, box=box)
    summary.append(f"[{fname}] {nm}: xoá {npx}px trắng kín bên trong" + (f" (trong ô {box})" if box else ""))
    return rg


for fname, cfg in yaml.safe_load(open(SHEETS_YAML, encoding="utf-8")).items():
    mode = cfg.get("mode", "components")
    if mode not in ("components", "grid", "backdrop", "full"): raise SystemExit(f"[{fname}] mode chưa hỗ trợ: {mode}")
    rows = cfg["rows"]; want = sum(len(r) for r in rows); dil = cfg.get("dilate", 15)
    img = cv2.imread(f"sheets/{fname}")
    if img is None: raise SystemExit(f"[{fname}] không đọc được assets/sheets/{fname}")
    if mode == "full":
        # Kiểu "full": ảnh nền vẽ kín cả khung và KHÔNG tách gì (cảnh trong nhà, không có trời) → giữ nguyên, chỉ thêm kênh alpha đặc.
        h, w = img.shape[:2]; nm = rows[0][0]
        save(nm, np.dstack([img, np.full((h, w), 255, np.uint8)])); info[nm] = (0, 0, w, h)
        summary.append(f"[{fname}] full → {nm}: giữ nguyên cả khung {w}x{h}")
        continue
    if mode == "backdrop":
        # Kiểu "backdrop": ảnh nền vẽ KÍN cả khung (trời + mặt đất), không có nền trắng để tách.
        # → chỉ tách BẦU TRỜI: lấy màu trời ở mép trên, loang từ mép trên qua các pixel gần màu đó (sai số `tol`) rồi xoá.
        # Giữ nguyên kích thước ảnh gốc (không cắt sát) để cảnh chỉ cần phóng đúng bằng khung hình.
        # Nhờ vậy trời thành 1 lớp riêng: mây, toà nhà... xếp được vào GIỮA trời và mặt đất.
        h, w = img.shape[:2]; tol = cfg.get("tol", 20)
        sky = np.median(img[:8].reshape(-1, 3), axis=0)                       # màu trời (BGR) = trung vị 8 dòng trên cùng
        near = (np.abs(img.astype(int) - sky).max(axis=2) <= tol).astype(np.uint8)
        ff = np.vstack([np.ones((1, w), np.uint8), near])                     # thêm 1 dòng "trời" phía trên để loang từ cả mép trên
        cv2.floodFill(ff, np.zeros((h + 3, w + 2), np.uint8), (0, 0), 2)
        a = cv2.erode(np.where(ff[1:] == 2, 0, 255).astype(np.uint8), np.ones((3, 3), np.uint8))
        nm = rows[0][0]; save(nm, np.dstack([img, a])); info[nm] = (0, 0, w, h)
        summary.append(f"[{fname}] backdrop → {nm}: xoá trời {100 * (a == 0).mean():.0f}% ảnh, màu trời RGB = {tuple(int(v) for v in sky[::-1])}")
        continue
    al = alpha_of(img)
    if mode == "grid":
        # Kiểu "grid": chia HÀNG theo khe trắng ngang, trong mỗi hàng chia CỘT theo khe trắng dọc (số ô lấy từ yaml),
        # rồi lấy TOÀN BỘ pixel trong ô làm 1 mảnh → ký hiệu nhiều mảnh rời không bị vỡ.
        bands, rkept, _ = split_runs((al > 0).sum(axis=1), len(rows), f"[{fname}] chia hàng")
        notes = []
        for r, (row, (y0, y1)) in enumerate(zip(rows, bands), 1):
            cells, kept, merged = split_runs((al[y0:y1] > 0).sum(axis=0), len(row), f"[{fname}] hàng {r} chia cột")
            notes.append(f"hàng {r}: khe giữa ô hẹp nhất {kept}px, khe trong ký hiệu rộng nhất {merged}px")
            for nm, (x0, x1) in zip(row, cells):
                if nm.lower() in {n.lower() for n in info}: raise SystemExit(f"[{fname}] tên mảnh '{nm}' bị trùng (kể cả khác hoa/thường)")
                a = al[y0:y1, x0:x1]; ys, xs = np.where(a > 0); bx0, bx1, by0, by1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
                save(nm, maybe_clear(fname, cfg, nm, np.dstack([img[y0 + by0:y0 + by1, x0 + bx0:x0 + bx1], a[by0:by1, bx0:bx1]])))
                info[nm] = (x0 + bx0, y0 + by0, bx1 - bx0, by1 - by0)
        summary.append(f"[{fname}] grid {want} mảnh ({' + '.join(str(len(r)) for r in rows)}); " + "; ".join(notes))
        continue
    lab, cs = comps(al, dil, cfg.get("min_area", 1500))
    dropped = int(lab.max()) - len(cs)                       # số cụm vụn bị bỏ vì nhỏ hơn min_area
    if len(cs) != want:                                      # dính (thiếu mảnh) hoặc rời (thừa mảnh) → chỉnh dilate
        boxes = "\n".join(f"   x={b[0]} y={b[1]} w={b[2]} h={b[3]}" for b, _ in sorted(cs, key=lambda c: (c[0][1], c[0][0])))
        raise SystemExit(f"[{fname}] tìm thấy {len(cs)} mảnh nhưng sheets.yaml khai báo {want} tên (dilate={dil}, bỏ {dropped} vụn):\n{boxes}")
    cs.sort(key=lambda c: c[0][1] + c[0][3] / 2)             # theo tâm dọc
    k = 0
    for row in rows:
        for nm, (box, i) in zip(row, sorted(cs[k:k + len(row)], key=lambda c: c[0][0] + c[0][2] / 2)):
            if nm.lower() in {n.lower() for n in info}: raise SystemExit(f"[{fname}] tên mảnh '{nm}' bị trùng (kể cả khác hoa/thường)")
            rg, b = crop(img, al, lab, i, box)
            save(nm, maybe_clear(fname, cfg, nm, rg)); info[nm] = b
        k += len(row)
    summary.append(f"[{fname}] {want} mảnh (dilate={dil}, bỏ {dropped} vụn): " + ", ".join(n for r in rows for n in r))

# ---- mảnh dẫn xuất: tree2_bush = 1 bụi lẻ tách từ hàng 3 bụi tree2_bushrow
# Ba bụi trong hàng dính nhau nên kiểu components coi là 1 mảnh. Nhưng mỗi bụi là 1 vùng màu được nét viền đậm bao kín
# → coi nét viền là "tường", tìm các vùng màu liên thông, lấy vùng LỚN NHẤT (bụi ở giữa: nằm trước 2 bụi kia nên còn
# nguyên hình tròn), rồi nở vùng đó ra để lấy lại nét viền bao quanh.
row = cv2.imread("parts/tree2_bushrow.png", cv2.IMREAD_UNCHANGED)
ink = row[:, :, :3].max(axis=2) < 95                                        # pixel nét viền (tối)
n, lab, st, _ = cv2.connectedComponentsWithStats(((row[:, :, 3] > 0) & ~ink).astype(np.uint8), connectivity=4)
m = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8) * 255
m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))   # nở ~7px: lấy cả nét viền
m = np.minimum(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), row[:, :, 3])   # lấp nét vẽ nhỏ bên trong
ys, xs = np.where(m > 0); bush = row.copy(); bush[:, :, 3] = m
save("tree2_bush", bush[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
bx, by = info["tree2_bushrow"][:2]; info["tree2_bush"] = (bx + xs.min(), by + ys.min(), xs.max() + 1 - xs.min(), ys.max() + 1 - ys.min())
summary.append(f"[dẫn xuất] tree2_bush {info['tree2_bush'][2]}x{info['tree2_bush'][3]} (bụi giữa của tree2_bushrow)")

# ---- mảnh dẫn xuất: it_mug = cái ly sứ có quai đang nằm TRÊN BÀN trong nền bg_office, và bg_office_clean = nền đó đã xoá ly.
# (Người dùng muốn nhân vật cầm đúng cái ly này thay cho tách cà phê có dĩa; tách có dĩa thì đặt xuống bàn thay chỗ.)
# Ly: phần ruột màu kem + mặt nước xanh nằm trong ô MUG_BOX; nở vùng ruột ra đúng bằng bề dày nét viền để lấy cả viền đen,
# rồi bỏ lại những điểm mang màu tường / màu mặt bàn (lòng quai ly) → hình cái ly không dính nét viền của mặt bàn.
MUG_BOX = (645, 678, 795, 802)                                              # (x0, y0, x1, y1) trên bg_office, bao rộng quanh ly
bgo = cv2.imread("parts/bg_office.png", cv2.IMREAD_UNCHANGED)
x0, y0, x1, y1 = MUG_BOX; roi = bgo[y0:y1, x0:x1, :3].astype(int)
b_, g_, r_ = roi[:, :, 0], roi[:, :, 1], roi[:, :, 2]
cream = (r_ > 225) & (g_ > 222) & (b_ > 212)                                # ruột ly màu kem (mặt bàn cũng sáng nhưng kênh xanh dương thấp hơn nhiều)
water = (b_ > 200) & (r_ < 170) & (g_ > 150)                                # mặt nước xanh trong ly
inner = (cream | water).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(inner)
inner = np.isin(lab, [i for i in range(1, n) if st[i][4] >= 60]).astype(np.uint8)
grown = cv2.dilate(inner, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))               # + nét viền (~8px mỗi phía)
wall = np.median(bgo[y0:y0 + 8, x0:x0 + 8, :3].reshape(-1, 3), axis=0); desk = np.median(bgo[y1 - 8:y1, x0 + 20:x0 + 40, :3].reshape(-1, 3), axis=0)
plain = (np.abs(roi - wall).max(axis=2) < 26) | (np.abs(roi - desk).max(axis=2) < 30)           # điểm mang màu tường hoặc màu mặt bàn
m = (grown > 0) & ~(plain & (inner == 0))
n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
m = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8) * 255
m = cv2.erode(m, np.ones((3, 3), np.uint8))                                 # gọt 1px mép ngoài (điểm lem màu mặt bàn)
ys, xs = np.where(m > 0)
mug = np.dstack([bgo[y0:y1, x0:x1, :3], m])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
save("it_mug", mug); info["it_mug"] = (x0 + xs.min(), y0 + ys.min(), xs.max() + 1 - xs.min(), ys.max() + 1 - ys.min())
# Xoá ly khỏi nền: mỗi HÀNG trong vùng ly được tô lại bằng màu của điểm nằm ngay bên trái vùng đó (cùng hàng) –
# hàng phía trên là màu tường, hàng ngang mép bàn là nét viền đen, hàng phía dưới là màu mặt bàn → mép bàn liền lại như chưa có ly.
clean = bgo.copy(); kill = cv2.dilate(m, np.ones((7, 7), np.uint8)) > 0
for yy in range(y1 - y0):
    cols = np.where(kill[yy])[0]
    if len(cols):
        clean[y0 + yy, x0 + cols.min():x0 + cols.max() + 1, :3] = bgo[y0 + yy, x0 + cols.min() - 3, :3]
save("bg_office_clean", clean); info["bg_office_clean"] = info["bg_office"]
summary.append(f"[dẫn xuất] it_mug {mug.shape[1]}x{mug.shape[0]} (ly trên bàn của bg_office) + bg_office_clean (nền đã xoá ly)")

# ---- mảnh dẫn xuất: acc_antenna_top = riêng cây ăng-ten (lò xo + quả cầu vàng) cắt từ cài tóc acc_antenna.
# Đội cả vòng cài thì vòng cung xám nhìn như quai tai nghe; chỉ lấy phần ăng-ten "mọc" trên tóc thì gọn và giống ăng-ten của robot.
# Vòng cung rộng gần hết mảnh còn ăng-ten thì hẹp → lấy các hàng từ trên xuống cho tới khi bề ngang nét vẽ vượt 40% bề ngang mảnh.
ant = cv2.imread("parts/acc_antenna.png", cv2.IMREAD_UNCHANGED)
al = ant[:, :, 3] > 0
span = np.array([(np.where(r)[0].max() - np.where(r)[0].min() + 1) if r.any() else 0 for r in al])
cutrow = int(np.argmax(span > 0.40 * ant.shape[1]))                           # hàng đầu tiên thuộc vòng cung
top = ant[:cutrow - 2]; xs = np.where(top[:, :, 3].any(axis=0))[0]           # dừng ngay TRÊN vòng cung (chân lò xo sẽ giấu sau tóc)
save("acc_antenna_top", top[:, xs.min():xs.max() + 1])
bx, by = info["acc_antenna"][:2]; info["acc_antenna_top"] = (bx + int(xs.min()), by, int(xs.max() + 1 - xs.min()), cutrow - 2)
summary.append(f"[dẫn xuất] acc_antenna_top {xs.max() + 1 - xs.min()}x{cutrow - 2} (ăng-ten của acc_antenna)")

json.dump({k: [int(v) for v in b] for k, b in info.items()}, open("parts/boxes.json", "w"), indent=1)
print("\n".join(f"{k}: {tuple(int(v) for v in b)}" for k, b in info.items()))
print("\n".join(summary))
