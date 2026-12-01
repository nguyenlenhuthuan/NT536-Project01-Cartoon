# scenes/tkvm.py – Cảnh ngành THIẾT KẾ VI MẠCH (ngành thứ 2 của "Hội phần cứng").
#   python3 scenes/tkvm.py [--still 3,12] [--lines 1-2]   → output/clips/<NAME>.mp4 + .srt + _tile.png
# Vào cảnh: tay đang hạ sau cú QUẸT của cảnh Kỹ thuật máy tính. Ra cảnh: nhảy vọt lên (sang hội kế tiếp).
# Alex đội mũ trùm tóc phòng sạch, TAY PHẢI (tay làm điệu bộ) nắm TẤM WAFER (đĩa silicon in hàng trăm con chip): vừa cầm vừa giơ lên lắc
# rồi đưa ra chỉ lên bảng; riêng câu 3 – nói về lỗi của con chip – thì đổi sang cầm CON CHIP (chỉ có sao vàng lấp lánh, không nhảy), sang câu 4 lại về tấm wafer.
# (Bản trước tay TRÁI duỗi thẳng dang ra cầm đồ, đứng yên suốt cảnh – người dùng chê nhìn như tay bị trật, bảo chuyển sang tay phải.)
# (Các bản trước cho đeo khẩu trang phòng sạch – đã bỏ: người xem không hiểu vì sao ngành này lại đeo khẩu trang, mà còn che mất miệng.)
# Khung chung của các cảnh ngành (mặt trắng, thẻ job, phụ kiện) nằm trong nganh.py.
import os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "pipeline")); sys.path.insert(0, HERE)
import math
import scenelib
from scenelib import W, load, pop, ease, bump
from nganh import NganhScene, side_sprite, on_floor, smoke

ORANGE = (240, 140, 36)          # màu của "Hội phần cứng" (giống ở cảnh Bản đồ)

# Tay phải cầm đồ suốt cảnh → chỉ dùng các dáng có trong nganh.hold_right: hang, hang_shake, point_screen (đưa món đồ ra chỉ bảng),
# show (giơ lên lắc), show_point (lắc ~1 giây rồi chỉ), wave, cheer. KHÔNG dùng "think" / "yeah" (cần bàn tay rảnh).
SCRIPT = [
    dict(id=1, head=[("surprised", 0.0), ("grin", 0.50)], arm=[("point_screen", 0.0), ("hang", 0.30), ("show", 0.50), ("hang", 0.84)],
         prop=None, dur=None,
         text="Thiết kế vi mạch, ngành mới và đang được nhắc tên rất nhiều. Làm ra con chip: thứ nhỏ bằng móng tay mà chứa hàng tỉ linh kiện."),
    dict(id=2, head=[("grin", 0.0), ("wink", 0.72)], arm=[("show_point", 0.0), ("hang", 0.50)], prop=None, dur=None,
         text="Kỹ sư thiết kế số viết ra mạch logic bằng code. Đúng rồi, phần cứng mà cũng viết bằng code. Chạy đâu cũng không thoát."),
    dict(id=3, head=[("think", 0.0), ("nervous", 0.50)], arm=[("show", 0.0), ("hang", 0.45)], prop=None, dur=None,
         text="Kỹ sư kiểm chứng: tìm lỗi trước khi đem chip đi sản xuất. Vì con chip lỗi mà đã ra lò thì không có bản cập nhật nào cứu nổi."),
    dict(id=4, head=[("neutral", 0.0), ("grin", 0.80)], arm=[("show_point", 0.0), ("hang", 0.50)], prop=None, dur=None,
         text="Kỹ sư Physical Design: xếp hàng tỉ linh kiện đó lên một miếng silicon sao cho vừa chỗ, chạy nhanh, không nóng. "
              "Xếp hình cấp độ cuối."),
    dict(id=5, head=[("neutral", 0.0), ("nervous", 0.62)], arm=[("hang", 0.0), ("hang_shake", 0.62)], prop=None, dur=None,
         text="Đặc sản của ngành là ngày tape-out: ngày chốt thiết kế gửi đi nhà máy. Trước ngày đó, cả đội không ai dám thở mạnh."),
]

