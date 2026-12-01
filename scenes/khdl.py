# scenes/khdl.py – Cảnh ngành KHOA HỌC DỮ LIỆU (ngành thứ 3 của "Hội dữ liệu & AI").
#   python3 scenes/khdl.py [--still 3,12] [--lines 1-2]   → output/clips/<NAME>.mp4 + .srt + _tile.png
# Vào cảnh: tay đang hạ sau cú QUẸT của cảnh Trí tuệ nhân tạo. Ra cảnh: nhảy vọt lên (sang hội kế tiếp).
# Khung chung của các cảnh ngành (mặt trắng, thẻ job, phụ kiện) nằm trong nganh.py.
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "pipeline")); sys.path.insert(0, HERE)
import math
import numpy as np
from PIL import Image, ImageDraw
import scenelib
from scenelib import T_REST, RED, FONT_CARD, font, pop, ease, paste, put, load
from nganh import NganhScene, side_sprite, on_floor

PURPLE = (142, 92, 222)          # màu của "Hội dữ liệu & AI" (giống ở cảnh Bản đồ)

# Tay trái cầm kính lúp suốt cảnh → chỉ dùng các dáng mà tay trái là tay buông (hang, point_screen, think, cheer, point_viewer...),
# KHÔNG dùng "spread" (dáng đó tay trái xoè ra, kính lúp sẽ biến mất).
SCRIPT = [
    dict(id=1, head=[("think", 0.0), ("grin", 0.55)], arm="hang", prop=None, dur=None,       # không dùng dáng "think": nắm tay đưa lên cằm sẽ đè vào kính lúp
         text="Khoa học dữ liệu: nghề thám tử, chỉ khác là hiện trường nằm trong một file Excel bốn triệu dòng."),
    dict(id=2, head="grin", arm=[("point_screen", 0.0), ("hang", 0.45)], prop=None, dur=None,
         text="Data Analyst là người trả lời câu hỏi của sếp bằng số liệu. Tháng này doanh thu tụt vì đâu? Vẽ biểu đồ ra, chỉ đúng thủ phạm."),
    dict(id=3, head=[("neutral", 0.0), ("grin", 0.70)], arm=[("point_screen", 0.0), ("hang", 0.40)], prop=None, dur=None,
         text="Data Engineer thì xây đường ống: gom dữ liệu từ khắp nơi về một chỗ, sạch sẽ, đúng giờ. Không có bạn này thì hai bạn kia hết việc."),
    dict(id=4, head=[("grin", 0.0), ("wink", 0.72)], arm=[("cheer", 0.0), ("hang", 0.35)], prop=None, dur=None,
         text="Data Scientist là người đoán tương lai có cơ sở: khách nào sắp bỏ đi, món nào sắp cháy hàng. Đoán trật thì gọi là mô hình cần cải thiện."),
    dict(id=5, head=[("neutral", 0.0), ("wink", 0.58)], arm=[("point_screen", 0.0), ("hang", 0.45), ("point_viewer", 0.58)], prop=None, dur=None,
         text="Ngân hàng, sàn thương mại điện tử, nhà mạng đều cần. Chỗ nào có dữ liệu, chỗ đó có ghế."),
]

DETECTIVE = dict(piece="acc_detective", w=1.00, y=-0.19)       # mũ thám tử: vành mũ nằm trên lông mày, cỡ gọn như mũ lưỡi trai của CNTT


