# nganh.py – Khung chung cho các cảnh NGÀNH (mỗi ngành 1 cảnh trong scenes/): nền có 1 mặt trắng to bên phải (TV, màn chiếu...),
#            Alex đứng bên trái đeo phụ kiện của ngành, còn nội dung chạy trên mặt trắng theo lời thoại:
#            tên ngành → "học gì" (các nhãn nhỏ) → từng "ghế" = thẻ job (hình + tên job + 1 câu làm gì).
#
# Mỗi cảnh ngành chỉ khai báo dữ liệu: SCRIPT, BG, MAJOR, BOARD (nội dung trên mặt trắng), LOOKS (phụ kiện), WALL (đồ treo tường).
# Mọi chữ trên màn hình đều VẼ BẰNG CODE (font Be Vietnam Pro) – ảnh ChatGPT chỉ có nền, phụ kiện và hình minh hoạ.
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw

import scenelib
from scenelib import (SceneBase, W, H, OUTLINE, RED, NAVY, FONT_CARD, FONT_SUB, font, load, mix, make_card, paste, bump, wrap,
                      find_board, pop, ease, put)
from rig import Character, Sprite, capinfo, sticker, sA, sB

GRAY = (70, 85, 120)             # màu chữ mô tả
ORANGE, SKYBLUE = (240, 140, 36), (52, 120, 246)


def with_arm(poses, side, top=False, **arm):
    """Bản sao của bảng dáng tay, trong đó tay BUÔNG của 1 bên (arm<side>_hang) được thay bằng mảnh tay khác (tay cầm ly, tay cầm que...).
    top = True: tay thay thế được đưa xuống CUỐI danh sách của mỗi dáng → vẽ sau cùng, luôn nằm trên tay kia (kể cả khi tay kia đang giơ)."""
    out = {}
    for name, p in poses.items():
        arms = [dict(sh=side, **arm) if a["piece"] == f"arm{side}_hang" else a for a in p["arms"]]
        if top: arms.sort(key=lambda a: a["piece"] == arm["piece"])     # sắp xếp ổn định: tay thay thế về cuối
        out[name] = dict(p, arms=arms)
    return out


def show_point(t, row):
    """Góc tay phải của dáng "show_point": giơ món đồ lên LẮC khoảng 1 giây rồi đưa ra CHỈ lên bảng (không buông tay giữa chừng)."""
    v = t - scenelib.arm_of(row, t)[1]                                   # giây kể từ lúc bắt đầu dáng này
    k = 1 - ease((v - 1.0) / 0.3)                                        # 1 = đang lắc, 0 = đã chuyển sang chỉ
    return 108 + 9 * k + 8 * math.sin(11 * t) * k


def hold_right(poses, rest=30):
    """Bảng dáng tay cho cảnh mà TAY PHẢI luôn cầm 1 món đồ (mảnh "armR_hold"): mọi dáng đều dùng tay cầm đồ đó, chỉ khác góc.
    Mỗi dáng: (góc, biên độ lắc, tốc độ lắc). rest = góc nghỉ (tay hơi dang ra cho món đồ không đè lên quần).
    Dáng không có trong bảng (think, yeah: cần bàn tay rảnh) thì cảnh đó không dùng được."""
    ANG = dict(hang=(rest, 1.5, 2.4), hang_shake=(rest, 5, 16),
               point_screen=(108, 2, 9),       # đưa món đồ ra chỉ lên bảng
               show=(117, 8, 11),              # giơ lên lắc lắc cho người xem thấy (giơ cao hơn nữa thì món đồ che mất má)
               show_point=(show_point, 0, 0),  # lắc rồi chỉ
               wave=(150, 16, 12), cheer=(158, 7, 12), point_viewer=(72, 4, 8), spread=(60, 0, 0))
    out = {}
    for name, (ang, wig, spd) in ANG.items():
        p = poses.get(name, poses["hang"])
        left = [a for a in p["arms"] if a["sh"] == "L"] or [dict(piece="armL_hang", sh="L")]
        out[name] = dict(p, arms=left + [dict(piece="armR_hold", sh="R", ang=ang, wig=wig, spd=spd, front=True)])
    return out