# ---- Mũ trùm tóc phòng sạch
# Bản đầu (w=1.26, nguyên tỉ lệ, cao 280px) bị người dùng chê "bự quá, giống mũ đầu bếp". Mũ không thu nhỏ tuỳ ý được vì phải che hết mái tóc
# dựng: đã đo trên 3 ảnh đầu, cỡ nhỏ nhất + dẹt nhất mà tóc chỉ lòi ra vài chục px là rộng 1.17 lần mặt, ép dẹt còn 88% chiều cao (cao ~229px),
# đáy vành mũ ở giữa đầu (ngay trên lông mày).
CAP_W, CAP_FLAT, CAP_BOTTOM = 1.17, 0.88, 0.50


def fit_cap():
    """Mũ trùm tóc đã ép dẹt → dict cho rig.overlay (im, w, y)."""
    src = load("acc_bouffant")
    im = src.resize((src.width, int(src.height * CAP_FLAT)), Image.LANCZOS)
    h_on_head = im.height * (342 * CAP_W) / im.width                     # chiều cao mũ khi đã đặt lên đầu (px ảnh đầu; mặt rộng 342)
    return dict(im=im, w=CAP_W, y=CAP_BOTTOM - h_on_head / 404)


BOUFFANT = fit_cap()

# Món đồ trong tay phải (tham số của nganh.cup_arm, mảnh tay armR_fist): grip = điểm trên món đồ đặt vào giữa nắm tay. Đặt sát mép TRÊN
# của món đồ (y nhỏ) → món đồ nằm hẳn ở ĐẦU TAY, che nửa ngoài của nắm tay, cẳng tay lộ rõ giữa tay áo và món đồ. rest = góc nghỉ của cánh tay.
WAFER = dict(piece="it_wafer", scale=0.86, grip=(0.50, 0.14), rest=30)
CHIP = dict(piece="it_chip", scale=0.80, grip=(0.50, 0.24))        # con chip có hàng chân thò ra → lùi vào thêm cho THÂN chip che nắm tay