class KHDL(NganhScene):
    NAME = "08_khdl"
    VOICE = "khdl"
    SCRIPT = SCRIPT
    BG = "bg_dataroom"
    FLOOR = "plain"                                # sàn gỗ có đường kẻ ván → phần sàn thêm phía dưới tô 1 màu (kéo dài sẽ thành sọc)
    BOARD_SCALE = 1.012                            # bảng ghim trong ảnh gốc rộng hơn bảng của 2 cảnh trước → phóng ít hơn (1.012 thay vì 1.07)
                                                   # để mép trái của bảng nằm cùng chỗ với 2 cảnh trước, không sát nhân vật
    MAJOR = "KHOA HỌC DỮ LIỆU"
    COLOR = PURPLE
    ENTER, EXIT = "swipe", "jump"
    LOOKS = [dict(head=[DETECTIVE])]
    # Tay trái cầm kính lúp DỰNG ĐỨNG (xoay 45° cho cán chĩa thẳng xuống nắm tay, tròng kính ở trên, dưới cằm); tròng kính tô xanh nhạt
    # cho nổi trên áo đen. (Bản đầu để kính nằm chéo: nắm tay che gần hết cán, chỉ lòi 1 mẩu tam giác nâu – người dùng báo lỗi.)
    LEFT_HOLD = dict(piece="it_magnifier", scale=0.54, grip=(0.93, 0.93), fist_top=True, glass=(205, 235, 250, 235), rot=-45)
    BOARD = [
        # câu 1 – hiện trường vụ án là 1 file Excel
        dict(line=1, at=0.20, kind="info", title="Hiện trường:|file Excel", desc="4 triệu dòng dữ liệu chờ phá án",
             icons=[dict(piece="it_sheet", h=0.68, dx=-0.08, dy=-0.02), dict(piece="it_magnifier", h=0.50, dx=0.22, dy=0.20)]),
        # câu 2–4 – ba cái ghế
        dict(line=2, kind="job", title="Data Analyst / BI", desc="Trả lời câu hỏi của sếp bằng số liệu và biểu đồ",
             icons=[dict(piece="it_linechart", h=0.44, dx=-0.10, dy=-0.17), dict(piece="it_barchart", h=0.44, dx=0.12, dy=0.19)]),
        dict(line=3, kind="job", title="Data Engineer", desc="Xây đường ống gom dữ liệu về một chỗ, sạch và đúng giờ",
             icons=[dict(piece="it_database", h=0.46, dx=0.20, dy=-0.18), dict(piece="it_pipe", h=0.46, dx=-0.10, dy=0.16)]),
        dict(line=4, kind="job", title="Data Scientist", desc="Dự đoán khách nào sắp đi,|món nào sắp hết", icons=["it_crystal"]),
        # câu 5 – chỗ nào cũng cần
        dict(line=5, kind="tile", title="Ngân hàng", icons=["it_money"]),
        dict(line=5, at=0.10, kind="tile", title="Sàn thương mại|điện tử", icons=["it_cart"], rate=1.1),
        dict(line=5, at=0.35, kind="tile", title="Nhà mạng", icons=["it_router"], rate=1.2),
    ]


    # ---------- CHI TIẾT PHỤ (câu 3 – Data Engineer "gom dữ liệu từ khắp nơi về một chỗ, sạch sẽ"): trên sàn rải mấy mẩu DỮ LIỆU BẨN
    # (thẻ nhỏ ghi NULL, #N/A, ???...). Cây chổi quét từ mép trái sang, gom hết về 1 chỗ; tới nơi thì cả đống biến thành 1 bảng tính sạch sẽ.
    JUNK = [("NULL", 62), ("#N/A", 205), ("???", 128), ("NaN", 606), ("12,,5", 688)]     # (chữ trên thẻ, x trên sàn) – 3 thẻ bên trái Alex, 2 thẻ bên phải
    SWEEP_FROM, SWEEP_TO = -150, 630            # cây chổi đi từ x nào tới x nào (630 = khoảng trống giữa Alex và bàn ghế)
    GATHER_AT, CLEAN_AT = 6 / 29, 15 / 29       # câu 3: bắt đầu quét lúc "GOM dữ liệu…" | tới nơi lúc "SẠCH SẼ, đúng giờ"

    def junk_card(self, text):
        """1 mẩu dữ liệu bẩn: thẻ nhỏ nền hồng nhạt, chữ đỏ (vẽ bằng code)."""
        K = 2; f2 = font(FONT_CARD, 26 * K); w = int(f2.getlength(text)) + 36 * K; h = 48 * K
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, h - 1), 14 * K, fill=(255, 226, 222, 255), outline=(40, 40, 40, 255), width=4 * K)
        d.text((w / 2, h / 2 - 2 * K), text, font=f2, fill=RED + (255,), anchor="mm")
        return im.resize((w // K, h // K), Image.LANCZOS)

    def setup(self):
        super().setup()
        r = self.row(3); rnd = np.random.RandomState(7)
        self.t_junk = r["t0"] + 0.10 if r else 1e9
        self.t_sweep = r["cut"](self.GATHER_AT) if r else 1e9
        self.t_clean = r["cut"](self.CLEAN_AT) if r else 1e9
        self.t_data_off = r["t1"] - T_REST if r else 1e9
        self.junk = [dict(im=self.junk_card(text), x=x, y=self.FEET_Y - 30 - 44 * (i % 2), tilt=rnd.uniform(-13, 13),       # so le 2 hàng cho đỡ đè nhau
                          t=self.t_junk + 0.09 * i) for i, (text, x) in enumerate(self.JUNK)]
        self.broom = side_sprite("it_broom", 200)
        self.sheet = side_sprite("side_table", 178)                    # bảng dữ liệu sạch có dấu tích (it_sheet bị chê không đẹp)
        self.spark2 = load("fx_sparkles")
        if r:
            for i, j in enumerate(self.junk): self.sound(j["t"] + 0.05, "pop", rate=0.8 + 0.05 * i, gain=0.7)
            self.sound(self.t_sweep + 0.10, "sweep")                    # tiếng chổi quét 4 nhát
            self.sound(self.t_clean + 0.12, "ting")                     # sạch bong
            self.sound(self.t_clean + 0.20, "sparkle", gain=0.7)

    def draw_back(self, f, t):
        super().draw_back(f, t)
        if not self.t_junk <= t < self.t_data_off + 0.2:
            return
        out = 1 - ease((t - self.t_data_off) / 0.15)
        k = min(max((t - self.t_sweep) / max(self.t_clean - self.t_sweep, 0.1), 0.0), 1.0)
        bx = self.SWEEP_FROM + (self.SWEEP_TO - self.SWEEP_FROM) * k    # vị trí cây chổi (đi đều tay từ trái sang phải)
        if t < self.t_clean:
            for i, j in enumerate(self.junk):                           # thẻ nào chổi đã quét tới thì bị đẩy đi trước chổi, dồn thành đống
                if t < j["t"]:
                    continue
                pushed = bx + 70 + 16 * (i % 3) > j["x"]
                x = max(j["x"], bx + 70 + 16 * (i % 3)) if pushed else j["x"]
                jig = 6 * math.sin(30 * t + i) if pushed else 0.0
                paste(f, j["im"], x, j["y"] - abs(jig), pop(t, j["t"]), j["tilt"] + 2 * jig)
        else:                                                           # gom xong: cả đống đổi thành bảng tính sạch + sao lấp lánh
            u = t - self.t_clean
            on_floor(f, self.sheet, self.SWEEP_TO + 55, self.FEET_Y - 4, scale=pop(t, self.t_clean) * out, shadow=self.shadow)
            if u < 0.9:
                s = 0.42 * pop(t, self.t_clean, 0.25) * (1 - ease((u - 0.6) / 0.3))
                paste(f, self.spark2, self.SWEEP_TO + 140, self.FEET_Y - 185, s); paste(f, self.spark2.transpose(Image.FLIP_LEFT_RIGHT), self.SWEEP_TO - 35, self.FEET_Y - 150, s * 0.8)
        # cây chổi: nghiêng theo nhịp quét; quét xong thì đi tiếp ra khỏi khung bên phải
        if t >= self.t_sweep - 0.01:
            x = bx if t < self.t_clean else self.SWEEP_TO + 2400 * (t - self.t_clean) ** 1.3
            on_floor(f, self.broom, x, self.FEET_Y - 4, lift=4 * abs(math.sin(13 * t)), rot=-18 + 9 * math.sin(13 * t), scale=out)


if __name__ == "__main__":
    scenelib.run(KHDL)
