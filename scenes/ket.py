# scenes/ket.py – Cảnh KẾT: Alex quay lại sân trường của INTRO (lúc chiều muộn), chốt 1 mẹo chọn ngành rồi vẫy tay chào.
#
#   python3 scenes/ket.py [--still 3,12] [--lines 1-2]   → output/clips/<NAME>.mp4 + .srt + _tile.png
#
# Diễn biến: [vào cảnh] rơi xuống đáp đất (nối với cú nhảy cuối cảnh Lưu ý)
#   câu 1: thẻ "12 NGÀNH · MẤY CHỤC CÁI GHẾ" + dấu hỏi lúc "vẫn chưa biết chọn gì"
#   câu 2: bóng đèn "Mẹo nhỏ" → 1 cái GHẾ to bật ra trên sân → nhãn đồng hồ "8 TIẾNG / NGÀY" → thẻ "GHẾ TRƯỚC · NGÀNH SAU"
#   câu 3: thẻ "HẸN GẶP Ở UIT!" (chỉ tay về trường rồi sang cái ghế) → "Bái bai!" vẫy tay + sao lấp lánh; hình sáng dần lên trắng rồi hết.
# Sân trường (STAGE, CLOUDS) và kiểu thẻ chữ lấy thẳng từ scenes/intro.py; ở đây chỉ đổi trời sang hoàng hôn (trời chuyển màu + mặt trời lặn).
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "pipeline")); sys.path.insert(0, HERE)
import scenelib
from scenelib import SceneBase, W, H, OUTLINE, RED, BLUE, NAVY, FONT_CARD, T_REST, font, load, make_card, paste, bump
from rig import ease, pop, put, sticker
import intro

# ===================== 1. KỊCH BẢN =====================
SCRIPT = [
    dict(id=1, head=[("grin", 0.0), ("think", 0.28), ("grin", 0.69)], arm=[("spread", 0.0), ("think", 0.28), ("hang", 0.69)],
         prop=("question", 0.30), dur=None,
         text="Rồi, mười hai ngành, mấy chục cái ghế. Nghe xong mà vẫn chưa biết chọn gì thì cũng bình thường. "
              "Hồi lớp mười hai mình cũng y chang vậy."),
    dict(id=2, head=[("wink", 0.0), ("neutral", 0.29), ("think", 0.52), ("grin", 0.84)],
         arm=[("point_viewer", 0.0), ("point_chair", 0.29), ("think", 0.52), ("hang", 0.84)], prop=("bulb", 0.0), dur=None,
         text="Mẹo nhỏ: đừng chọn theo tên ngành nghe kêu. Coi cái ghế nào làm bạn nghĩ ờ, ngồi đây tám tiếng một ngày chắc chịu được, "
              "rồi lần ngược lại ngành."),
    dict(id=3, head=[("grin", 0.0), ("wink", 0.58), ("grin", 0.89)], arm=[("hang", 0.0), ("point_far", 0.21), ("wave", 0.89)],
         prop=("sparkles", 0.89), dur=None,
         text="Mình là Alex. Hẹn gặp ở UIT, hoặc ở một cái ghế nào đó. Bái bai!"),
]
# Mốc trong câu = phần lời đã đọc (số âm tiết đứng trước / tổng số âm tiết của câu)
CHAIR_AT, CLOCK_AT, BACK_AT = 9 / 31, 19 / 31, 26 / 31     # câu 2: "COI cái ghế nào…" | "…TÁM TIẾNG một ngày" | "RỒI lần ngược lại ngành"
MEET_AT, SEAT_AT = 4 / 19, 10 / 19                        # câu 3: "HẸN gặp ở UIT" | "HOẶC ở một cái ghế nào đó"