class TKVM(NganhScene):
    NAME = "12_tkvm"
    VOICE = "tkvm"
    SCRIPT = SCRIPT
    BG = "bg_cleanroom"
    MAJOR = "THIẾT KẾ VI MẠCH"
    COLOR = ORANGE
    ENTER, EXIT = "swipe", "jump"
    RIGHT_HOLD = WAFER
    LOOKS = [dict(head=[BOUFFANT]),                          # câu 1–2: cầm tấm wafer
             dict(line=3, head=[BOUFFANT], right_hold=CHIP), # câu 3 (kiểm chứng: tìm lỗi của con chip): đổi sang con chip
             dict(line=4, head=[BOUFFANT])]                  # câu 4–5 (miếng silicon, gửi đi nhà máy): về lại tấm wafer
    BOARD = [
        # câu 1 – làm ra con chip
        dict(line=1, at=0.464, kind="info", title="Làm ra con chip", desc="Nhỏ bằng móng tay,|chứa hàng tỉ linh kiện",
             icons=[dict(piece="it_wafer", cell="tl"), dict(piece="it_chip", cell="br")]),
        # câu 2–4 – ba cái ghế
        dict(line=2, kind="job", title="Kỹ sư thiết kế số|(Digital Design)", desc="Viết ra mạch logic của con chip|bằng code",
             icons=[dict(piece="it_logicgate", cell="tl"), dict(piece="it_laptop", cell="br")]),
        dict(line=3, kind="job", title="Kỹ sư kiểm chứng|(Verification)", desc="Tìm lỗi trước khi đem chip|đi sản xuất",
             icons=[dict(piece="it_chip", h=0.56, dx=-0.10, dy=-0.06), dict(piece="it_magnifier", h=0.60, dx=0.14, dy=0.14)]),
        dict(line=4, kind="job", title="Kỹ sư|Physical Design", desc="Xếp hàng tỉ linh kiện lên silicon:|vừa chỗ, chạy nhanh, không nóng",
             icons=["it_puzzle"]),
        # câu 5 – ngày cả đội nín thở
        dict(line=5, kind="info", title="Ngày tape-out", desc="Chốt thiết kế, gửi đi nhà máy.|Cả đội không ai dám thở mạnh",
             icons=[dict(piece="it_calendar", cell="tl"), dict(piece="it_factory", cell="br")]),
    ]


    # ---------- CHI TIẾT PHỤ (câu 5 – tape-out "ngày chốt thiết kế gửi đi nhà máy"): 1 nhà máy chip nhỏ hiện ra ở mép trái, rồi 2 tấm wafer
    # LĂN như bánh xe từ mép phải ngang qua sàn (sau lưng Alex) chui vào CỬA CUỐN của nhà máy; mỗi tấm tới nơi thì nhà máy nảy lên,
    # ống khói phụt 1 cụm. Hình nhà máy `side_fab`: ống khói ở bên trái (13% bề ngang), cửa cuốn ở bên phải (tâm ở 75% bề ngang).
    FAB_X, FAB_H = 160, 225                     # nhà máy đứng sát mép trái
    ROLL_H, ROLL_T = 100, 1.25                  # tấm wafer lăn: đường kính (px), thời gian lăn từ mép phải tới nhà máy (giây)
    FAB_AT, SHIP_AT = 8 / 26, 12 / 26           # câu 5: nhà máy hiện lúc "NGÀY CHỐT thiết kế" | wafer bắt đầu lăn lúc "GỬI ĐI nhà máy"

    def setup(self):
        super().setup()
        self.fab = side_sprite("side_fab", self.FAB_H)
        self.roll = side_sprite("it_wafer", self.ROLL_H, px=9)
        fw = self.fab.width - 40                                        # bề ngang hình nhà máy (bỏ lề viền sticker)
        self.fab_door = self.FAB_X + (0.75 - 0.5) * fw                  # x của tâm cửa cuốn
        self.fab_chimney = self.FAB_X + (0.13 - 0.5) * fw               # x của ống khói
        r = self.row(5)
        self.t_fab = r["cut"](self.FAB_AT) if r else 1e9
        self.t_ship = [r["cut"](self.SHIP_AT) + 0.45 * i for i in range(2)] if r else []
        if r:
            self.sound(self.t_fab + 0.05, "pop_big", rate=0.85)
            for i, ts in enumerate(self.t_ship):
                self.sound(ts + self.ROLL_T, "pop", rate=1.1 + 0.15 * i)                # wafer chui vào nhà máy
            self.sound(self.t_ship[0] + 0.9, "whoosh", gain=0.4)

    def draw_back(self, f, t):
        super().draw_back(f, t)
        if t < self.t_fab:
            return
        floor = self.FEET_Y - 4
        s = pop(t, self.t_fab)
        for ts in self.t_ship:
            th = ts + self.ROLL_T                                       # lúc tấm wafer này tới cửa
            s *= bump(t - th, 0.30, 0.10)                               # nhà máy nảy lên mỗi lần nhận hàng
            if 0 <= t - th < 0.6:                                       # ống khói phụt 1 cụm khói
                smoke(f, self.fab_chimney, floor - self.FAB_H + 12, (t - th) * 2.0)
        on_floor(f, self.fab, self.FAB_X, floor, scale=s, shadow=self.shadow)
        for ts in self.t_ship:                                          # wafer lăn (vẽ TRÊN nhà máy): quãng đường / bán kính = góc đã quay
            u = (t - ts) / self.ROLL_T
            if 0 <= u < 1:
                x = (W + 120) + (self.fab_door - (W + 120)) * u
                k = 1 - ease((u - 0.86) / 0.14)                         # tới cửa thì thu nhỏ dần rồi mất hút vào trong
                on_floor(f, self.roll, x, floor, rot=math.degrees(((W + 120) - x) / (self.ROLL_H / 2)), scale=0.45 + 0.55 * k, alpha=min(1.0, 0.25 + k),
                         shadow=self.shadow if k > 0.5 else None)


if __name__ == "__main__":
    scenelib.run(TKVM)
