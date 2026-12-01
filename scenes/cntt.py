# scenes/cntt.py – Cảnh ngành CÔNG NGHỆ THÔNG TIN (ngành thứ 3 của "Hội viết phần mềm").
#   python3 scenes/cntt.py [--still 3,12] [--lines 1-2]   → output/clips/<NAME>.mp4 + .srt + _tile.png
# Vào cảnh: tay đang hạ sau cú QUẸT của cảnh Hệ thống thông tin. Ra cảnh: nhảy vọt lên (sang hội kế tiếp).
# Khung chung của các cảnh ngành (mặt trắng, thẻ job, phụ kiện) nằm trong nganh.py.
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "pipeline")); sys.path.insert(0, HERE)
import math
import scenelib
from scenelib import T_REST, pop, ease, paste
from nganh import NganhScene, side_sprite

# Kịch bản: viết giống scenes/intro.py. `arm`: dáng trong POSES (scenelib.py) + "point_screen", "cheer" (nganh.py).
SCRIPT = [
    dict(id=1, head="grin", arm=[("spread", 0.0), ("hang", 0.30)], prop=None, dur=None,
         text="Công nghệ thông tin, cái tên nghe chung chung nhất trường, và đúng là nó chung thiệt: lập trình, cơ sở dữ liệu, mạng, "
              "bảo mật, AI, mỗi thứ một ít."),
    dict(id=2, head="neutral", arm=[("point_screen", 0.0), ("hang", 0.55)], prop=None, dur=None,
         text="Nhờ vậy ra trường rất linh hoạt: làm web, làm app, triển khai và vận hành hệ thống cho doanh nghiệp, hoặc làm tư vấn giải pháp, "
              "tức là người nghe khách than rồi chỉ ra nên xài cái gì."),
    dict(id=3, head=[("neutral", 0.0), ("surprised", 0.19), ("grin", 0.50)], arm=[("hang", 0.0), ("point_screen", 0.50), ("hang", 0.82)],
         prop=None, dur=None,     # ở 0.19: nhảy nhẹ đổi mũ sang băng đô (xem LOOKS)
         text="Điểm đặc biệt là chương trình Việt Nhật: học IT kèm tiếng Nhật. Ra trường làm kỹ sư cầu nối, đứng giữa khách Nhật và đội dev Việt."),
    dict(id=4, head="nervous", arm="hang_shake", prop=None, dur=None,
         text="Nghề này nghe rất sang, cho tới khi bạn phải dịch câu khách muốn đổi yêu cầu sao cho cả đội dev không khóc."),
]

# Phụ kiện (đơn vị và cách đặt: xem rig.overlay). Số đo đã thử trên ảnh nhân vật cho khớp eo / ngực / trán.
CAP = dict(piece="acc_cap", w=1.00, y=-0.09)                      # mũ lưỡi trai (đã thu nhỏ: cỡ 1.17 bị chê to): vành mũ nằm trên lông mày, tóc lòi ra 2 bên
BADGE = dict(piece="acc_lanyard", w=0.42, y=0.03)                 # thẻ nhân viên: 2 đầu dây giấu sau cằm
HACHIMAKI = dict(piece="acc_hachimaki", w=1.34, y=0.15, ax=0.39)  # băng đô: nằm trên lông mày; ax = tâm dải băng (đuôi vải lệch phải)


