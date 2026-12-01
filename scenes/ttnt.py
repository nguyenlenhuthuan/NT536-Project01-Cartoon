# scenes/ttnt.py – Cảnh ngành TRÍ TUỆ NHÂN TẠO (ngành thứ 2 của "Hội dữ liệu & AI").
#   python3 scenes/ttnt.py [--still 3,12] [--lines 1-2]   → output/clips/<NAME>.mp4 + .srt + _tile.png
# Vào cảnh: tay đang hạ sau cú QUẸT của cảnh Khoa học máy tính. Ra cảnh: lại QUẸT tay, nền trượt sang cảnh Khoa học dữ liệu.
# Riêng cảnh này có 1 ROBOT nhỏ đứng cạnh Alex: nó nhún theo nhịp, nhảy lên mỗi khi trên màn hình hiện thêm thứ gì,
# và ở câu cuối giơ tấm bảng "TỰ LÀM BÀI ĐI!" (chữ trên bảng do code viết – ảnh robot chỉ có tấm bảng trắng trống).
# Khung chung của các cảnh ngành (mặt trắng, thẻ job, phụ kiện) nằm trong nganh.py.
import math, os, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "pipeline")); sys.path.insert(0, HERE)
import scenelib
from scenelib import FONT_CARD, RED, font, load, pop, put
from rig import sticker
from nganh import NganhScene
from khdl import KHDL, PURPLE

SCRIPT = [
    dict(id=1, head=[("surprised", 0.0), ("grin", 0.40)], arm=[("spread", 0.0), ("hang", 0.28)], prop=None, dur=None,
         text="Trí tuệ nhân tạo, ngành hot tới mức phụ huynh cũng biết tên. Học máy học, học sâu, xử lý ngôn ngữ, thị giác máy tính. "
              "Nói gọn là dạy máy làm việc của người."),
    dict(id=2, head="grin", arm=[("point_screen", 0.0), ("hang", 0.45)], prop=None, dur=None,
         text="Nghề chính là AI Engineer, hay Machine Learning Engineer: gom dữ liệu, huấn luyện mô hình, rồi ngồi nhìn biểu đồ sai số "
              "đi xuống như nhìn con mình lớn."),
    dict(id=3, head="tired", arm="hang", prop=None, dur=None,
         text="Thực tế thì phần lớn thời gian là dọn dữ liệu. Phần còn lại là than về chuyện dọn dữ liệu."),
    dict(id=4, head=[("neutral", 0.0), ("grin", 0.50)], arm=[("point_screen", 0.0), ("hang", 0.40)], prop=None, dur=None,
         text="Có thêm MLOps: người đưa mô hình ra chạy thật, canh cho nó không ngáo sau ba tháng. Và kỹ sư chuyên ngôn ngữ hoặc hình ảnh, "
              "mấy bạn đứng sau chatbot với camera nhận diện."),
    dict(id=5, head=[("neutral", 0.0), ("wink", 0.62)], arm=[("point_viewer", 0.0), ("hang", 0.62)], prop=None, dur=None,
         text="Và không, học AI không phải để AI làm bài giùm. Ít nhất là thầy cô mong vậy."),
]
SIGN_AT = 0.25                   # câu 5: lúc "…không phải để AI làm bài giùm" thì robot giơ bảng
SIGN_TEXT = ["TỰ LÀM", "BÀI ĐI!"]

# Ăng-ten nhỏ mọc trên tóc (giống ăng-ten của robot): chỉ lấy phần lò xo + quả cầu của cài tóc, chân lò xo giấu sau tóc (under).
ANTENNA = dict(piece="acc_antenna_top", w=0.22, y=-0.10, dx=-0.12, under=True)


