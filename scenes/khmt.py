# scenes/khmt.py – Cảnh ngành KHOA HỌC MÁY TÍNH (ngành đầu tiên của "Hội dữ liệu & AI").
#   python3 scenes/khmt.py [--still 3,12] [--lines 1-2]   → output/clips/<NAME>.mp4 + .srt + _tile.png
# Vào cảnh: Alex rơi xuống đáp đất (nối với cú nhảy cuối cảnh Công nghệ thông tin). Ra cảnh: QUẸT tay sang cảnh Trí tuệ nhân tạo.
# Khung chung của các cảnh ngành (mặt trắng, thẻ job, phụ kiện) nằm trong nganh.py.
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "pipeline")); sys.path.insert(0, HERE)
import math
import numpy as np
from PIL import Image
import scenelib
from scenelib import T_REST, pop, ease, paste, load
from nganh import NganhScene, side_sprite, on_floor
from ttnt import TTNT
from khdl import PURPLE

SCRIPT = [
    dict(id=1, head=[("think", 0.0), ("grin", 0.66)], arm=[("think", 0.0), ("hang", 0.48)], prop=None, dur=None,
         text="Khoa học máy tính là ngành hỏi tại sao nhiều nhất trường. Người ta xài thuật toán, còn ngành này ngồi nghĩ ra thuật toán."),
    dict(id=2, head=[("neutral", 0.0), ("grin", 0.40)], arm=[("point_screen", 0.0), ("hang", 0.50)], prop=None, dur=None,
         text="Học nặng thuật toán với toán, rồi rẽ nhánh: trí tuệ nhân tạo, xử lý ngôn ngữ tự nhiên, thị giác máy tính."),
    dict(id=3, head="grin", arm=[("point_screen", 0.0), ("hang", 0.40)], prop=None, dur=None,
         text="Ra trường, đường thứ nhất là vô phòng nghiên cứu phát triển của công ty, làm Research Engineer: biến bài báo khoa học "
              "thành thứ chạy được."),
    dict(id=4, head=[("neutral", 0.0), ("wink", 0.72)], arm=[("spread", 0.0), ("hang", 0.35)], prop=None, dur=None,
         text="Đường thứ hai là làm kỹ sư cho mấy bài toán khó: tìm kiếm, gợi ý, tối ưu. Mấy chỗ mà code chạy được là chưa đủ, phải chạy nhanh."),
    dict(id=5, head=[("grin", 0.0), ("wink", 0.70)], arm=[("hang", 0.0), ("point_viewer", 0.45), ("hang", 0.72)], prop=None, dur=None,
         text="Đường thứ ba là học lên thạc sĩ, tiến sĩ, rồi quay lại dạy tụi mình. Vòng tuần hoàn của tri thức."),
]

GLASSES = dict(piece="acc_glasses", w=0.86, y=0.52, dx=-0.05)             # kính tròn (cùng số đo đã chỉnh ở cảnh Bản đồ)
# Mũ cử nhân đội LỆCH: nhỏ, hạ thấp cho ôm vào tóc, nghiêng 14° về bên PHẢI (tua rua rủ xuống phía thấp) và đặt hơi lệch phải.
# Người dùng chọn kiểu này sau khi xem 2 ảnh thử (đội thẳng trên đỉnh tóc, đội to kín đầu, nghiêng trái đều không được chọn);
# dx = 0.06 là sau khi họ bảo "nhích về bên trái 1 ít" so với bản thử dx = 0.14. ax = tâm chóp mũ (tua rua lệch phải).
CAP_COLOR = (70, 74, 88)         # màu mũ cử nhân: đen than (hơi xanh, sáng hơn tóc một chút để mũ không chìm vào tóc đen)


def dark_cap(color=CAP_COLOR):
    """Mũ cử nhân ĐỔI MÀU bằng code: mảnh gốc acc_gradcap màu đỏ đô, người dùng chê "đỏ giống mũ vua" và bảo đổi sang đen.
    Điểm ảnh nào ĐỎ (kênh đỏ lớn hơn hẳn kênh xanh lá) thì thay bằng `color`, giữ nguyên độ sáng tối của nó; nét viền đen và dây tua vàng
    không phải màu đỏ nên giữ nguyên."""
    a = np.array(load("acc_gradcap")).astype(np.float32)
    r, g = a[..., 0], a[..., 1]
    k = np.clip((r - 1.6 * g) / 40, 0, 1)[..., None]                 # độ "đỏ" của từng điểm ảnh: 0 = không đỏ … 1 = đỏ hẳn
    shade = np.clip(r / 195, 0, 1)[..., None]                        # sáng tối của điểm ảnh gốc (195 = chỗ đỏ sáng nhất)
    a[..., :3] = a[..., :3] * (1 - k) + np.array(color, np.float32) * shade * k
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


GRADCAP = dict(im=dark_cap(), w=0.94, y=-0.11, ax=0.40, dx=0.06, rot=-14)


