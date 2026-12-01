# scenes/intro.py – Cảnh INTRO: Alex đứng trước toà nhà UIT, chào và đặt vấn đề.
#
# Chạy (từ thư mục dự án, đã bật venv):
#   python3 scenes/intro.py                  → output/clips/<NAME>.mp4 + .srt + _tile.png (cả 7 dòng thoại, ~60s)
#   python3 scenes/intro.py --lines 1-3      → chỉ dựng dòng 1..3 (bản xem thử ngắn ~30s): output/<NAME>_dong1-3.mp4 ...
#   python3 scenes/intro.py --still 12.5,40  → output/clips/<NAME>_still_12.50.png ... (xem nhanh khung hình, không render video)
#   python3 scenes/intro.py --card bubble    → thử kiểu nền thẻ khác
#
# Muốn sửa nội dung: chỉ cần sửa bảng SCRIPT (mục 1). Bố cục: mục 2. Hiệu ứng/thẻ: mục 3.
# Phần dùng chung cho mọi cảnh (dòng thời gian, phụ đề, dáng tay POSES, chuyển cảnh, vòng render) nằm trong scenelib.py.
#
# VOICE: câu nào có file voice/<VOICE>_<id>.wav (do `python3 pipeline/voice.py intro` tách ra từ file TTS) thì câu đó đi theo voice:
#   thời lượng = độ dài voice + PAUSE, miệng chỉ nhép lúc có tiếng, phụ đề chia theo chỗ ngắt giọng, mp4 xuất ra có sẵn tiếng.
#   Câu chưa có voice vẫn tạm tính theo số âm tiết như trước.
import os, sys
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import scenelib
from scenelib import SceneBase, W, H, OUTLINE, RED, BLUE, NAVY, FONT_CARD, font, load
from scenelib import SYL, PAUSE, SYL_FIX          # kich_ban/build.py lấy các hằng này qua module intro

# ===================== 1. KỊCH BẢN =====================
# Mỗi dòng = 1 câu thoại.
#   id   : số thứ tự dòng
#   head : biểu cảm: neutral, grin, surprised, think, nervous, wink, angry, tired.
#          Đổi biểu cảm giữa câu: [(tên, bắt đầu từ phần nào của câu 0..1), ...]
#   arm  : tên dáng tay trong bảng POSES (scenelib.py).
#          Đổi dáng giữa câu (cùng cách viết với head): [(tên, bắt đầu từ phần nào của câu 0..1), ...]
#   prop : hiệu ứng/đồ vật đi kèm (tên trong bảng PROPS, mục 3): None | "tên" | ("tên", hiện từ phần nào của câu 0..1)
#          | danh sách các mục đó. Hai dòng liền nhau cùng prop → prop đứng yên, không pop lại.
#   text : lời thoại, cũng là nội dung phụ đề
#   dur  : thời lượng cả dòng tính bằng giây, GỒM cả quãng nghỉ cuối câu (PAUSE).
#          None = tự tính: có voice của câu → độ dài voice + PAUSE; chưa có voice → tạm tính số âm tiết × SYL + PAUSE.
#          Ghi số = ép thời lượng (vd. muốn nghỉ lâu hơn sau câu đó); phải dài hơn voice của câu.
SCRIPT = [
    dict(id=1, head=[("neutral", 0.0), ("grin", 0.67)], arm=[("wave", 0.0), ("hang", 0.18)], prop=None, dur=None,   # chào ngắn rồi buông tay
         text="Hello cả nhà! Mình là Alex, sinh viên ngành Mạng máy tính và Truyền thông dữ liệu, Trường Đại học Công nghệ Thông tin, "
              "Đại học Quốc gia TP.HCM. Tên trường dài vậy nên tụi mình gọi tắt là UIT cho đỡ hụt hơi."),
    dict(id=2, head=[("neutral", 0.0), ("wink", 0.62)], arm="point_building", prop=None, dur=None,     # nháy mắt ở câu chốt về mạng yếu
         text="Nghe tên là biết rồi ha: trường này chuyên đào tạo mấy thứ dính tới công nghệ thông tin. "
              "Toà nhà kính sau lưng mình đó, nhìn công nghệ vậy thôi chứ mạng lâu lâu vẫn yếu như thường."),
    dict(id=3, head="think", arm="think", prop=("bulb", 0.5), dur=None,
         text="Hồi lớp mười hai, mình nghe tên trường thấy oai nên cũng muốn vô, với một cái đầu trống rỗng và một niềm tin sắt đá rằng: "
              "học IT là đi sửa máy tính cho cả xóm."),
    dict(id=4, head="surprised", arm="spread", prop=["qmark", ("card", 0.2)], dur=None,
         text="Rồi mình lật danh sách ngành ra. Mười hai ngành! Lại còn nhiều chương trình khác nhau, nào tiếng Anh, tiên tiến, Việt Nhật. "
              "Tay mơ như mình đứng hình đúng ba giây."),
    dict(id=5, head="nervous", arm="hang_shake", prop="card", dur=None,      # đầu nervous đã có sẵn giọt mồ hôi → không thêm fx_sweat
         text="Ngành nào tên cũng hay, ngành nào cũng 'xu hướng tương lai'. Vậy rốt cuộc chọn cái nào là hợp với mình? "
              "Mà học xong thì được ngồi ghế nào, làm cái gì?"),
    dict(id=6, head="grin", arm="yeah", prop="sparkles", dur=None,           # chỉ 2 chùm sao vàng 2 bên (đã bỏ pháo giấy)
         text="Thì đây! Clip này sinh ra để trả lời đúng câu đó: học từng ngành ở UIT xong, ra trường làm ở vị trí gì. "
              "Tất tần tật, không bỏ sót ngành nào."),
    dict(id=7, head="wink", arm="point_viewer", prop=None, dur=None,
         text="Các bạn sẵn sàng chưa? Chưa cũng kệ, mình nói luôn đây."),
]