class TTNT(NganhScene):
    NAME = "07_ttnt"
    VOICE = "ttnt"
    SCRIPT = SCRIPT
    BG = "bg_ailab"
    MAJOR = "TRÍ TUỆ NHÂN TẠO"
    COLOR = PURPLE
    ENTER, EXIT, NEXT = "swipe", "swipe", KHDL
    LOOKS = [dict(head=[ANTENNA])]
    BOT_X, BOT_H = 168, 285      # robot: tâm ngang trên khung hình, chiều cao lúc đứng (khoảng 40% chiều cao Alex)
    BOARD = [
        # câu 1 – học gì
        dict(line=1, at=0.371, kind="chip", text="Máy học"),
        dict(line=1, at=0.457, kind="chip", text="Học sâu"),
        dict(line=1, at=0.514, kind="chip", text="Xử lý ngôn ngữ"),
        dict(line=1, at=0.629, kind="chip", text="Thị giác máy tính"),
        # câu 2 – ghế chính
        dict(line=2, kind="job", title="AI / ML Engineer", desc="Gom dữ liệu, huấn luyện mô hình, đo xem nó đoán đúng tới đâu",
             icons=[dict(piece="it_brain", h=0.50, dx=-0.10, dy=-0.15), dict(piece="it_linechart", h=0.42, dx=0.15, dy=0.21)]),
        # câu 3 – sự thật phũ phàng
        dict(line=3, kind="meter", text="Dọn dữ liệu", pct=80, icon="it_broom"),
        dict(line=3, at=0.524, kind="meter", text="Than về chuyện dọn dữ liệu", pct=20, icon="fx_sweat", rate=0.85),
        # câu 4 – hai ghế nữa
        dict(line=4, kind="mini", title="MLOps Engineer", icons=["it_cloud_gear"]),
        dict(line=4, at=0.50, kind="mini", title="Kỹ sư NLP / Computer Vision",
             icons=[dict(piece="fx_speech_bubble", h=0.86, dx=-0.20), dict(piece="it_camera", h=0.86, dx=0.20)], rate=1.15),
    ]

    def setup(self):
        super().setup()
        # --- 2 hình robot, đưa về cùng cỡ thân (ảnh giơ bảng vẽ robot nhỏ hơn: 2 mắt cách nhau 74px so với 97px ở ảnh đứng)
        stand, sign = load("bot_stand"), load("bot_sign")
        k = self.BOT_H / stand.height
        # viết chữ lên tấm bảng trắng (vùng trắng của ảnh gốc: x 12..402, y 13..191), 2 dòng căn giữa
        d = ImageDraw.Draw(sign); f = font(FONT_CARD, 44)                   # cỡ 60 bị chê "chữ to hơn khung" → 44, chừa lề quanh chữ
        for i, line in enumerate(SIGN_TEXT):
            d.text((12 + 390 / 2, 13 + 178 / 2 + (i - 0.5) * 56), line, font=f, fill=RED + (255,), anchor="mm")
        self.bot = [self.bot_image(stand, k), self.bot_image(sign, k * 97 / 74)]
        # --- mốc thời gian: robot nhảy 1 cái mỗi khi trên màn hình hiện thêm thứ gì; câu 5 thì đổi sang hình giơ bảng
        self.bot_hops = sorted(it["t"] for pg in self.pages for it in pg["items"])
        last = self.rows[-1]
        self.t_sign = last["cut"](SIGN_AT) if last["id"] == 5 else 1e9
        if self.t_sign < 1e8:
            self.sound(self.t_sign + 0.05, "boing"); self.bot_hops.append(self.t_sign)

    def bot_image(self, im, k):
        """Thu phóng hình robot rồi thêm viền trắng kiểu sticker cho đồng bộ với nhân vật."""
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        pad = Image.new("RGBA", (im.width + 40, im.height + 40), (0, 0, 0, 0)); pad.alpha_composite(im, (20, 20))
        return sticker(pad, self.STICKER_PX)

    def draw_back(self, f, t):
        super().draw_back(f, t)
        # Robot đứng bên trái Alex (vẽ ở lớp sau nhân vật nên lúc quẹt tay đổi nền nó trượt đi cùng căn phòng)
        im = self.bot[1] if t >= self.t_sign else self.bot[0]
        lift = 3 + 3 * math.sin(2 * math.pi * t / 1.4)                                  # nhún nhẹ liên tục
        for th in self.bot_hops:
            if 0 <= t - th < 0.34: lift += 34 * math.sin(math.pi * (t - th) / 0.34)     # nhảy 1 cái
        s = pop(t, self.t_sign, 0.30) if t >= self.t_sign else 1.0                      # lúc giơ bảng: phóng ra rồi lắng lại
        if s != 1.0:
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
        x, base = self.BOT_X, self.FEET_Y + 20 - 6                                      # +20: lề viền sticker dưới chân
        rx = 78 * max(0.5, 1 - lift / 120)
        ImageDraw.Draw(f).ellipse((x - rx, self.FEET_Y - 12, x + rx, self.FEET_Y + 8), fill=self.shadow + (255,))     # bóng dưới chân
        put(f, im, x - im.width / 2, base - im.height - lift)


if __name__ == "__main__":
    scenelib.run(TTNT)