class KHMT(NganhScene):
    NAME = "06_khmt"
    VOICE = "khmt"
    SCRIPT = SCRIPT
    BG = "bg_lab"
    MAJOR = "KHOA HỌC MÁY TÍNH"
    COLOR = PURPLE
    ENTER, EXIT, NEXT = "land", "swipe", TTNT
    LOOKS = [dict(head=[GLASSES, GRADCAP])]        # dân nghiên cứu: kính tròn + mũ cử nhân
    BOARD = [
        # câu 1 – người ta xài, ngành này nghĩ ra
        dict(line=1, at=0.24, kind="pic", piece="fx_question", x=0.82, y=0.24, h=0.42, sfx="boing"),
        dict(line=1, at=0.48, kind="say", side="L", text="Người ta: xài thuật toán", size=40),
        dict(line=1, at=0.68, kind="say", side="R", text="Ngành này: nghĩ ra thuật toán!", size=40, rate=1.15),
        dict(line=1, at=0.84, kind="pic", piece="fx_bulb", x=0.16, y=0.76, h=0.42, sfx="ting"),
        # câu 2 – học gì, rẽ nhánh nào
        dict(line=2, kind="chip", text="Thuật toán"),
        dict(line=2, at=0.174, kind="chip", text="Toán"),
        dict(line=2, at=0.391, kind="chip", text="Trí tuệ nhân tạo"),
        dict(line=2, at=0.565, kind="chip", text="Xử lý ngôn ngữ"),
        dict(line=2, at=0.826, kind="chip", text="Thị giác máy tính"),
        # câu 3–5 – ba con đường = ba cái ghế
        dict(line=3, kind="job", title="Research Engineer", desc="Phòng R&D: biến bài báo khoa học|thành thứ chạy được", icons=["it_flask"]),
        dict(line=4, kind="job", title="Kỹ sư thuật toán", desc="Làm phần lõi khó: tìm kiếm, gợi ý, tối ưu", icons=["it_rubik"]),
        dict(line=5, kind="job", title="Giảng viên|Nghiên cứu viên", desc="Học lên thạc sĩ, tiến sĩ rồi quay lại dạy và nghiên cứu",
             icons=["it_gradcap"]),
    ]


    # ---------- CHI TIẾT PHỤ (câu 1 – "Người ta xài thuật toán, còn ngành này ngồi NGHĨ RA thuật toán"): 1 khối rubik còn lộn xộn đứng
    # bên trái Alex, tới "Người ta xài…" thì vừa nảy vừa lộn vòng; tới "nghĩ ra thuật toán" thì nảy cú chót, "ting" 1 cái thành khối đã giải xong.
    CUBE_X, CUBE_H = 165, 150
    CUBE_GO, CUBE_DONE = 12 / 25, 21 / 25       # câu 1: bắt đầu nảy lúc "NGƯỜI TA xài…" | giải xong lúc "…NGHĨ RA thuật toán"
    CUBE_HOP, CUBE_UP = 0.46, 70                # mỗi cú nảy dài bao nhiêu giây, cao bao nhiêu px

    def setup(self):
        super().setup()
        self.cube = [side_sprite("it_rubik", self.CUBE_H), side_sprite("side_rubik2_done", self.CUBE_H)]     # [lộn xộn, đã giải] – cả 2 đều là 2×2
        # (bản đầu dùng hình rubik 3×3 đã giải – người dùng thắc mắc "sao 2×2 thành 3×3")
        self.spark2 = load("fx_sparkles")
        r = self.row(1)
        self.t_cube = r["t0"] + 0.10 if r else 1e9
        self.t_cube_go = r["cut"](self.CUBE_GO) if r else 1e9
        self.t_cube_done = r["cut"](self.CUBE_DONE) + 0.30 if r else 1e9
        self.t_cube_off = r["t1"] - T_REST if r else 1e9
        if r:
            self.sound(self.t_cube + 0.05, "pop_big", rate=0.9)
            n_hop = int((self.t_cube_done - self.t_cube_go) / self.CUBE_HOP)
            for i in range(1, n_hop + 1):                               # mỗi lần chạm sàn kêu "póc", cao dần như đang tới gần lời giải
                self.sound(self.t_cube_go + i * self.CUBE_HOP, "pop", rate=0.9 + 0.09 * i, gain=0.8)
            self.sound(self.t_cube_done + 0.02, "ting")
            self.sound(self.t_cube_done + 0.10, "sparkle", gain=0.7)

    def draw_back(self, f, t):
        super().draw_back(f, t)
        if not self.t_cube <= t < self.t_cube_off + 0.2:
            return
        out = 1 - ease((t - self.t_cube_off) / 0.15)
        floor, x = self.FEET_Y - 4, self.CUBE_X
        done = t >= self.t_cube_done
        lift = rot = 0.0
        if self.t_cube_go <= t < self.t_cube_done:                      # đang "giải": nảy liên tục, mỗi cú nảy lộn 1/4 vòng
            u = (t - self.t_cube_go) / self.CUBE_HOP
            lift = self.CUBE_UP * abs(math.sin(math.pi * u)); rot = -90 * (int(u) + ease(u - int(u)))
        s = pop(t, self.t_cube) * out
        if done:                                                        # giải xong: phóng to 1 nhịp rồi đứng yên, sao lấp lánh 2 bên
            v = t - self.t_cube_done; s *= 1 + 0.22 * math.sin(math.pi * min(v / 0.30, 1.0))
            if v < 0.9:
                s2 = 0.42 * pop(t, self.t_cube_done, 0.25) * (1 - ease((v - 0.6) / 0.3))
                paste(f, self.spark2, x + 105, floor - self.CUBE_H - 10, s2); paste(f, self.spark2.transpose(Image.FLIP_LEFT_RIGHT), x - 100, floor - self.CUBE_H + 30, s2 * 0.8)
        on_floor(f, self.cube[1 if done else 0], x, floor, lift=lift, scale=s, rot=rot, shadow=self.shadow)


if __name__ == "__main__":
    scenelib.run(KHMT)
