# rig.py – Rig nhân vật cutout dùng chung cho các cảnh trong scenes/.
# Tách từ render.py (demo cũ, giữ nguyên): cùng hệ số, cùng pivot, cùng thứ tự lớp.
# Khác biệt: nhân vật là 1 class nhận tham số `scale` riêng cho từng cảnh – hằng số S toàn cục KHÔNG đổi.
import math, os
import numpy as np, cv2
from PIL import Image

from paths import PARTS
FONT = next((f for f in ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial Bold.ttf",
                         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"] if os.path.exists(f)), None)

S = 0.80                       # đơn vị gốc (pixel của body.png) → pixel khung hình ở cỡ nhân vật chuẩn
# Mỗi sheet ChatGPT vẽ ở tỉ lệ khác nhau → hệ số quy về đơn vị của body.png
sT, sH, sA, sB = 0.48, 1.056, 0.875, 0.91          # thân, đầu, tay thẳng, tay gập
# Pivot trên mảnh torsoF (toạ độ pixel trong mảnh gốc)
NECK, SH_L, SH_R = (290, 55), (70, 175), (520, 175)
TORSO_H, LEGS_H, LEG_OVERLAP = 722, 287, 22        # cao thân (px mảnh torsoF), cao chân, phần áo che lên quần
EXPR = ["neutral", "grin", "surprised", "think", "nervous", "wink", "angry", "tired"]
HANDS = ["open", "point", "thumb", "fist", "phone"]


def load(name):
    """Đọc 1 mảnh trong parts/ (đã tách nền bởi cut.py)."""
    return Image.open(os.path.join(PARTS, name + ".png")).convert("RGBA")


def put(layer, im, x, y):
    """Dán im (RGBA) lên layer tại (x, y), tự cắt phần tràn ra ngoài mép trái/trên (alpha_composite không nhận toạ độ âm)."""
    x, y = math.floor(x), math.floor(y)
    sx, sy = max(-x, 0), max(-y, 0)
    if sx >= im.width or sy >= im.height or x >= layer.width or y >= layer.height:
        return
    layer.alpha_composite(im, (max(x, 0), max(y, 0)), (sx, sy))


def capinfo(im):
    """Đo nắp tay áo (12% phía trên của mảnh tay): trả về (bề rộng, tâm x) → dùng làm pivot vai."""
    a = np.array(im)[:, :, 3]
    ys, xs = np.where(a[: int(a.shape[0] * 0.12)] > 0)
    return xs.max() - xs.min(), (xs.max() + xs.min()) / 2


def face_box(head):
    """Tìm khuôn mặt trên ảnh đầu bằng màu da → (tâm x, bề ngang tính cả 2 tai). 8 biểu cảm có hộp bao khác nhau vài px
    (tóc, giọt mồ hôi) nên không lấy giữa ảnh."""
    a = np.array(head)
    skin = (a[:, :, 0] > 235) & (a[:, :, 1] > 200) & (a[:, :, 1] < 240) & (a[:, :, 2] > 170) & (a[:, :, 2] < 225) & (a[:, :, 3] > 0)
    xs = np.where(skin)[1]
    return (xs.max() + xs.min()) / 2, xs.max() - xs.min()


def overlay(base, items, cx, ref_w, ref_h):
    """Dán các phụ kiện lên ảnh `base` (đầu hoặc thân) và trả về (ảnh mới, (ox, oy)) – (ox, oy) = vị trí góc trái-trên của ảnh
    gốc trong ảnh mới, vì phụ kiện được phép tràn ra ngoài (tai nghe rộng hơn đầu, thắt lưng rộng hơn thân) nên khung ảnh tự nới ra.
    Mỗi món = dict(piece, w, y, dx=0, ax=0.5, under=False):
      w  = bề ngang món so với ref_w (bề ngang khuôn mặt / bề ngang thân)
      y  = mép trên của món, tính theo ref_h từ mép trên ảnh gốc (âm = cao hơn mép trên)
      dx = lệch ngang so với trục giữa cx, tính theo ref_w (âm = sang trái)
      ax = điểm nào trên bề ngang của món (0..1) nằm trên trục giữa – mặc định 0.5 (chính giữa); băng đô có đuôi vải lệch 1 bên nên < 0.5
      under = True thì món nằm DƯỚI ảnh gốc (vd. quai tai nghe luồn sau tóc) thay vì đè lên trên.
      rot = xoay món đó (độ, dương = ngược chiều kim đồng hồ) quanh tâm của nó – để đội mũ lệch/nghiêng 1 bên."""
    placed = []
    x0, y0, x1, y1 = 0, 0, base.width, base.height
    for g in items:
        im = g["im"] if "im" in g else load(g["piece"])       # im = ảnh do cảnh tự dựng sẵn (vd. khẩu trang đã nắn cho vừa mặt)
        gw = max(1, int(ref_w * g["w"]))
        im = im.resize((gw, max(1, int(im.height * gw / im.width))), Image.LANCZOS)
        px = int(round(cx + g.get("dx", 0) * ref_w - g.get("ax", 0.5) * gw)); py = int(round(g["y"] * ref_h))
        if g.get("rot"):                                # xoay quanh tâm: tâm của ảnh đã xoay nằm đúng chỗ tâm cũ
            mx, my = px + im.width / 2, py + im.height / 2
            im = im.rotate(g["rot"], resample=Image.BICUBIC, expand=True)
            px, py = int(round(mx - im.width / 2)), int(round(my - im.height / 2))
        placed.append((im, px, py, g.get("under", False)))
        x0, y0, x1, y1 = min(x0, px), min(y0, py), max(x1, px + im.width), max(y1, py + im.height)
    out = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    for im, px, py, under in placed:
        if under: out.alpha_composite(im, (px - x0, py - y0))
    out.alpha_composite(base, (-x0, -y0))
    for im, px, py, under in placed:
        if not under: out.alpha_composite(im, (px - x0, py - y0))
    return out, (-x0, -y0)


class Sprite:
    """1 mảnh PNG đã scale sẵn + pivot (điểm neo: vừa để đặt mảnh, vừa là tâm xoay)."""

    def __init__(self, im, pivot, factor):
        self.img = im.resize((max(1, int(im.width * factor)), max(1, int(im.height * factor))), Image.LANCZOS)
        self.pivot = (pivot[0] * factor, pivot[1] * factor)

    def draw(self, layer, pos, angle=0.0):
        """Vẽ sao cho pivot nằm đúng tại pos. angle > 0 = xoay ngược chiều kim đồng hồ (trên màn hình) quanh pivot."""
        im, (px, py) = self.img, self.pivot
        if angle:
            # Đặt mảnh vào khung vuông có pivot ở chính giữa rồi xoay quanh tâm → pivot không bị trôi
            R = int(math.hypot(max(px, im.width - px), max(py, im.height - py))) + 2
            c = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
            c.alpha_composite(im, (int(R - px), int(R - py)))
            c = c.rotate(angle, resample=Image.BICUBIC, center=(R, R))
            put(layer, c, pos[0] - R, pos[1] - R)
        else:
            put(layer, im, pos[0] - px, pos[1] - py)


class Character:
    """Nhân vật đứng chính diện. `scale` = cỡ riêng của cảnh (1.0 = cỡ trong demo, cao ~809px)."""

    def __init__(self, scale=1.0, glasses=None, head_wear=(), body_wear=()):
        """Phụ kiện (xem overlay()): glasses / head_wear = món đeo trên ĐẦU (đơn vị = bề ngang khuôn mặt, chiều cao ảnh đầu), được dán
        sẵn lên cả 16 ảnh đầu nên xoay/nghiêng theo đầu. body_wear = món đeo trên THÂN (đơn vị = bề ngang, chiều cao mảnh thân;
        trục giữa = cổ) được dán sẵn lên mảnh thân nên nằm dưới tay và dưới cằm."""
        k = self.k = S * scale                       # pixel khung hình cho 1 đơn vị body.png
        head_wear = ([glasses] if glasses else []) + list(head_wear)
        torso = load("torsoF")
        torso, off = overlay(torso, body_wear, NECK[0], torso.width, torso.height) if body_wear else (torso, (0, 0))
        self.torso = Sprite(torso, off, sT * k)       # pivot = góc trái-trên của mảnh thân GỐC (dù khung đã nới ra vì phụ kiện)
        self.legs = Sprite(load("legs"), (205, 0), k)             # pivot = giữa cạnh trên của 2 chân
        self.heads = {}                              # "neutral", "neutral_talk", "grin", ...
        for e in EXPR:
            for suf in ["", "_talk"]:
                im = load("head_" + e + suf); pivot = (im.width / 2, im.height)       # neo ở cằm (giữa cạnh dưới)
                if head_wear:
                    cx, fw = face_box(im)
                    # món nào có khoá `talk` thì ở ảnh đầu đang MỞ MIỆNG dùng thêm các giá trị trong đó (vd. khẩu trang dài ra một chút
                    # → miệng nhép sau khẩu trang vẫn thấy được nhờ đáy khẩu trang nhấp nhô)
                    wear = [dict(g, **g["talk"]) if suf and "talk" in g else g for g in head_wear]
                    im, (ox, oy) = overlay(im, wear, cx, fw, im.height)
                    pivot = (pivot[0] + ox, pivot[1] + oy)
                self.heads[e + suf] = Sprite(im, pivot, sH * k)
        self.arms = {}                               # khoá = tên file trong parts/: armR_open, bentL_fist, armL_hang...
        for side in "LR":
            names = [(f"arm{side}_hang", 1.0)] + [(f"arm{side}_{h}", sA) for h in HANDS] + [(f"bent{side}_{h}", sB) for h in ("open", "fist")]
            for name, f in names:
                im = load(name)
                cw, cx = capinfo(im)
                self.arms[name] = Sprite(im, (cx, 0.45 * cw), f * k)                  # pivot = tâm nắp tay áo
        # Chiều cao từ gót chân tới đỉnh tóc (để cảnh tính scale theo chiều cao mong muốn)
        self.height = (LEGS_H - LEG_OVERLAP + (TORSO_H - NECK[1]) * sT + 404 * sH) * k

    def add_arm(self, name, im, cap, factor, oy=0):
        """Thêm 1 mảnh tay tự ghép (vd. tay nắm đấm + que chỉ). cap = (bề rộng, tâm x) của nắp tay áo trên ảnh → pivot vai.
        oy = số px khung ảnh đã nới thêm ở phía TRÊN nắp tay áo (vd. ly cà phê cao hơn vai) → pivot dời xuống tương ứng."""
        cw, cx = cap
        self.arms[name] = Sprite(im, (cx, 0.45 * cw + oy), factor * self.k)

    def draw(self, layer, x, feet_y, head="neutral", tilt=0.0, back_arms=(), front_arms=(), bob=0.0, lift=0.0):
        """Vẽ nhân vật lên layer: x = trục giữa người, feet_y = mặt đất dưới chân.
        back_arms / front_arms: danh sách (tên mảnh tay, vai "L"/"R", góc). bob = nhún thân trên; lift = nhấc cả người (nhảy).
        Thứ tự lớp: chân → thân → tay đứng yên → đầu → tay đang chuyển động (trên cùng)."""
        k = self.k
        legs_top = feet_y - lift - LEGS_H * k
        tx = x - NECK[0] * sT * k                                     # góc trái-trên của thân
        ty = legs_top + LEG_OVERLAP * k - TORSO_H * sT * k + bob      # chân đứng yên, chỉ thân trên nhún
        P = lambda p: (tx + p[0] * sT * k, ty + p[1] * sT * k)        # điểm trên thân → toạ độ layer
        shoulder = {"L": P(SH_L), "R": P(SH_R)}
        self.last_shoulder = shoulder                                 # cảnh cần biết vai ở đâu (vd. treo lồng đèn vào đầu que đang cầm)
        self.legs.draw(layer, (x, legs_top))
        self.torso.draw(layer, (tx, ty))
        for name, side, ang in back_arms:
            self.arms[name].draw(layer, shoulder[side], ang)
        self.heads[head].draw(layer, P(NECK), tilt)
        for name, side, ang in front_arms:
            self.arms[name].draw(layer, shoulder[side], ang)


def sticker(layer, px=15):
    """Thêm viền trắng kiểu sticker quanh mọi thứ trên layer: dilate kênh alpha bằng kernel ellipse `px` (viền ~px/2) rồi tô trắng."""
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (px, px))
    a = cv2.dilate(np.array(layer.getchannel("A")), kernel)
    out = Image.new("RGBA", layer.size, (255, 255, 255, 0))
    out.putalpha(Image.fromarray(a))
    out.alpha_composite(layer)
    return out


# ---------------- hàm chuyển động (giống render.py) ----------------
def ease(t):
    """Smoothstep 0→1: vào chậm, ra chậm."""
    t = min(max(t, 0), 1)
    return t * t * (3 - 2 * t)


def pop(t, a, dur=0.35):
    """Hiệu ứng pop: từ thời điểm a phóng to vọt lên 1.25 rồi lắng về 1."""
    if t < a:
        return 0
    k = (t - a) / dur
    if k < 0.6:
        return 1.25 * math.sin(k / 0.6 * math.pi / 2)
    if k < 1:
        return 1.25 - 0.25 * ease((k - 0.6) / 0.4)
    return 1


# Mẫu nhép miệng: 1 = mở, 0 = đóng. Lặp lại sau 16 nhịp; không có quá 2 nhịp đóng liền nhau.
MOUTH_PATTERN = [1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 1, 0]


def talking(t, step=0.15):
    """Nhép miệng theo nhịp: chia thời gian thành các nhịp dài `step` giây, cả nhịp miệng giữ nguyên mở hoặc đóng.
    `step` càng lớn nhép càng chậm. t tính từ lúc bắt đầu câu → câu nào cũng mở miệng ngay từ đầu.
    (Demo cũ dùng tổng 3 sóng sin: đổi trạng thái quá dày, có lúc chỉ 1-2 khung hình, nên nhìn như nhép liên tục.)"""
    return MOUTH_PATTERN[int(max(t, 0) / step) % len(MOUTH_PATTERN)] == 1