# ===================== 2. BỐ CỤC ("zoom" vào nhân vật) =====================
SKY = (190, 237, 245)        # màu trời của ảnh nền bg_road (cut.py in ra khi tách trời) → lớp trời tô lại đúng màu này
# Nhân vật: cao ~65% khung. Có tham số scale riêng cho cảnh (S trong rig.py giữ nguyên).
CHAR_SCALE, CHAR_X, FEET_Y = 0.87, 600, 955
STICKER_PX = 13              # kernel viền trắng (demo dùng 15 cho nhân vật cỡ scale 1.0)
# Mây bay: mảnh, scale, x ban đầu (mép trái), y (mép trên), v = tốc độ trôi ngang px/giây,
#          bob = biên độ nhấp nhô lên xuống (px), period = chu kỳ nhấp nhô (giây). Mây nằm SAU toà nhà.
CLOUDS = [
    dict(piece="cloud_3", scale=0.62, x=40,   y=330, v=16, bob=7, period=5.0),     # thấp, bên trái nhân vật
    dict(piece="cloud_1", scale=0.62, x=660,  y=205, v=22, bob=6, period=4.2),     # giữa nhân vật và trường; bay ra sau THÂN toà nhà (thấp hơn biển tên để không rối chữ)
    dict(piece="cloud_2", scale=0.50, x=1580, y=250, v=19, bob=8, period=5.8),     # bên phải trường
]
# Bãi cỏ vẽ bằng code – HIỆN KHÔNG DÙNG (từ bản v8 mặt đất lấy từ ảnh nền bg_road); giữ lại để cảnh khác dùng `dict(grass=...)`.
# Mỗi dải 1 màu phẳng, mép trên lượn sóng nhẹ, có viền đậm cho hợp nét vẽ tay.
#   y = độ cao trung bình của mép trên | amp = biên độ sóng (px) | period = chu kỳ sóng (px) | phase = lệch pha (để 2 dải không song song)
GRASS = {
    "far":  dict(color=(0x8F, 0xBF, 0x6B), y=792, amp=7, period=310, phase=0.6),    # cỏ xa: che chân toà nhà
    "near": dict(color=(0xA6, 0xCC, 0x7A), y=884, amp=6, period=290, phase=2.4),    # cỏ gần: nhân vật đứng trên dải này
}
# Nền tĩnh, vẽ theo thứ tự XA → GẦN (mục ghi sau đè lên mục ghi trước). Thứ tự lớp cả khung:
#   trời (màu phẳng) → mây bay → [STAGE: mặt đất → toà nhà → 2 cây hai bên] → bóng + nhân vật → hiệu ứng → phụ đề
#   (bản v11 đã BỎ tán cây ở góc trên trái)
# Các kiểu mục:
#   backdrop = ảnh nền cả khung (đã tách trời), phóng vừa khít khung hình
#   piece    = 1 mảnh: x = tâm ngang, base = y của đáy mảnh; scale = thu phóng đều | height = thu phóng theo chiều cao mong muốn
#              haze = pha bao nhiêu phần màu trời vào mảnh (cảm giác ở xa) | flip = lật ngang
#              rot = xoay (độ, dương = ngược chiều kim đồng hồ) – khi có rot thì đặt theo TÂM mảnh: cx, cy
#   grass    = vẽ 1 dải cỏ bằng code trong GRASS
STAGE = [
    dict(backdrop="bg_road"),                                                  # đồng cỏ + con đường + hàng bụi chân trời
    dict(piece="bld_tower",         x=1245, base=780, height=700),             # trường nằm ngay cuối con đường
    dict(piece="tree2_young",       x=948,  base=786, scale=0.74),             # 2 cây đứng ngang hàng 2 bên trường, đè nhẹ lên mép tường
    dict(piece="tree2_round_small", x=1610, base=786, scale=0.74, flip=True),
]