def cup_arm(piece="it_mug", scale=1.30, grip=(0.13, 0.55), fist_top=False, glass=None, rot=0, arm="bentL_fist", under=False):
    """Tay trái cầm 1 món đồ = mảnh tay nắm đấm có sẵn + món đồ đặt sao cho CHỖ CẦM của nó nằm đúng nắm tay.
    arm = "bentL_fist": tay GẬP, nắm tay ở trước ngực (ly nước, kính lúp, cuộn cáp) | "armL_fist": tay DUỖI THẲNG, nắm tay ở cuối cánh tay
          – dùng khi món đồ tối màu/mảnh sẽ chìm vào áo đen: cho dang tay ra ngoài (góc `ang` trong LEFT_HOLD) để món đồ nổi trên nền tường.
    grip = chỗ cầm trên ảnh món đồ (tỉ lệ ngang, dọc): ly it_mug cầm ở quai (bên trái ảnh), kính lúp cầm ở cuối cán.
    Thứ tự lớp giữa món đồ và cánh tay – chọn 1 trong 3:
      mặc định        : món đồ đè lên nắm tay (ly nước: quai ly nằm trên nắm tay). Với tay DUỖI (wafer, con chip, bảng clap): đặt `grip`
                        sát mép món đồ → món đồ che nửa ngoài của nắm tay (các khe ngón tay), chỉ còn thấy cẳng tay đi vào sau món đồ =
                        "món đồ ở đầu tay". Người dùng chốt kiểu này sau khi chê 3 kiểu khác: nắm đấm lộ nguyên dính vào mép món đồ
                        (under=True, "như tay bị lọi ngược"), vẽ 3 ngón tay ôm phía trước ("khỏi cần chi tiết ngón tay, cắt ngang khung"),
                        món đồ trùm kín cả cẳng tay sát tay áo ("cách xa ra xíu").
      under = True    : món đồ nằm DƯỚI cả cánh tay, bàn tay và cổ tay che lên nó (cuộn cáp, mỏ hàn: tay nắm lấy món đồ, nét viền tay còn nguyên).
      fist_top = True : món đồ đè lên cánh tay rồi vẽ lại riêng Ô CHỮ NHẬT chứa nắm tay lên trên. Chỉ dùng khi món đồ KHÔNG chờm lên cổ tay
                        (kính lúp dựng đứng phía trên nắm tay) – nếu chờm thì lộ một đường cắt thẳng ở mép ô, như lỗi cuộn cáp ở cảnh Mạng máy tính.
    glass = (r, g, b, a): tô màu này vào các LỖ trong suốt bị nét vẽ bao kín của món đồ (tròng kính lúp) – để nguyên trong suốt thì
            vành kính màu tối chìm vào áo đen của nhân vật, không ai nhận ra là kính lúp.
    rot = xoay món đồ (độ, dương = ngược chiều kim đồng hồ) trước khi đặt; `grip` vẫn ghi theo ảnh CHƯA xoay.
    Trả về (ảnh, nắp tay áo (rộng, tâm x), độ nới khung phía trên) cho Character.add_arm."""
    bent = arm.startswith("bent"); arm = load(arm)
    cup = load(piece) if isinstance(piece, str) else piece                    # piece = tên mảnh, hoặc 1 ảnh cảnh tự dựng sẵn (vd. đã đổi màu)
    if glass:
        al = (np.array(cup)[:, :, 3] > 0).astype(np.uint8)
        ff = cv2.copyMakeBorder(1 - al, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=1)       # 1 = trong suốt; loang từ viền ngoài để tìm phần "bên ngoài"
        cv2.floodFill(ff, None, (0, 0), 2)
        hole = ff[1:-1, 1:-1] == 1                                                       # trong suốt mà không thông ra ngoài = lỗ kín
        tint = Image.new("RGBA", cup.size, tuple(glass)); tint.putalpha(Image.fromarray((hole * glass[3]).astype(np.uint8)))
        tint.alpha_composite(cup); cup = tint
    if rot:
        w0, h0 = cup.size; a = math.radians(rot)
        dx, dy = grip[0] * w0 - w0 / 2, grip[1] * h0 - h0 / 2                 # điểm cầm tính từ tâm ảnh
        cup = cup.rotate(rot, resample=Image.BICUBIC, expand=True)
        grip = ((cup.width / 2 + dx * math.cos(a) + dy * math.sin(a)) / cup.width,       # điểm cầm trên ảnh đã xoay
                (cup.height / 2 - dx * math.sin(a) + dy * math.cos(a)) / cup.height)
    cup = cup.resize((int(cup.width * scale), int(cup.height * scale)), Image.LANCZOS)
    a = np.array(arm)[:, :, 3]
    if bent:                                                                  # tay gập: nắm tay nằm ở 20% bên PHẢI của mảnh
        ys, xs = np.where(a[:, int(arm.width * 0.80):] > 0); fx, fy = int(arm.width * 0.80 + xs.mean()), int(ys.mean())
        fist_box = (int(arm.width * 0.76), 0, arm.width, arm.height)
    else:                                                                     # tay duỗi: nắm tay nằm ở 20% phía DƯỚI của mảnh
        ys, xs = np.where(a[int(arm.height * 0.80):] > 0); fx, fy = int(xs.mean()), int(arm.height * 0.80 + ys.mean())
        fist_box = (0, int(arm.height * 0.76), arm.width, arm.height)
    px, py = int(fx - grip[0] * cup.width), int(fy - grip[1] * cup.height)
    x0, y0 = min(0, px), min(0, py); x1, y1 = max(arm.width, px + cup.width), max(arm.height, py + cup.height)
    out = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    if under:
        out.alpha_composite(cup, (px - x0, py - y0)); out.alpha_composite(arm, (-x0, -y0))
    else:
        out.alpha_composite(arm, (-x0, -y0)); out.alpha_composite(cup, (px - x0, py - y0))
    if fist_top and not under:                                                              # vẽ lại riêng phần nắm tay đè lên món đồ
        out.alpha_composite(arm.crop(fist_box), (fist_box[0] - x0, fist_box[1] - y0))
    cw, cx = capinfo(arm)
    return out, (cw, cx - x0), -y0


# ---------- "CHI TIẾT PHỤ": vật sống động ở lớp nền, không gắn lên người nhân vật (robot đứng kế, xe chạy ngang, con bọ bò...) ----------
# Người dùng rất thích kiểu này (2026-11-24) nên mỗi ngành có 1 cái. Cảnh tự vẽ trong draw_back()/draw_front() của nó, dùng 3 hàm dưới đây.
SIDE_PAD = 20                    # lề trong suốt quanh mảnh, chừa chỗ cho viền sticker


