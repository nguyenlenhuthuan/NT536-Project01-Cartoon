# scenes/ktpm.py – Cảnh ngành KỸ THUẬT PHẦN MỀM (ngành đầu tiên của "Hội viết phần mềm").
#   python3 scenes/ktpm.py [--still 3,12] [--lines 1-2]   → output/clips/<NAME>.mp4 + .srt + _tile.png
# Vào cảnh: Alex rơi xuống đáp đất (nối với cú nhảy cuối cảnh Bản đồ). Ra cảnh: QUẸT tay, nền trượt sang cảnh Hệ thống thông tin.
# Khung chung của các cảnh ngành (mặt trắng, thẻ job, phụ kiện) nằm trong nganh.py.
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "pipeline")); sys.path.insert(0, HERE)
import math
import scenelib
from scenelib import T_REST, ease, paste
from nganh import NganhScene, side_sprite, on_floor
from httt import HTTT

SCRIPT = [
    dict(id=1, head="grin", arm=[("wave", 0.0), ("hang", 0.22)], prop=None, dur=None,
         text="Mở màn là Kỹ thuật phần mềm, ngành đông dân nhất làng. Học đủ một vòng đời của cái app: phân tích, thiết kế, viết code, "
              "kiểm thử, rồi nuôi nó tới già."),
    dict(id=2, head=[("neutral", 0.0), ("grin", 0.62)], arm=[("point_screen", 0.0), ("hang", 0.40)], prop=None, dur=None,
         text="Ra trường phổ biến nhất là Developer. Frontend lo cái bạn nhìn thấy, Backend lo cái bạn không thấy mà sập là biết liền, "
              "Mobile thì lo cái app trong điện thoại bạn."),
    dict(id=3, head=[("think", 0.0), ("grin", 0.50)], arm=[("think", 0.0), ("hang", 0.50)], prop=None, dur=None,
         text="Kế bên là QA, hay Tester: nghề được trả lương để bắt lỗi người khác. Nghe sướng, nhưng phải bắt có tâm, có bằng chứng, "
              "có kịch bản test đàng hoàng."),
    dict(id=4, head="grin", arm=[("cheer", 0.0), ("hang", 0.40)], prop=None, dur=None,
         text="UIT còn có hẳn hướng Phát triển Game. Tức là có người đi làm mà sếp hỏi chơi game chưa em, là hỏi thiệt."),
    dict(id=5, head="wink", arm="hang", prop=None, dur=None,
         text="Lên vài năm thì thành Tech Lead: code ít lại, họp nhiều lên, và bắt đầu nói câu để anh review cái này."),
]

# Tai nghe bản vẽ lại (acc_headphones2): quai trắng mảnh nổi trên tóc đen, chụp tai gọn đúng 2 tai.
# (Bản đầu acc_headphones quai đen chìm vào tóc, chụp tai to che má – người dùng chê xấu.)
HEADPHONES = dict(piece="acc_headphones2", w=1.26, y=0.03)      # (bản đầu w=1.15, y=0.06 – người dùng bảo cho tai nghe to ra một chút)