# ===================== 3. HIỆU ỨNG / ĐỒ VẬT (PROP) =====================
# Hiệu ứng / đồ vật – luôn vẽ ở lớp TRÊN nhân vật. Mảnh fx_ lấy từ sheet fx.png.
# Vị trí tính theo nhân vật, đơn vị = chiều cao đầu (đổi cỡ nhân vật thì hiệu ứng đi theo):
#   h = chiều cao mảnh | dx = lệch ngang so với trục giữa người | dy = lệch dọc so với ĐỈNH TÓC (âm = cao hơn)
#   anim: "pop" = phóng ra rồi đứng yên | "wobble" = pop rồi lắc ±3° | "twinkle" = pop rồi nhấp nháy to nhỏ
#         | "fall" = hiện ra, rơi xuống `fall` (theo chiều cao đầu) rồi mờ dần
#   sfx = tên hiệu ứng tiếng (bảng SFX trong scenelib.py) kêu lúc prop hiện ra
#   life = số giây tồn tại (không ghi = tới cuối dòng thoại) | mirror = vẽ thêm 1 bản lật ngang ở phía bên kia nhân vật
CARD_STYLE = "code"          # nền thẻ "12 NGÀNH · NHIỀU CHƯƠNG TRÌNH": "code" = thẻ vẽ bằng code | "bubble" = mảnh fx_speech_bubble kéo giãn
CARD_POS = (600, 128)        # tâm thẻ: phía trên đầu nhân vật, đè lên tán cây, không chạm biển tên trường
PROPS = {
    "bulb":     dict(piece="fx_bulb",       h=0.60, dx=0.74, dy=0.06, anim="wobble", sfx="ting"),                  # góc trên-phải đầu
    "qmark":    dict(piece="fx_qmark_excl", h=0.50, dx=0.76, dy=0.30, anim="wobble", sfx="boing"),                  # "?!" cạnh đầu
    "sparkles": dict(piece="fx_sparkles",   h=0.50, dx=0.98, dy=0.12, anim="twinkle", life=3.0, mirror=True, sfx="sparkle"),   # 2 bên
    "confetti": dict(piece="fx_confetti",   h=0.95, dx=0.0, dy=-0.28, anim="fall", life=1.0, fall=0.42),
    "card":     dict(pos=CARD_POS, scale=0.86, anim="pop", sfx="pop_big"),                                                        # ảnh do make_card() dựng
}


def card_text(card, x, base, big, med, parts=None):
    """Viết "12 NGÀNH · NHIỀU CHƯƠNG TRÌNH" lên ảnh thẻ, bắt đầu từ x; con số to nằm trên đường chân chữ y = base.
    parts = nội dung khác (cảnh Kết dùng lại kiểu thẻ này): danh sách (chữ, "big" | "med", màu); chữ "·" = dấu chấm giữa.
    Chữ nhỏ KHÔNG nằm chung đường chân chữ với số to (như vậy nó bị tụt xuống đáy thẻ) mà được nâng lên
    sao cho tâm chữ hoa của nó ngang tâm con số → cả dòng nằm giữa khung thẻ. Trả về bề rộng dòng chữ."""
    if parts: parts = [(s, big if f == "big" else med, color) for s, f, color in parts]
    else: parts = [("12", big, RED), (" NGÀNH", med, NAVY), ("·", med, BLUE), ("NHIỀU CHƯƠNG TRÌNH", med, NAVY)]
    DOT_W = round(med.size * 1.3)                                # chỗ dành cho dấu chấm giữa (vẽ bằng hình tròn cho rõ)
    HALF_CAP = 0.36                                              # nửa chiều cao chữ hoa của font Be Vietnam Pro ≈ 0.36 × cỡ chữ
    mid = base - HALF_CAP * big.size                             # tâm theo chiều dọc của con số to
    base_med = round(mid + HALF_CAP * med.size)                  # đường chân chữ của chữ nhỏ để tâm của nó trùng mid
    d = ImageDraw.Draw(card); x0 = x
    for s, f, color in parts:
        if s == "·":
            r = med.size * 0.19
            d.ellipse((x + DOT_W / 2 - r, mid - r, x + DOT_W / 2 + r, mid + r), fill=color); x += DOT_W
            continue
        d.text((x, base if f is big else base_med), s, font=f, fill=color, anchor="ls")    # "ls" = neo theo đường chân chữ
        x += d.textlength(s, font=f)
    return x - x0