class CNTT(NganhScene):
    NAME = "05_cntt"
    VOICE = "cntt"
    SCRIPT = SCRIPT
    BG = "bg_office_clean"
    DECOR = [dict(piece="it_coffee", cx=826, base=914, h=158)]     # tách cà phê có dĩa đặt trên bàn, đúng chỗ cái ly cũ (ly cũ giờ Alex cầm)
    MAJOR = "CÔNG NGHỆ THÔNG TIN"
    BALANCE = False                                # giữ cách ngắt dòng của bản đã duyệt (xem nganh.py)
    ENTER, EXIT = "swipe", "jump"
    # (Bản đầu đeo thắt lưng đồ nghề acc_toolbelt – người dùng chê xấu nên đổi sang mũ lưỡi trai.)
    LOOKS = [dict(head=[CAP], body=[BADGE]),                                      # dân IT đa năng: mũ lưỡi trai + thẻ nhân viên
             # tới "chương trình Việt Nhật": NHẢY NHẸ 1 cái đổi mũ sang băng đô (cú nhảy duy nhất còn lại giữa các cảnh ngành).
             # (Bản trước tay phải còn giơ cây que treo lồng đèn jp_lantern – người dùng chê "cầm lồng đèn xấu quá" → bỏ.)
             dict(line=3, at=0.19, head=[HACHIMAKI], body=[BADGE], hop=True)]
    BOARD = [
        # câu 1 – học gì: mỗi thứ một ít
        dict(line=1, at=0.530, kind="chip", text="Lập trình", icon="it_laptop"),
        dict(line=1, at=0.594, kind="chip", text="Cơ sở dữ liệu", icon="it_database"),
        dict(line=1, at=0.719, kind="chip", text="Mạng", icon="it_router"),
        dict(line=1, at=0.750, kind="chip", text="Bảo mật", icon="it_lock"),
        dict(line=1, at=0.812, kind="chip", text="AI", icon="it_chip"),
        # câu 2 – ba cái ghế đọc liền nhau
        dict(line=2, at=0.175, kind="mini", title="Web / App Developer", icons=["it_laptop"]),
        dict(line=2, at=0.275, kind="mini", title="Triển khai & vận hành hệ thống", icons=["it_server"], rate=1.1),
        dict(line=2, at=0.525, kind="mini", title="Tư vấn giải pháp", icons=["it_briefcase"], rate=1.2),
        # câu 3 – chương trình Việt Nhật
        dict(line=3, at=0.48, kind="job", title="Kỹ sư cầu nối (BrSE)", desc="Chương trình Việt Nhật: đứng giữa khách Nhật và đội dev Việt",
             icons=[dict(piece="fx_speech_bubble", h=0.50, dx=-0.10, dy=-0.14), dict(piece="fx_speech_bubble", h=0.50, dx=0.12, dy=0.16, flip=True)]),
    ]
    WALL = [dict(piece="jp_fuji", line=3, at=0.19, cx=150, cy=150, h=200)]        # tranh núi Phú Sĩ treo bên trái, CAO hơn đầu nhân vật


    # ---------- CHI TIẾT PHỤ (câu 1 – "lập trình, cơ sở dữ liệu, mạng, bảo mật, AI, mỗi thứ một ít"): đọc tới món nào thì 1 hình nhỏ bật ra
    # rồi cả 5 hình bay vòng quanh phía trên đầu Alex như 1 cái vòng. Nửa vòng phía sau vẽ SAU nhân vật, nửa phía trước vẽ TRƯỚC → có chiều sâu.
    ORBIT = [("it_codewin", 17 / 32), ("it_database", 19 / 32), ("it_router", 23 / 32), ("it_lock", 24 / 32), ("it_brain", 26 / 32)]   # (hình, lúc hiện)
    ORBIT_RX, ORBIT_RY, ORBIT_T = 225, 58, 4.2      # bán kính ngang / dọc của vòng bay (px), thời gian bay hết 1 vòng (giây)
    ORBIT_H = 78                                    # chiều cao mỗi hình

    def setup(self):
        super().setup()
        r = self.row(1)
        self.orbit = [dict(im=side_sprite(name, self.ORBIT_H, px=9), t=r["cut"](frac) if r else 1e9) for name, frac in self.ORBIT]
        self.t_orbit_off = r["t1"] - T_REST if r else 1e9
        self.orbit_c = (self.CHAR_X, self.FEET_Y - self.char.height + 20)        # tâm vòng bay: ngang đỉnh tóc
        for i, o in enumerate(self.orbit):
            if r: self.sound(o["t"] + 0.05, "pop", rate=1.0 + 0.08 * i)

    def draw_orbit(self, f, t, front):
        """Vẽ các hình đang ở nửa vòng phía trước (front=True) hoặc phía sau."""
        if t >= self.t_orbit_off + 0.2:
            return
        out = 1 - ease((t - self.t_orbit_off) / 0.15)
        for i, o in enumerate(self.orbit):
            if t < o["t"]:
                continue
            a = 2 * math.pi * (t / self.ORBIT_T + i / len(self.orbit))          # góc trên vòng bay; sin > 0 = nửa phía trước (gần người xem)
            depth = math.sin(a)
            if (depth > 0) != front:
                continue
            x = self.orbit_c[0] + self.ORBIT_RX * math.cos(a); y = self.orbit_c[1] + self.ORBIT_RY * depth
            paste(f, o["im"], x, y, pop(t, o["t"]) * out * (1 + 0.12 * depth))   # ở gần thì to hơn một chút

    def draw_back(self, f, t):
        super().draw_back(f, t)
        self.draw_orbit(f, t, front=False)

    def draw_front(self, f, t):
        super().draw_front(f, t)
        self.draw_orbit(f, t, front=True)


if __name__ == "__main__":
    scenelib.run(CNTT)