class KTPM(NganhScene):
    NAME = "03_ktpm"
    VOICE = "ktpm"
    SCRIPT = SCRIPT
    BG = "bg_office_clean"                         # nền văn phòng đã xoá cái ly trên bàn (cut.py) – cái ly đó giờ nằm trong tay Alex
    DECOR = [dict(piece="it_coffee", cx=826, base=914, h=158)]     # tách cà phê có dĩa đặt trên bàn, đúng chỗ cái ly cũ (ly cũ giờ Alex cầm)
    MAJOR = "KỸ THUẬT PHẦN MỀM"
    BALANCE = False                                # giữ cách ngắt dòng của bản đã duyệt (xem nganh.py)
    ENTER, EXIT, NEXT = "land", "swipe", HTTT
    LOOKS = [dict(head=[HEADPHONES])]              # dân dev: đội tai nghe...
    COFFEE = True                                  # ...và tay trái cầm cái ly sứ có quai (it_mug)
    BOARD = [
        # câu 1 – học gì: một vòng đời của cái app
        dict(line=1, at=0.606, kind="chip", text="Phân tích"),
        dict(line=1, at=0.667, kind="chip", text="Thiết kế"),
        dict(line=1, at=0.727, kind="chip", text="Viết code"),
        dict(line=1, at=0.788, kind="chip", text="Kiểm thử"),
        dict(line=1, at=0.848, kind="chip", text="Vận hành"),
        # câu 2–5 – bốn cái ghế
        dict(line=2, kind="job", title="Developer", desc="Viết ra cái app: Frontend, Backend, Mobile",
             icons=[dict(piece="it_laptop", h=0.62, dx=-0.08, dy=-0.10), dict(piece="it_phone", h=0.46, dx=0.30, dy=0.22)]),
        dict(line=3, kind="job", title="QA / Tester", desc="Bắt lỗi trước khi người dùng bắt được",
             icons=[dict(piece="it_bug", h=0.54, dx=-0.10, dy=-0.06), dict(piece="it_magnifier", h=0.78, dx=0.10, dy=0.08)]),
        dict(line=4, kind="job", title="Game Developer", desc="Lập trình game, chơi game là một phần công việc", icons=["it_gamepad"]),
        dict(line=5, kind="job", title="Tech Lead", desc="Dẫn dắt kỹ thuật cho cả nhóm", icons=[dict(piece="it_coffee", h=0.74)]),
    ]


    # ---------- CHI TIẾT PHỤ (câu 3 – Tester "bắt lỗi người khác"): con bọ bò từ mép trái vào, bị kính lúp chụp lại cái "póc"
    BUG_H, BUG_FROM, BUG_TO = 92, -80, 180      # con bọ: cao bao nhiêu px, bò từ x nào tới x nào (bên trái Alex)
    BUG_CATCH = 11 / 31                         # lúc bị bắt = "…để BẮT LỖI người khác" (phần lời đã đọc của câu 3)

    def setup(self):
        super().setup()
        self.bug, self.lens = side_sprite("it_bug", self.BUG_H), side_sprite("side_lens", 285)     # kính lúp viền mảnh (it_magnifier bị chê viền dày)
        r = self.row(3)
        self.t_bug = r["t0"] + 0.10 if r else 1e9
        self.t_catch = r["cut"](self.BUG_CATCH) if r else 1e9
        self.t_bug_off = r["t1"] - T_REST if r else 1e9
        if r:
            self.sound(self.t_catch - 0.10, "scuttle")                  # tiếng con bọ chạy lạch cạch, dứt ngay trước lúc bị bắt
            self.sound(self.t_catch + 0.02, "pop_big", rate=1.3)        # "póc": kính lúp chụp xuống

    def draw_back(self, f, t):
        super().draw_back(f, t)
        if not self.t_bug <= t < self.t_bug_off + 0.2:
            return
        out = 1 - ease((t - self.t_bug_off) / 0.15)                     # hết câu: thu nhỏ biến mất
        floor = self.FEET_Y - 4
        if t < self.t_catch:                                            # đang bò: lắc lư thân như đang rảo chân, nhấp nhô nhẹ
            k = min((t - self.t_bug) / max(self.t_catch - 0.10 - self.t_bug, 0.1), 1.0)
            x = self.BUG_FROM + (self.BUG_TO - self.BUG_FROM) * k
            on_floor(f, self.bug, x, floor, lift=3 * abs(math.sin(22 * t)), rot=7 * math.sin(22 * t), shadow=self.shadow)
        else:                                                           # bị bắt: đứng khựng, run bần bật dưới mặt kính (to ra như được phóng đại)
            u = t - self.t_catch
            on_floor(f, self.bug, self.BUG_TO + 3 * math.sin(60 * t) * (u < 0.5), floor, scale=1.22 * out, shadow=self.shadow)
        # kính lúp: rơi từ trên xuống trong 0.16s, tâm mặt kính (ở 38,7% ngang, 33,4% dọc của mảnh side_lens) trùng tâm con bọ
        d = t - (self.t_catch - 0.16)
        if d >= 0:
            lw, lh = self.lens.size; cy = floor - self.BUG_H * 0.55
            drop = -420 * (1 - ease(d / 0.16))
            s = out * (1 + 0.10 * math.sin(math.pi * min(max(t - self.t_catch, 0) / 0.25, 1.0)))     # chạm xuống thì nảy to 1 nhịp
            paste(f, self.lens, self.BUG_TO + (0.5 - 0.387) * lw * s, cy + (0.5 - 0.334) * lh * s + drop, s)


if __name__ == "__main__":
    scenelib.run(KTPM)