def make_card_code(parts=None):
    """Thẻ kiểu sticker vẽ bằng code: nền trắng bo tròn, viền đậm, bóng đổ phẳng, hơi nghiêng; con số to màu đỏ."""
    big, med = font(FONT_CARD, 82), font(FONT_CARD, 47)
    text_w = card_text(Image.new("RGBA", (10, 10)), 0, 0, big, med, parts)   # đo bề rộng chữ trước
    w, h, sh = int(text_w) + 88, 124, 9                                      # sh = độ lệch bóng đổ
    card = Image.new("RGBA", (w + sh, h + sh), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((sh, sh, w + sh - 1, h + sh - 1), 40, fill=NAVY)                         # bóng
    d.rounded_rectangle((0, 0, w - 1, h - 1), 40, fill=(255, 255, 255), outline=OUTLINE, width=8)
    card_text(card, 44, 91, big, med, parts)
    return card.rotate(2.5, resample=Image.BICUBIC, expand=True)             # nghiêng nhẹ cho đỡ cứng


def make_card_bubble():
    """Thẻ dùng mảnh fx_speech_bubble làm nền. Kéo giãn kiểu 3 khúc: 2 đầu bong bóng (có cả cái đuôi) giữ nguyên tỉ lệ,
    chỉ kéo dài khúc giữa theo chiều ngang → nét viền không bị bè ra như khi kéo giãn cả mảnh."""
    big, med = font(FONT_CARD, 74), font(FONT_CARD, 42)
    text_w = card_text(Image.new("RGBA", (10, 10)), 0, 0, big, med)
    src = load("fx_speech_bubble")
    s = 190 / src.height                                                      # cao 190px (thân bong bóng ~150 + đuôi)
    src = src.resize((round(src.width * s), 190), Image.LANCZOS)
    a, b = round(src.width * 0.46), round(src.width * 0.54)                   # khúc giữa = dải hẹp quanh tâm
    w = int(text_w) + 150
    card = Image.new("RGBA", (w, 190), (0, 0, 0, 0))
    card.alpha_composite(src.crop((0, 0, a, 190)), (0, 0))
    mid = src.crop((a, 0, b, 190)).resize((w - a - (src.width - b), 190), Image.BICUBIC)
    card.alpha_composite(mid, (a, 0))
    card.alpha_composite(src.crop((b, 0, src.width, 190)), (w - (src.width - b), 0))
    card_text(card, (w - text_w) / 2, 96, big, med)
    return card


def make_card():
    return make_card_bubble() if CARD_STYLE == "bubble" else make_card_code()


PROPS["card"]["make"] = make_card                 # ảnh của thẻ do hàm này dựng (các prop khác là mảnh trong parts/)


# ===================== 4. CẢNH =====================
class Intro(SceneBase):
    NAME = "01_intro"
    VOICE = "intro"          # tên cảnh trong thư mục voice/ (voice/intro_01.wav ...). None = không dùng voice, tính giờ theo số âm tiết
    BURN_SUB = True          # True = vẽ tạm phụ đề vào video để xem thử; False = video sạch (phụ đề lấy từ file .srt trong CapCut)
    SCRIPT = SCRIPT
    PROPS = PROPS
    CHAR_SCALE, CHAR_X, FEET_Y = CHAR_SCALE, CHAR_X, FEET_Y
    STICKER_PX = STICKER_PX
    EXIT = "jump"            # hết cảnh: Alex nhún rồi nhảy vọt lên khỏi khung, máy quay lia theo → nối sang cảnh sau (scenelib.py mục 8)

    def setup(self):
        self.sky = Image.new("RGBA", (W, H), SKY + (255,))
        self.stage = scenelib.build_stage(STAGE, GRASS, SKY)       # nền tĩnh dựng 1 lần
        self.clouds = scenelib.build_clouds(CLOUDS)                # mây vẽ riêng từng frame vì nó bay

    def background(self, t):
        f = self.sky.copy()
        scenelib.draw_clouds(f, self.clouds, t)
        f.alpha_composite(self.stage)
        return f


def build_timeline():
    """Dòng thời gian của INTRO (kich_ban/build.py gọi hàm này để lấy thời lượng thật của từng câu)."""
    return scenelib.build_timeline(SCRIPT, Intro.VOICE, Intro.LEAD_IN, Intro.TAIL)


if __name__ == "__main__":
    name = Intro.NAME
    if "--card" in sys.argv:             # --card code | bubble: chọn kiểu nền thẻ mà không cần sửa file
        CARD_STYLE = sys.argv[sys.argv.index("--card") + 1]; name += "_" + CARD_STYLE
    scenelib.run(Intro, name)