# ===================== 2. BỐ CỤC =====================
# HOÀNG HÔN: trời chuyển màu dần về phía chân trời + mặt trời lặn, sân trường và mây nhân với 1 màu ấm nhẹ (nét vẽ đen gần như giữ nguyên).
EVENING = True               # True = hoàng hôn | False = để nguyên màu ban ngày y như cảnh INTRO
# Lịch sử góp ý của người dùng: bản đầu trời phẳng (255, 221, 184), WARM (1.00, 0.93, 0.83) – cỏ ngả vàng úa → "chiều cũng được nhưng tươi
# hơn 1 tí"; rồi xin thêm mặt trời; mặt trời bản đầu (hình tròn viền đen lơ lửng cạnh toà nhà) bị chê xấu → "cho tầm phân nửa thôi, kiểu bị
# đất che", "kiểu màu gradient chỗ đó".
SKY_TOP, SKY_LOW = (255, 236, 196), (255, 206, 150)      # màu trời ở mép trên khung hình → ở đường chân trời
HORIZON = 720                                            # y của đường chân trời (hàng bụi ở xa trong ảnh nền)
# Mặt trời lặn bên trái nhân vật: tâm nằm ngay đường chân trời nên chỉ ló nửa trên, nửa dưới bị hàng bụi + đồi cỏ che (lớp sân trường vẽ đè
# lên lớp trời). top/low = màu đĩa mặt trời ở đỉnh / ở ngang tâm | glow = màu quầng sáng, tan dần từ mép đĩa ra tới bán kính glow_r
SUN = dict(x=235, y=705, r=165, top=(255, 212, 104), low=(255, 150, 62), glow=(255, 190, 104), glow_r=420, glow_a=0.75)
SKY = SKY_LOW if EVENING else intro.SKY
WARM = (1.00, 0.97, 0.90) if EVENING else (1.0, 1.0, 1.0)
CHAR_SCALE, CHAR_X, FEET_Y = intro.CHAR_SCALE, intro.CHAR_X, intro.FEET_Y       # nhân vật đứng đúng chỗ như ở INTRO
CARD_POS, CARD_SCALE = intro.CARD_POS, 0.86      # thẻ chữ phía trên đầu nhân vật (cùng chỗ, cùng cỡ với thẻ của INTRO)
CHAIR = dict(piece="it_chair", x=1075, base=968, h=340)      # cái ghế văn phòng đặt trên sân, bên phải nhân vật
BADGE_POS = (1075, 560)                           # nhãn "8 TIẾNG / NGÀY" ngay phía trên cái ghế

PROPS = {
    "question": dict(piece="fx_question",  h=0.50, dx=0.78, dy=0.26, anim="wobble", life=2.3, sfx="boing"),
    "bulb":     dict(piece="fx_bulb",      h=0.60, dx=0.74, dy=0.06, anim="wobble", life=2.2, sfx="ting"),
    "sparkles": dict(piece="fx_sparkles",  h=0.50, dx=0.98, dy=0.12, anim="twinkle", life=4.0, mirror=True, sfx="sparkle"),
}