def side_sprite(name, h, flip=False, rot=0, px=13):
    """Mảnh `name` thu về chiều cao h (px khung hình), có thể lật ngang / xoay, rồi thêm viền trắng kiểu sticker cho đồng bộ với nhân vật."""
    im = load(name); k = h / im.height
    im = im.resize((max(1, round(im.width * k)), max(1, round(h))), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    pad = Image.new("RGBA", (im.width + 2 * SIDE_PAD, im.height + 2 * SIDE_PAD), (0, 0, 0, 0)); pad.alpha_composite(im, (SIDE_PAD, SIDE_PAD))
    return sticker(pad, px)


def on_floor(f, im, x, floor, lift=0.0, scale=1.0, rot=0.0, alpha=1.0, shadow=None):
    """Đặt 1 mảnh (đã qua side_sprite) ĐỨNG TRÊN SÀN: tâm ngang ở x, đáy mảnh chạm y = floor (lift = nhấc lên bao nhiêu px).
    shadow = màu bóng dưới chân (None = không vẽ bóng). Xoay quanh tâm mảnh."""
    if scale <= 0.02 or alpha <= 0.02:
        return
    if shadow:
        rx = (im.width - 2 * SIDE_PAD) * scale * 0.46 * max(0.3, 1 - lift / 260)
        ImageDraw.Draw(f).ellipse((x - rx, floor - 12, x + rx, floor + 6), fill=tuple(shadow) + (255,))
    cy = floor + SIDE_PAD * scale - im.height * scale / 2 - lift
    paste(f, im, x, cy, scale, rot, alpha)


def smoke(f, x, y, t, color=(120, 124, 132)):
    """Khói vẽ bằng code: 3 cụm tròn xám nối nhau bay lên từ (x, y), càng lên càng to và mờ dần, lặp lại mỗi 1.2 giây."""
    lay = Image.new("RGBA", (220, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(3):
        u = (t / 1.2 + i / 3) % 1.0                                      # 0 = vừa bốc lên, 1 = tan hết
        r = 14 + 26 * u; cx = 110 + 18 * math.sin(2 * math.pi * (u + i / 3)); cy = 240 - 210 * u
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color + (int(210 * (1 - u) ** 1.3),))
    put(f, lay, x - 110, y - 240)


def stick_arm(g=0.40, hide=50):
    """Tay phải cầm que = mảnh tay nắm đấm có sẵn (armR_fist) + cây que acc_pointer đặt SAU nắm tay, thò ra phía dưới (g = cỡ que,
    hide = phần que giấu sau nắm tay). Trả về (ảnh, nắp tay áo, ĐẦU QUE (x, y) trên ảnh) – đầu que là chỗ treo đồ (lồng đèn)."""
    fist, stick = load("armR_fist"), load("acc_pointer")
    stick = stick.resize((int(stick.width * g), int(stick.height * g)), Image.LANCZOS)
    a = np.array(fist)[int(fist.height * 0.80):, :, 3]
    cx = int(np.where(a > 0)[1].mean()); top = fist.height - hide
    arm = Image.new("RGBA", (max(fist.width, cx + stick.width), top + stick.height), (0, 0, 0, 0))
    arm.alpha_composite(stick, (cx - stick.width // 2, top)); arm.alpha_composite(fist, (0, 0))
    return arm, capinfo(fist), (cx, top + stick.height - stick.width // 2)


def fit_font(path, text, size, max_w):
    """Font to nhất (không quá `size`) để dòng chữ vừa bề ngang max_w."""
    while size > 14 and font(path, size).getlength(text) > max_w:
        size -= 1
    return font(path, size)


# Thẻ có 2 hình (đánh dấu cell="tl" cho hình thứ nhất, cell="br" cho hình thứ hai): tự xếp CHÉO và TÁCH HẲN nhau bằng 1 khe rõ.
# Người dùng chê 2 hình "chạm mép" nhau (cổng logic đè sát lên laptop): hoặc tách hẳn ra, hoặc chồng hẳn lên nhau (kiểu dx/dy tự đặt).
PAIR_GAP = 18                    # khe giữa 2 hình (px)


def place_pair(card, icons, box):
    """Xếp 2 hình cùng chiều cao vào ô `box`: hình 1 ở trên-trái, hình 2 ở dưới-phải. Thử 2 kiểu rồi lấy kiểu cho hình TO hơn:
      · cạnh nhau, so le dọc  (hình 1 nhích lên, hình 2 hạ xuống) – hợp với 2 hình gần vuông;
      · trên dưới, so le ngang (hình 2 lệch sang phải)             – hợp với hình dẹt (router, switch, cảm biến).
    Phần trên cùng của ô (9%) để trống cho nhãn "GHẾ k/n" ở góc thẻ."""
    x0, y0, x1, y1 = box; bw, bh = x1 - x0, y1 - y0
    top = 0.09 * bh; uh = bh - top                                      # vùng dùng được theo chiều dọc
    ims = [load(ic["piece"]) for ic in icons]; aa = [im.width / im.height for im in ims]
    h_side = min(0.56 * uh, (bw - PAIR_GAP) / (aa[0] + aa[1]))          # cạnh nhau: tổng bề ngang 2 hình + khe phải vừa ô
    h_stack = min((uh - PAIR_GAP) / 2, 0.80 * bw / max(aa))             # trên dưới: tổng chiều cao 2 hình + khe phải vừa ô
    h = max(h_side, h_stack)
    ims = [im.resize((max(1, int(im.width * h / im.height)), max(1, int(h))), Image.LANCZOS) for im in ims]
    a, b = ims
    if h_side >= h_stack:
        gx = x0 + (bw - (a.width + PAIR_GAP + b.width)) / 2             # cả cụm nằm giữa ô theo chiều ngang
        shift = min(uh - h, 0.42 * h)                                   # so le dọc: hình 2 thấp hơn hình 1 bấy nhiêu
        gy = y0 + top + (uh - (h + shift)) / 2
        put(card, a, gx, gy); put(card, b, gx + a.width + PAIR_GAP, gy + shift)
    else:
        shift = min(bw - max(a.width, b.width), 0.30 * bw)              # so le ngang: hình 2 lệch phải bấy nhiêu
        gw = max(a.width, shift + b.width)
        gx = x0 + (bw - gw) / 2; gy = y0 + top + (uh - (2 * h + PAIR_GAP)) / 2
        put(card, a, gx, gy); put(card, b, gx + gw - b.width, gy + h + PAIR_GAP)


def place_icons(card, icons, box):
    """Vẽ các hình minh hoạ vào ô `box` (x0, y0, x1, y1) của thẻ. Mỗi hình = tên mảnh hoặc dict(piece, h, dx, dy, flip):
    h = chiều cao so với ô (mặc định 0.66), dx/dy = lệch so với tâm ô (tính theo bề ngang/cao của ô).
    Hai hình cùng có khoá `cell` → xếp tự động bằng place_pair (tách hẳn nhau)."""
    if len(icons) == 2 and all(isinstance(ic, dict) and "cell" in ic for ic in icons):
        return place_pair(card, icons, box)
    x0, y0, x1, y1 = box; bw, bh = x1 - x0, y1 - y0
    for ic in icons:
        ic = dict(piece=ic) if isinstance(ic, str) else ic
        im = load(ic["piece"])
        s = min(ic.get("h", 0.66) * bh / im.height, 0.90 * bw / im.width)
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
        if ic.get("flip"): im = im.transpose(Image.FLIP_LEFT_RIGHT)
        put(card, im, x0 + bw / 2 + ic.get("dx", 0) * bw - im.width / 2, y0 + bh / 2 + ic.get("dy", 0) * bh - im.height / 2)


class NganhScene(SceneBase):
    # ---- dữ liệu mỗi cảnh ngành khai báo lại
    BG = "bg_office"             # mảnh ảnh nền (đã qua cut.py, mode full)
    ROOM_SCALE = 0.80            # căn phòng trong ảnh nền (tường, sàn, bàn ghế, máy tính) thu nhỏ còn bấy nhiêu (0.70 bị chê nhỏ quá)
    BOARD_SCALE = 1.07           # cái bảng (TV / màn chiếu) phóng to bấy nhiêu lần so với ảnh gốc; theo chiều dọc bảng tự nằm GIỮA
                                 # mép trên khung hình và mép trên của đồ đạc bên dưới (màn hình máy tính / laptop)
    BASE_Y = 918                 # sau khi thu nhỏ, mép trên của len chân tường được đặt ở độ cao này (giống nhau ở mọi cảnh ngành)
    MAJOR = "TÊN NGÀNH"          # tên ngành viết hoa (thanh tiêu đề trên mặt trắng)
    COLOR = SKYBLUE              # màu của hội (giống màu ở cảnh Bản đồ)
    BOARD = []                   # nội dung trên mặt trắng, theo thứ tự xuất hiện. Mỗi mục: dict(line, at, kind, ...):
                                 #   line = id câu thoại | at = phần lời đã đọc lúc mục hiện ra (0 = ngay đầu câu)
                                 #   kind "chip": text[, icon]          → nhãn nhỏ (học gì)
                                 #   kind "job":  title, desc, icons    → thẻ job to (1 "ghế")
                                 #   kind "mini": title, icons          → thẻ job nhỏ, các thẻ mini của cùng 1 câu xếp thành 1 hàng
                                 #   kind "info": như "job" nhưng KHÔNG phải ghế (không có nhãn GHẾ) – thẻ thông tin
                                 #   kind "tile": như "mini" nhưng KHÔNG phải ghế – ô hình + chữ (vd. nơi tuyển dụng)
                                 #   kind "meter": text, pct[, icon]    → thanh phần trăm; các meter của cùng 1 câu xếp chồng từ trên xuống
                                 #   (title / desc của thẻ: dấu | = tự chọn chỗ xuống dòng, để không cắt đôi 1 từ ghép như "khoa học")
                                 #   kind "say":  side "L"/"R", text    → bong bóng thoại
                                 #   kind "pic":  piece, x, y, h        → 1 hình rời (x, y, h tính theo vùng nội dung)
                                 # Sang câu có nội dung mới thì nội dung của câu trước trượt lên rồi biến mất.
    WALL = []                    # đồ treo tường phía sau nhân vật: dict(piece, cx, cy, h, line, at)
    LOOKS = [dict(head=[], body=[])]     # các bộ phụ kiện (xem rig.overlay). Bộ đầu mặc từ đầu cảnh; bộ sau có thêm line + at = lúc đổi
                                 # (đổi bộ = nháy trắng 1 nhịp; thêm hop=True thì kèm 1 cú nhảy nhẹ). Khoá tuỳ chọn: right = tay phải cầm que,
                                 # left / right_hold = món tay trái / tay phải cầm riêng cho bộ đó
    COFFEE = False               # True = tay trái cầm ly (mảnh it_mug) suốt cảnh
    LEFT_HOLD = None             # tay trái cầm món khác suốt cảnh: dict(piece, scale, grip, fist_top, glass, rot, arm) – tham số của cup_arm
    RIGHT_HOLD = None            # tay PHẢI (duỗi) cầm 1 món đồ suốt cảnh: dict(piece, scale, grip, rot, rest) – tham số của cup_arm + góc nghỉ `rest`.
                                 # Tay phải là tay làm điệu bộ nên món đồ được giơ lên lắc ("show"), đưa ra chỉ bảng ("point_screen")...
                                 # (vd. kính lúp) + tuỳ chọn `ang` = góc của cả cánh tay (âm = dang ra ngoài; mặc định 0)
    FLOOR = "extend"             # phần sàn còn thiếu phía dưới sau khi thu nhỏ phòng: "extend" = kéo dài hàng điểm ảnh cuối (chân bàn dài
                                 # tiếp xuống); "plain" = tô 1 màu sàn (dùng khi sàn có vân/đường kẻ, kéo dài sẽ thành sọc dọc)
    DECOR = []                   # đồ đặt sẵn trên nền (đứng yên): dict(piece, cx, base, h) – vd. tách cà phê trên bàn
    HOLD = None                  # dict(piece, h): vật treo ở ĐẦU QUE mỗi khi tay phải đang là tay cầm que "armR_stick" (vd. lồng đèn).
                                 # Bộ phụ kiện nào trong LOOKS có `right=dict(piece="armR_stick", ang=...)` thì tay phải buông được thay bằng tay cầm que.
    HOP, HOP_H = 0.46, 95        # cú nhảy nhẹ lúc đổi phụ kiện giữa cảnh: dài bao nhiêu giây, cao bao nhiêu px
    BALANCE = True               # chia dòng CÂN cho mô tả job và tên thẻ nhỏ (không để dòng cuối lẻ 1–2 chữ). Ba cảnh của hội viết phần mềm
                                 # đặt False để giữ nguyên cách ngắt dòng của bản người dùng đã duyệt.
    TITLE_SIZE, DESC_SIZE = 56, 36    # cỡ chữ tên job / mô tả – CỐ ĐỊNH cho mọi thẻ (tên dài thì xuống dòng chứ không thu chữ) để các thẻ đồng bộ

    # ---- thiết lập chung của mọi cảnh ngành
    SYL = 0.22                   # tốc độ đọc đo từ voice INTRO – dùng khi cảnh chưa có voice
    CHAR_SCALE, CHAR_X, FEET_Y = 0.87, 430, 990      # GIỐNG NHAU ở mọi cảnh ngành: lúc quẹt tay đổi nền nhân vật phải đứng nguyên chỗ
    MARGIN_X, MARGIN_Y = 50, 32  # lề từ mép mặt trắng tới nội dung
    HEAD_H, HEAD_GAP = 66, 30    # thanh tên ngành + khe bên dưới (mọi loại nội dung đều cách thanh tên ngành đúng khe này)
    CARD_INSET = 26              # thẻ job thu vào so với 2 mép vùng nội dung
    POSES = dict(scenelib.POSES,
        point_screen=dict(arms=[dict(piece="armL_hang", sh="L"), dict(piece="armR_point", sh="R", ang=116, wig=2, spd=9, front=True)]),
        # ăn mừng 1 tay (tay kia có thể đang cầm đồ): tay gập đặt chéo vai phải, giơ nắm đấm
        cheer=dict(arms=[dict(piece="armL_hang", sh="L"), dict(piece="bentL_fist", sh="R", ang=95, wig=6, spd=12, front=True)]),
        # Trong các cảnh ngành KHÔNG dáng tay nào kèm cú nhảy (người dùng: "jump quá nhiều"): "cheer" và "yeah" chỉ giơ nắm đấm.
        yeah=dict(scenelib.POSES["yeah"], jump=0))

    def __init__(self, light=False):
        self.HEAD_WEAR, self.BODY_WEAR = self.LOOKS[0].get("head", []), self.LOOKS[0].get("body", [])
        self.left_hold = self.LEFT_HOLD or (dict(piece="it_mug", scale=1.30, grip=(0.13, 0.55)) if self.COFFEE else None)
        if self.left_hold:
            # front=True: tay cầm đồ vẽ sau cùng nên nằm TRÊN tay kia và trên thân (người dùng chê ly bị tay phải che)
            self.POSES = with_arm(self.POSES, "L", top=True, piece="armL_coffee", ang=self.left_hold.get("ang", 0), wig=1.2, spd=2.4, front=True)
        if self.RIGHT_HOLD:
            self.SWIPE_REST = self.RIGHT_HOLD.get("rest", 30)
            self.POSES = hold_right(self.POSES, self.SWIPE_REST); self.SWIPE_ARM = "armR_hold"
        super().__init__(light)

    # ---- chuẩn bị 1 lần
    def setup(self):
        # Nền = căn phòng THU NHỎ + cái bảng (TV / màn chiếu) GIỮ NGUYÊN CỠ đặt chồng lên.
        # Người dùng chê bàn ghế trong ảnh nền to quá, muốn thu nhỏ; nhưng thu cả ảnh thì bảng cũng nhỏ theo, không đủ chỗ cho nội dung
        # → tách bảng ra khỏi ảnh bằng code, thu nhỏ phần còn lại, rồi dán bảng (cỡ gốc) lên trên.
        bg = np.array(load(self.BG).convert("RGB").resize((W, H), Image.LANCZOS))
        self.bg = self.compose_room(bg)
        x0, y0, x1, y1 = self.area = find_board(np.array(self.bg.convert("RGB")), self.MARGIN_X, self.MARGIN_Y)    # vùng nội dung trên mặt trắng (dò trên nền ĐÃ dựng)
        self.zone = (x0, y0 + self.HEAD_H + self.HEAD_GAP, x1, y1)                      # phần dưới thanh tên ngành
        by = {r["id"]: r for r in self.rows}
        when = lambda it: by[it["line"]]["cut"](it["at"]) if it.get("at") else by[it["line"]]["t0"] + 0.12

        # Các bộ phụ kiện: (thời điểm bắt đầu mặc, nhân vật, bảng dáng tay của bộ đó). Tay cầm ly / tay cầm que được thêm vào mọi bộ.
        self.looks = [(-1e9, self.char, self.POSES)]; look_defs = [self.LOOKS[0]]
        for L in self.LOOKS[1:]:
            if L["line"] in by:
                poses = with_arm(self.POSES, "R", **L["right"]) if L.get("right") else self.POSES     # bộ này tay phải cầm que
                self.looks.append((when(L), Character(self.CHAR_SCALE, head_wear=L.get("head", []), body_wear=L.get("body", [])), poses))
                look_defs.append(L)
                self.sound(self.looks[-1][0], "pop_big", rate=1.25)
        self.look_defs = look_defs                                      # khai báo của từng bộ (motion() cần biết bộ nào có hop)
        if self.left_hold:
            # Bộ phụ kiện nào có khoá `left` thì tay trái của bộ đó cầm món riêng (vd. đổi từ tấm wafer sang con chip giữa cảnh);
            # không có thì cầm món chung của cảnh. Các món trong 1 cảnh phải dùng CÙNG kiểu tay (`arm`) và cùng góc `ang`.
            for (_, ch, _), L in zip(self.looks, look_defs):
                hold = {k: v for k, v in (L.get("left") or self.left_hold).items() if k != "ang"}   # `ang` = góc cả cánh tay (dùng trong POSES), không phải của cup_arm
                im, cap, oy = cup_arm(**hold)
                factor = sB if hold.get("arm", "bentL_fist").startswith("bent") else sA   # mảnh tay gập / tay duỗi có hệ số cỡ khác nhau
                ch.add_arm("armL_coffee", im, cap, factor, oy)
        if self.RIGHT_HOLD:
            # Tay phải (duỗi) cầm món đồ ở đầu tay; bộ phụ kiện nào có khoá `right_hold` thì đổi sang món riêng của bộ đó (wafer → con chip)
            for (_, ch, _), L in zip(self.looks, look_defs):
                hold = {k: v for k, v in (L.get("right_hold") or self.RIGHT_HOLD).items() if k != "rest"}
                im, cap, oy = cup_arm(arm="armR_fist", **hold)
                ch.add_arm("armR_hold", im, cap, sA, oy)
        if any(L.get("right") for L in self.LOOKS):
            im, cap, tip = stick_arm()
            for _, ch, _ in self.looks: ch.add_arm("armR_stick", im, cap, sA)
            sp = self.char.arms["armR_stick"]; f = sA * self.char.k
            self.stick_tip = (tip[0] * f - sp.pivot[0], tip[1] * f - sp.pivot[1])       # đầu que so với vai (lúc tay buông thẳng)
        if self.HOLD:
            im = load(self.HOLD["piece"]); k = self.HOLD["h"] / im.height
            self.held = Sprite(im, (im.width / 2, 0), k)                # vật treo: neo ở giữa cạnh trên (móc treo)

        # Thanh tên ngành
        f = font(FONT_CARD, 36); hw = int(f.getlength(self.MAJOR)) + 64
        self.head = make_card([self.MAJOR], hw, self.HEAD_H, self.COLOR, (255, 255, 255), 36, shadow=5)
        self.head_pos = ((x0 + x1) / 2, y0 + self.HEAD_H / 2)
        self.t_head = self.rows[0]["t0"] - 0.15
        self.sound(self.t_head + 0.05, "pop_big", rate=0.9)

        # Nội dung: gom các mục theo câu thoại thành từng "trang"; mỗi trang tự dàn các mục của nó
        self.pages = []
        for it in self.BOARD:
            if it["line"] not in by:
                continue                                                # câu này không được dựng (chạy --lines)
            if not self.pages or self.pages[-1]["line"] != it["line"]:
                self.pages.append(dict(line=it["line"], items=[]))
            self.pages[-1]["items"].append(dict(it, t=when(it)))
        seats = [it for pg in self.pages for it in pg["items"] if it["kind"] in ("job", "mini")]    # mỗi job = 1 "ghế", đánh số theo thứ tự
        for k, it in enumerate(seats, 1):
            it["tag"] = f"GHẾ {k}/{len(seats)}"
        for pg in self.pages:
            pg["t0"] = min(it["t"] for it in pg["items"])
        for i, pg in enumerate(self.pages):
            pg["t1"] = self.pages[i + 1]["t0"] - 0.05 if i + 1 < len(self.pages) else 1e9     # lúc trang này bị dọn đi
            self.layout(pg)
            n_chip = 0
            for it in pg["items"]:                                      # tiếng: nhãn nhỏ "pop" cao dần, thẻ lớn "pop_big"
                if it["kind"] == "chip":
                    self.sound(it["t"] + 0.05, "pop", rate=0.9 + 0.07 * n_chip); n_chip += 1
                else:
                    self.sound(it["t"] + 0.05, it.get("sfx", "pop_big"), rate=it.get("rate", 1.0))

        # Đồ treo tường
        self.wall = []
        for wl in self.WALL:
            if wl["line"] in by:
                im = load(wl["piece"]); s = wl["h"] / im.height
                self.wall.append(dict(wl, t=when(wl), im=im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)))

    def compose_room(self, bg):
        """Từ ảnh nền gốc (mảng RGB đúng khung hình) dựng nền của cảnh: phòng thu nhỏ ROOM_SCALE lần + bảng cỡ gốc. Các bước:
        1) BẢNG = cụm điểm KHÁC màu tường có chứa mặt trắng lớn nhất (gồm cả viền TV / hộp cuốn màn chiếu) → cắt thành ảnh riêng.
        2) PHÒNG = ảnh gốc đã tô vùng bảng bằng màu tường (+ đồ đặt thêm DECOR, vd. tách cà phê trên bàn).
        3) Thu nhỏ phòng; đặt sao cho len chân tường nằm ở BASE_Y và cụm đồ đạc nằm giữa phía dưới bảng. Chỗ thiếu quanh ảnh được kéo dài
           từ các mép của nó (mép trái/phải/trên chỉ có tường, len tường, sàn màu phẳng; mép dưới là sàn + chân bàn nên chân bàn dài tiếp xuống).
        4) Dán bảng lên trên: phóng BOARD_SCALE lần, căn giữa theo chiều dọc giữa mép trên khung hình và mép trên của đồ đạc."""
        wall = np.median(bg[12:60, 12:220].reshape(-1, 3), axis=0)                      # màu tường (góc trên-trái luôn là tường trống)
        diff = (np.abs(bg.astype(int) - wall).max(axis=2) > 30).astype(np.uint8)        # 1 = không phải tường
        white = (bg.min(axis=2) > 243).astype(np.uint8)
        n, lab, st, cen = cv2.connectedComponentsWithStats(white)
        wc = cen[1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))]                          # tâm mặt trắng lớn nhất
        n, lab, st, _ = cv2.connectedComponentsWithStats(diff)
        bid = lab[int(wc[1]), int(wc[0])]; bx, by, bw, bh = (int(v) for v in st[bid][:4])
        mask = (lab == bid).astype(np.uint8)
        board = np.dstack([bg[by:by + bh, bx:bx + bw], mask[by:by + bh, bx:bx + bw] * 255])
        room = bg.copy(); room[cv2.dilate(mask, np.ones((9, 9), np.uint8)) > 0] = wall
        room = Image.fromarray(room).convert("RGBA")
        for dc in self.DECOR:                                           # đồ đặt sẵn trong phòng (toạ độ theo ảnh gốc): cx = tâm ngang, base = đáy, h = cao
            im = load(dc["piece"]); k = dc["h"] / im.height
            im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
            put(room, im, dc["cx"] - im.width / 2, dc["base"] - im.height)
        room = np.array(room.convert("RGB"))
        base = int(np.argmax(diff[:, 30]))                                              # len chân tường: hàng đầu tiên khác màu tường ở sát mép trái
        furn = diff[by + bh + 12:base - 6]                                              # dải giữa đáy bảng và len tường: chỉ có đồ đạc
        cols = np.where(furn.any(axis=0))[0]; rows = np.where(furn.any(axis=1))[0]
        fx = (cols.min() + cols.max()) / 2 if len(cols) else W / 2                      # tâm ngang của cụm đồ đạc
        ftop = by + bh + 12 + (rows.min() if len(rows) else 0)                          # mép trên của đồ đạc (trên ảnh gốc)
        sc = self.ROOM_SCALE; small = cv2.resize(room, (round(W * sc), round(H * sc)), interpolation=cv2.INTER_AREA)
        ox, oy = round(bx + bw / 2 - fx * sc), round(self.BASE_Y - base * sc)           # góc trái-trên của phòng thu nhỏ trên khung hình
        PAD = 1400
        if self.FLOOR == "plain":                                                       # phía dưới tô 1 màu sàn (trung vị của mấy hàng cuối)
            floor = [int(v) for v in np.median(small[-8:].reshape(-1, 3), axis=0)]
            big = cv2.copyMakeBorder(small, PAD, 0, PAD, PAD, cv2.BORDER_REPLICATE)
            big = cv2.copyMakeBorder(big, 0, PAD, 0, 0, cv2.BORDER_CONSTANT, value=floor)
        else:
            big = cv2.copyMakeBorder(small, PAD, PAD, PAD, PAD, cv2.BORDER_REPLICATE)
        out = Image.fromarray(big[PAD - oy:PAD - oy + H, PAD - ox:PAD - ox + W]).convert("RGBA")
        bim = Image.fromarray(board, "RGBA")
        nw, nh = round(bw * self.BOARD_SCALE), round(bh * self.BOARD_SCALE)               # bảng phóng to quanh trục giữa của nó...
        nx = min(round(bx + bw / 2 - nw / 2), W - 22 - nw)                              # ...nhưng mép phải cách mép khung ít nhất 22px
        ny = round((oy + ftop * sc - nh) / 2)                                           # nằm giữa mép trên khung hình và mép trên đồ đạc (sau khi thu nhỏ)
        put(out, bim.resize((nw, nh), Image.LANCZOS), nx, ny)
        return out

    # ---- dựng ảnh + vị trí cho các mục của 1 trang
    def layout(self, pg):
        x0, y0, x1, y1 = self.zone; zw, zh = x1 - x0, y1 - y0
        items = pg["items"]
        chips = [it for it in items if it["kind"] == "chip"]
        if chips:                                                       # nhãn nhỏ: xếp tràn dòng, cả khối nằm giữa vùng
            GAP, VGAP = 30, 44                                            # khe ngang giữa các nhãn, khe dọc giữa 2 hàng
            width = lambda row: sum(it["im"].width for it in row) + GAP * (len(row) - 1)
            def split(items, k):                                        # mọi cách cắt `items` thành k hàng liên tiếp
                if k == 1: return [[items]]
                return [[items[:i]] + rest for i in range(1, len(items) - k + 2) for rest in split(items[i:], k - 1)]
            # Cỡ chuẩn: chữ 46, nhãn cao 104 (người dùng chê nhãn nhỏ). Chỉ khi cả khối KHÔNG vừa vùng nội dung mới thu dần cỡ chữ.
            for fs in range(46, 27, -2):
                CH = round(104 * fs / 46)
                for it in chips:
                    f = font(FONT_CARD, fs); tw = int(f.getlength(it["text"])); iw = round(94 * fs / 46) if it.get("icon") else 0
                    im = make_card([], tw + 80 + iw, CH, (255, 255, 255), NAVY, 10)     # lề 2 bên chữ rộng 40px → nhãn dài, thoáng
                    if iw: place_icons(im, [dict(piece=it["icon"], h=0.74)], (22, 0, 22 + iw, CH))
                    ImageDraw.Draw(im).text((40 + iw, CH / 2), it["text"], font=f, fill=NAVY + (255,), anchor="lm")
                    it["im"] = im
                # Chia hàng (giữ nguyên thứ tự): thử 1 hàng, 2 hàng...; với mỗi số hàng chọn cách cắt mà hàng DÀI NHẤT là ngắn nhất
                # (các hàng dài gần bằng nhau); dừng ở số hàng đầu tiên mà mọi hàng đều vừa bề ngang vùng nội dung.
                for k in range(1, len(chips) + 1):
                    rows = min(split(chips, k), key=lambda rs: max(width(r) for r in rs))
                    if max(width(r) for r in rows) <= zw: break
                if len(rows) * CH + (len(rows) - 1) * VGAP <= zh - 20: break            # vừa cả chiều dọc → xong
            # khối nhãn hạ xuống một chút so với tên ngành (tối đa 30px) để cân giữa tên ngành và đáy bảng – sát quá bị chê "lệch lên trên"
            y = y0 + min(30, (zh - len(rows) * CH - (len(rows) - 1) * VGAP) / 2)
            for row in rows:
                x = x0 + (zw - sum(it["im"].width for it in row) - GAP * (len(row) - 1)) / 2
                for it in row:
                    it["pos"] = (x + it["im"].width / 2, y + CH / 2); x += it["im"].width + GAP
                y += CH + VGAP
        minis = [it for it in items if it["kind"] in ("mini", "tile")]
        if minis:                                                       # thẻ job nhỏ: xếp 1 hàng ngang; trong mỗi thẻ, hình + tên gom thành 1 cụm căn giữa thẻ
            GAP = 26; ins = self.CARD_INSET
            mw = int((zw - 2 * ins - GAP * (len(minis) - 1)) / len(minis)); mh = zh - 14
            f = font(FONT_CARD, 33); ICON_H, STEP, SP = int(mh * 0.40), 41, 18      # cao hình, cách dòng chữ, khe giữa hình và chữ
            for i, it in enumerate(minis):
                im = make_card([], mw, mh, (255, 255, 255), NAVY, 10, shadow=6)
                lines = it["title"].split("|") if "|" in it["title"] else wrap(it["title"], f, mw - 34, balance=self.BALANCE)
                group = ICON_H + SP + len(lines) * STEP                 # chiều cao cả cụm hình + chữ
                top = (mh - group) / 2 + (12 if it.get("tag") else 0)   # +12: nhường chỗ cho nhãn GHẾ ở góc trên
                place_icons(im, [dict(piece=ic, h=1.0) if isinstance(ic, str) else ic for ic in it["icons"]], (24, int(top), mw - 24, int(top) + ICON_H))
                d = ImageDraw.Draw(im)
                for j, ln in enumerate(lines):
                    d.text((mw / 2, top + ICON_H + SP + STEP / 2 + j * STEP), ln, font=f, fill=NAVY + (255,), anchor="mm")
                if it.get("tag"): self.tag(im, it["tag"])
                it["im"], it["pos"] = im, (x0 + ins + i * (mw + GAP) + mw / 2, y0 + mh / 2)
        for it in items:
            if it["kind"] in ("job", "info"):                           # thẻ to: hình bên trái, tên + 1 câu mô tả bên phải
                cw, chh = zw - 2 * self.CARD_INSET, zh - 14            # thẻ nhỏ hơn vùng nội dung một chút, cách đều 2 mép
                im = make_card([], cw, chh, (255, 255, 255), NAVY, 10, shadow=8)
                iw = int(cw * 0.30)
                place_icons(im, it["icons"], (26, 44, 26 + iw, chh - 26))
                d = ImageDraw.Draw(im); tx, tw = 26 + iw + 30, cw - (26 + iw + 30) - 30
                ft = font(FONT_CARD, self.TITLE_SIZE); fd = font(FONT_SUB, self.DESC_SIZE)
                if "|" in it["title"]:                                  # người viết tự chọn chỗ xuống dòng
                    tl = it["title"].split("|")
                else:
                    tl = wrap(it["title"], ft, tw)                      # tên job: cỡ chữ cố định, dài quá thì xuống dòng
                    if len(tl) > 2: ft = fit_font(FONT_CARD, max(tl, key=len), self.TITLE_SIZE - 10, tw); tl = wrap(it["title"], ft, tw)
                lines = it["desc"].split("|") if "|" in it["desc"] else wrap(it["desc"], fd, tw, balance=self.BALANCE)
                TS, DS = ft.size * 1.18, self.DESC_SIZE * 1.28          # cách dòng của tên job / mô tả
                block = len(tl) * TS + 12 + len(lines) * DS
                ty = (chh - block) / 2 + 10                             # cả khối chữ nằm giữa thẻ theo chiều dọc
                for j, ln in enumerate(tl):
                    d.text((tx, ty + TS / 2 + j * TS), ln, font=ft, fill=NAVY + (255,), anchor="lm")
                for j, ln in enumerate(lines):
                    d.text((tx, ty + len(tl) * TS + 12 + DS / 2 + j * DS), ln, font=fd, fill=GRAY + (255,), anchor="lm")
                if it.get("tag"): self.tag(im, it["tag"])
                it["im"], it["pos"] = im, (x0 + zw / 2, y0 + chh / 2)
            elif it["kind"] == "say":                                   # bong bóng thoại: bên trái ở trên, bên phải ở dưới
                bw, bh = int(zw * 0.60), int(zh * 0.44); left = it["side"] == "L"
                tint = mix(ORANGE if left else SKYBLUE, 0.22)
                im = Image.new("RGBA", (bw + 8, bh + 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
                tail = [(70, bh - 6), (40, bh + 30), (120, bh - 6)] if left else [(bw - 70, bh - 6), (bw - 40, bh + 30), (bw - 120, bh - 6)]
                d.polygon(tail, fill=tint + (255,), outline=OUTLINE + (255,), width=5)
                im.alpha_composite(make_card([], bw, bh, tint, NAVY, 10, shadow=0))
                d.polygon([(tail[0][0] + (6 if left else -6), bh - 8), tail[1], (tail[2][0] - (6 if left else -6), bh - 8)], fill=tint + (255,))   # xoá nét viền chỗ nối đuôi
                fs = it.get("size", 32)                                  # cỡ chữ tối đa của bong bóng (câu ngắn thì đặt to hơn)
                f = fit_font(FONT_CARD, max(wrap(it["text"], font(FONT_CARD, fs), bw - 50), key=len), fs, bw - 50)
                lines = wrap(it["text"], f, bw - 50, balance="size" in it)       # bong bóng tự đặt cỡ chữ thì chia dòng cho cân
                for j, ln in enumerate(lines):
                    d.text((bw / 2, bh / 2 + (j - (len(lines) - 1) / 2) * f.size * 1.25), ln, font=f, fill=NAVY + (255,), anchor="mm")
                it["im"] = im
                it["pos"] = (x0 + im.width / 2, y0 + im.height / 2) if left else (x1 - im.width / 2, y1 - im.height / 2 + 14)
            elif it["kind"] == "meter":                                 # thanh phần trăm: hình + nhãn + thanh tô màu + con số
                group = [o for o in items if o["kind"] == "meter"]; n, k = len(group), [o is it for o in group].index(True)
                VG = 18; cw = zw - 2 * self.CARD_INSET; mh = int((zh - 14 - VG * (n - 1)) / n)
                im = make_card([], cw, mh, (255, 255, 255), NAVY, 10, shadow=6)
                ix = 150 if it.get("icon") else 34
                if it.get("icon"): place_icons(im, [dict(piece=it["icon"], h=0.74)], (22, 0, 138, mh))
                d = ImageDraw.Draw(im); fl, fp = font(FONT_CARD, 38), font(FONT_CARD, 46)
                d.text((ix, mh * 0.30), it["text"], font=fl, fill=NAVY + (255,), anchor="lm")
                bx0, bx1, by0, by1 = ix, cw - 170, int(mh * 0.56), int(mh * 0.56) + 36
                d.rounded_rectangle((bx0, by0, bx1, by1), 18, fill=(226, 230, 240, 255), outline=OUTLINE + (255,), width=4)       # rãnh
                d.rounded_rectangle((bx0, by0, bx0 + (bx1 - bx0) * it["pct"] / 100, by1), 18, fill=self.COLOR + (255,), outline=OUTLINE + (255,), width=4)
                d.text((cw - 34, (by0 + by1) / 2), f"{it['pct']}%", font=fp, fill=self.COLOR + (255,), anchor="rm")
                it["im"], it["pos"] = im, (x0 + zw / 2, y0 + k * (mh + VG) + mh / 2)
            elif it["kind"] == "pic":                                   # hình rời
                im = load(it["piece"]); s = it["h"] * zh / im.height
                it["im"] = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
                it["pos"] = (x0 + it["x"] * zw, y0 + it["y"] * zh)

    def tag(self, card, text):
        """Nhãn "GHẾ k/n" ở góc trên-trái của thẻ job (job = cái ghế bạn sẽ ngồi)."""
        t = make_card([text], 148, 44, self.COLOR, (255, 255, 255), 25, shadow=0)
        card.alpha_composite(t, (16, 14))

    def row(self, line):
        """Dòng thoại số `line` (None nếu đang chạy --lines mà không dựng dòng đó) – các "chi tiết phụ" lấy mốc thời gian từ đây."""
        return next((r for r in self.rows if r["id"] == line), None)

    # ---- nhân vật: bộ phụ kiện theo thời gian + loé trắng lúc đổi
    def character(self, t):
        ch = self.looks[0][1]
        for tl, c, _ in self.looks:
            if t >= tl: ch = c
        return ch

    def poses_at(self, t):
        poses = self.looks[0][2]
        for tl, _, p in self.looks:
            if t >= tl: poses = p
        return poses

    def draw_held(self, layer, ch, st, t):
        """Treo vật HOLD (lồng đèn) vào đầu que nếu tay phải đang cầm que. Đầu que = vai + (vectơ đầu que xoay theo góc tay);
        vật treo luôn rủ thẳng xuống và đung đưa nhẹ. Vẽ lên lớp nhân vật nên được viền sticker, nhảy/co giãn cùng nhân vật."""
        if not self.HOLD:
            return
        for piece, side, ang in st["back"] + st["front"]:
            if piece == "armR_stick":
                a = math.radians(ang); dx, dy = self.stick_tip; sx, sy = ch.last_shoulder["R"]
                tip = (sx + dx * math.cos(a) + dy * math.sin(a), sy - dx * math.sin(a) + dy * math.cos(a))     # xoay ngược chiều kim đồng hồ quanh vai
                self.held.draw(layer, tip, 5.0 * math.sin(2.4 * t))

    def motion(self, t):
        m = super().motion(t)
        # Đổi phụ kiện / đồ cầm tay giữa cảnh: mặc định chỉ "blink" = SAO VÀNG lấp lánh 2 bên người, nhân vật đứng yên, KHÔNG loé trắng
        # (người dùng: "blink là có ngôi sao vàng là đủ rồi"). Bộ nào khai báo hop=True trong LOOKS thì là màn đổi đồ đầy đủ: NHẢY NHẸ tại chỗ +
        # loé trắng ở đỉnh cú nhảy + sao (chỉ dùng cho màn đeo băng đô Việt Nhật – người dùng chê "jump quá nhiều": lúc đọc qua các ghế và
        # lúc đổi wafer ↔ chip không được nhảy).
        for (tl, _, _), L in zip(self.looks[1:], self.look_defs[1:]):
            u = t - (tl - self.HOP / 2)                                 # u = giây kể từ lúc bật nhảy; lên tới đỉnh đúng lúc tl
            if not L.get("hop"):
                pass
            elif -0.10 <= u < 0:                                        #   nhún nhẹ lấy đà
                m["sy"] = 1 - 0.07 * math.sin(math.pi * (u + 0.10) / 0.10)
            elif 0 <= u < self.HOP:                                     #   bay lên rồi rơi xuống theo nửa hình sin, người hơi giãn dài
                m["dy"] = -self.HOP_H * math.sin(math.pi * u / self.HOP); m["sy"] = 1.05
            elif self.HOP <= u < self.HOP + 0.14:                       #   chạm đất: bẹp nhẹ rồi về dáng thường
                m["sy"] = 1 - 0.09 * math.sin(math.pi * (u - self.HOP) / 0.14)
            if L.get("hop") and abs(t - tl) < 0.045: m["flash"] = True  #   loé trắng 1 nhịp ở đỉnh cú nhảy, đổi sang bộ mới
            if 0 <= t - tl < 0.45: m["spark"] = t - tl                  #   sao lấp lánh theo sau
        return m

    # ---- nền + nội dung trên mặt trắng
    def background(self, t):
        return self.bg.copy()

    def draw_back(self, f, t):
        for wl in self.wall:                                            # đồ treo tường: bật ra rồi đung đưa rất nhẹ
            if t >= wl["t"]:
                paste(f, wl["im"], wl["cx"], wl["cy"], pop(t, wl["t"]), 2.0 * math.sin(1.7 * (t - wl["t"])))
        paste(f, self.head, self.head_pos[0], self.head_pos[1], pop(t, self.t_head))
        for pg in self.pages:
            out = t - pg["t1"]                                          # > 0: trang đang bị dọn đi
            if t < pg["t0"] or out > 0.3:
                continue
            k = ease(out / 0.25) if out > 0 else 0.0
            for it in pg["items"]:
                if t < it["t"]:
                    continue
                rot = 3.0 * math.sin(2 * math.pi * (t - it["t"]) / 1.1) if it["kind"] == "pic" else 0.0
                paste(f, it["im"], it["pos"][0], it["pos"][1] - 44 * k, pop(t, it["t"], 0.30), rot, 1 - k)