def sunset_sky():
    """Lớp trời hoàng hôn (tính bằng numpy cho cả khung hình): trời chuyển màu dọc + quầng sáng tan dần quanh mặt trời + đĩa mặt trời
    chuyển từ vàng (đỉnh) sang cam (sát chân trời). Không có nét viền: phần này là ánh sáng, không phải đồ vật."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.clip(yy / HORIZON, 0, 1)[..., None]                                   # 0 ở mép trên → 1 ở chân trời
    img = np.array(SKY_TOP, np.float32) * (1 - t) + np.array(SKY_LOW, np.float32) * t
    r = SUN["r"]; d = np.hypot(xx - SUN["x"], yy - SUN["y"])                      # khoảng cách tới tâm mặt trời
    k = (np.clip(1 - (d - r) / (SUN["glow_r"] - r), 0, 1) ** 2 * SUN["glow_a"])[..., None]     # quầng sáng: đậm nhất sát mép đĩa
    img = img * (1 - k) + np.array(SUN["glow"], np.float32) * k
    v = np.clip((yy - (SUN["y"] - r)) / r, 0, 1)[..., None]                       # trong đĩa: 0 ở đỉnh → 1 ở ngang tâm
    disc = np.array(SUN["top"], np.float32) * (1 - v) + np.array(SUN["low"], np.float32) * v
    m = np.clip(r - d + 0.5, 0, 1)[..., None]                                     # mặt nạ đĩa, mép khử răng cưa 1px
    img = img * (1 - m) + disc * m
    return Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert("RGBA")


def warm(im):
    """Pha màu nắng chiều vào 1 ảnh RGBA (nhân từng kênh màu với WARM), giữ nguyên độ trong suốt."""
    a = np.array(im).astype(np.float32)
    a[:, :, :3] *= np.array(WARM, np.float32)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def make_badge():
    """Nhãn "8 TIẾNG / NGÀY": thẻ trắng có đồng hồ bên trái, con số 8 to màu đỏ."""
    w, h = 400, 122
    card = make_card([], w, h, (255, 255, 255), NAVY, 10, shadow=7)
    pic = load("it_clock"); s = (h - 28) / pic.height
    pic = pic.resize((int(pic.width * s), int(pic.height * s)), Image.LANCZOS)
    card.alpha_composite(pic, (20, 14))
    d = ImageDraw.Draw(card); x = 20 + pic.width + 18
    big, med = font(FONT_CARD, 70), font(FONT_CARD, 36)
    d.text((x, h / 2 + 24), "8", font=big, fill=RED + (255,), anchor="ls"); x += d.textlength("8", font=big) + 12
    d.text((x, h / 2 - 3), "TIẾNG", font=med, fill=NAVY + (255,), anchor="ls")
    d.text((x, h / 2 + 34), "MỘT NGÀY", font=font(FONT_CARD, 30), fill=NAVY + (255,), anchor="ls")
    return card


# ===================== 3. CẢNH =====================
class Ket(SceneBase):
    NAME = "16_ket"
    VOICE = "ket"
    BURN_SUB = True
    SCRIPT = SCRIPT
    PROPS = PROPS
    CHAR_SCALE, CHAR_X, FEET_Y = CHAR_SCALE, CHAR_X, FEET_Y
    ENTER = "land"               # rơi xuống đáp đất; KHÔNG có EXIT: đây là cảnh cuối
    TAIL = 2.2                   # đứng vẫy tay thêm bấy nhiêu giây sau câu cuối
    FADE = 0.7                   # 0.7 giây cuối: hình sáng dần lên trắng (kết video cho êm, không cắt cụp)

    def setup(self):
        self.sky = sunset_sky() if EVENING else Image.new("RGBA", (W, H), SKY + (255,))
        self.stage = warm(scenelib.build_stage(intro.STAGE, intro.GRASS, SKY))
        self.clouds = scenelib.build_clouds(intro.CLOUDS)
        for c in self.clouds: c["im"] = warm(c["im"])
        r1, r2, r3 = (self.rows + [None, None])[:3]; FAR = 1e9

        # 2 dáng tay riêng: chỉ sang cái ghế; chỉ về toà nhà rồi hạ dần sang cái ghế (cùng 1 mảnh tay nên không phải buông tay giữa chừng)
        self.t_seat = r3["cut"](SEAT_AT) if r3 else FAR
        far = lambda t, row: 106 - 34 * ease((t - self.t_seat + 0.1) / 0.3)      # 106° = chếch lên phía toà nhà → 72° = chếch xuống cái ghế
        self.POSES = dict(scenelib.POSES,
            point_chair=dict(arms=[dict(piece="armL_hang", sh="L"), dict(piece="armR_point", sh="R", ang=72, wig=2, spd=9, front=True)]),
            point_far=dict(arms=[dict(piece="armL_hang", sh="L"), dict(piece="armR_point", sh="R", ang=far, wig=2, spd=9, front=True)]))

        # Thẻ chữ phía trên đầu: (ảnh, lúc hiện, lúc tắt). Kiểu thẻ của INTRO (intro.make_card_code), chỉ đổi nội dung.
        def card(parts):
            im = intro.make_card_code(parts)
            return im.resize((round(im.width * CARD_SCALE), round(im.height * CARD_SCALE)), Image.LANCZOS)
        self.t_back = r2["cut"](BACK_AT) if r2 else FAR
        self.t_meet = r3["cut"](MEET_AT) if r3 else FAR
        self.cards = [(card([("12", "big", RED), (" NGÀNH", "med", NAVY), ("·", "med", BLUE), ("MẤY CHỤC CÁI GHẾ", "med", NAVY)]),
                       r1["t0"] + 0.45, r1["t1"] - T_REST)]
        if r2:
            self.cards.append((card([("GHẾ TRƯỚC", "med", RED), ("·", "med", BLUE), ("NGÀNH SAU", "med", NAVY)]),
                               self.t_back, self.t_meet - 0.15 if r3 else r2["t1"]))
        if r3:
            self.cards.append((card([("HẸN GẶP Ở ", "med", NAVY), ("UIT!", "big", RED)]), self.t_meet, FAR))

        # Cái ghế (có viền trắng kiểu sticker cho nổi trên nền) + nhãn đồng hồ
        im = load(CHAIR["piece"]); k = CHAIR["h"] / im.height
        im = im.resize((round(im.width * k), CHAIR["h"]), Image.LANCZOS)
        pad = Image.new("RGBA", (im.width + 40, im.height + 40), (0, 0, 0, 0)); pad.alpha_composite(im, (20, 20))
        self.chair = sticker(pad, self.STICKER_PX)
        self.badge = make_badge()
        self.t_chair = r2["cut"](CHAIR_AT) if r2 else FAR
        self.t_clock = r2["at"](CLOCK_AT) if r2 else FAR
        self.t_clock_off = r2["t1"] - T_REST if r2 else FAR

        # Hiệu ứng tiếng (prop có `sfx` và cú đáp đất do SceneBase tự đặt)
        for _, t_on, _ in self.cards:
            self.sound(t_on + 0.05, "pop_big")
        if r2:
            self.sound(self.t_chair + 0.05, "pop_big", rate=0.8)
            self.sound(self.t_clock + 0.05, "pop")
        if r3:
            self.sound(self.t_seat + 0.12, "pop", rate=1.2)            # cái ghế nảy lên lúc "hoặc ở một cái ghế nào đó"

    def background(self, t):
        f = self.sky.copy()
        scenelib.draw_clouds(f, self.clouds, t)
        f.alpha_composite(self.stage)
        return f

    def draw_back(self, f, t):
        """Cái ghế trên sân + nhãn đồng hồ (nằm sau nhân vật)."""
        if t < self.t_chair:
            return
        x, base = CHAIR["x"], CHAIR["base"]
        s = pop(t, self.t_chair, 0.30) * bump(t - self.t_seat - 0.05, 0.34, 0.10)
        rx = 0.30 * CHAIR["h"] * s
        ImageDraw.Draw(f).ellipse((x - rx, base - 30, x + rx, base - 4), fill=self.shadow + (255,))        # bóng dưới chân ghế
        im = self.chair.resize((max(1, int(self.chair.width * s)), max(1, int(self.chair.height * s))), Image.BICUBIC)
        put(f, im, x - im.width / 2, base + 20 * s - im.height)                                             # +20: lề viền sticker
        if t < self.t_clock_off + 0.2:
            k = pop(t, self.t_clock) * (1 - ease((t - self.t_clock_off) / 0.15))
            paste(f, self.badge, BADGE_POS[0], BADGE_POS[1], k * bump(t - self.t_clock - 0.35, 0.25, 0.06), 2.0 * math.sin(2.2 * (t - self.t_clock)))

    def draw_front(self, f, t):
        super().draw_front(f, t)                                       # dấu hỏi, bóng đèn, sao lấp lánh
        for im, t_on, t_off in self.cards:                             # thẻ chữ phía trên đầu: pop ra, hết giờ thì thu nhỏ biến mất
            if t_on <= t < t_off + 0.2:
                paste(f, im, CARD_POS[0], CARD_POS[1], pop(t, t_on) * (1 - ease((t - t_off) / 0.15)))

    def frame(self, t):
        f = super().frame(t)
        k = ease((t - (self.total - self.FADE)) / self.FADE)           # cuối video: sáng dần lên trắng
        return Image.blend(f, Image.new("RGB", f.size, (255, 255, 255)), k) if k > 0 else f


if __name__ == "__main__":
    scenelib.run(Ket)
