# scenes/tmdt.py – Cảnh ngành THƯƠNG MẠI ĐIỆN TỬ (ngành đầu tiên của "Hội kinh doanh & sáng tạo").
#   python3 scenes/tmdt.py [--still 3,12] [--lines 1-2]   → output/clips/<NAME>.mp4 + .srt + _tile.png
# Vào cảnh: Alex rơi xuống đáp đất (nối với cú nhảy cuối cảnh Thiết kế vi mạch). Ra cảnh: QUẸT tay sang cảnh Truyền thông đa phương tiện.
# Alex đeo tạp dề đóng hàng, tay trái ôm một thùng hàng.
# Khung chung của các cảnh ngành (mặt trắng, thẻ job, phụ kiện) nằm trong nganh.py.
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "pipeline")); sys.path.insert(0, HERE)
from PIL import Image
import math
import scenelib
from scenelib import W, load, paste
from nganh import NganhScene, side_sprite, on_floor
from ttdpt import TTDPT, ROSE

# Tay trái ôm thùng hàng suốt cảnh → chỉ dùng các dáng mà tay trái là tay buông (hang, point_screen, point_viewer, cheer),
# KHÔNG dùng "spread" / "yeah" / "think".
SCRIPT = [
    dict(id=1, head=[("grin", 0.0), ("wink", 0.60)], arm=[("hang", 0.0), ("point_viewer", 0.60)], prop=None, dur=None,
         text="Thương mại điện tử: ngành giải thích vì sao nửa đêm bạn vẫn chốt đơn."),
    dict(id=2, head=[("neutral", 0.0), ("grin", 0.75)], arm=[("point_screen", 0.0), ("hang", 0.45)], prop=None, dur=None,
         text="Học một nửa kinh doanh, một nửa công nghệ: xây và vận hành hệ thống bán hàng online, phân tích khách hàng, marketing số."),
    dict(id=3, head=[("neutral", 0.0), ("tired", 0.62)], arm=[("point_screen", 0.0), ("hang", 0.40)], prop=None, dur=None,
         text="Chuyên viên vận hành sàn: lo gian hàng, tồn kho, khuyến mãi, đơn hàng. Ngày đôi là ngày hội của bạn, "
              "và cũng là ngày bạn không ngủ."),
    dict(id=4, head=[("grin", 0.0), ("wink", 0.55)], arm=[("point_screen", 0.0), ("hang", 0.40)], prop=None, dur=None,
         text="Digital Marketing: chạy quảng cáo, làm SEO, đo từng cú click. Nghề mà câu em thấy cái này sẽ viral phải kèm theo số liệu."),
    dict(id=5, head=[("neutral", 0.0), ("grin", 0.60)], arm=[("point_screen", 0.0), ("hang", 0.40)], prop=None, dur=None,
         text="Phân tích nghiệp vụ: thiết kế cả luồng, từ lúc bạn bấm mua tới lúc shipper gọi em tới rồi nha."),
    dict(id=6, head="wink", arm=[("cheer", 0.0), ("hang", 0.30)], prop=None, dur=None,
         text="Hoặc tự mở shop luôn. Cái này trường ghi hẳn trong mục cơ hội việc làm, mình không bịa."),
]

# TẠP DỀ. Bản đầu dán nguyên mảnh acc_apron rộng 1.05 lần thân, mép yếm sát cổ → kín cả thân như cái váy, người dùng chê xấu
# ("thu nhỏ lại, hạ xuống"). Giờ nắn lại bằng code: phần YẾM + VẠT thu nhỏ (hẹp hơn thân áo, lộ áo đen 2 bên) và hạ xuống ngang ngực;
# riêng 2 DÂY ĐEO được kéo dài theo chiều dọc cho vẫn lên tới sau cằm (nếu chỉ hạ cả mảnh thì 2 đầu dây lơ lửng trên cổ áo).
APRON_W = 0.78               # bề ngang vạt tạp dề so với bề ngang thân áo
APRON_TOP = 0.38             # mép trên của yếm, tính theo chiều cao mảnh thân (0 = mép trên mảnh thân, 1 = gấu áo)
APRON_NECK = 0.06            # đầu trên của 2 dây đeo (nằm khuất sau cằm)
STRAP_ROWS = 80              # trong mảnh acc_apron: các hàng 0..80 là 2 dây đeo, từ đó trở xuống là yếm + vạt


def fit_apron(w=APRON_W, top=APRON_TOP, neck=APRON_NECK):
    src = load("acc_apron")
    k = 586 * w / src.width                                              # hệ số thu phóng mảnh → đơn vị px của mảnh thân (thân rộng 586, cao 722)
    strap_h = max(1, round((top - neck) * 722 / k))                      # 2 dây đeo cần dài bấy nhiêu hàng (tính ở cỡ mảnh gốc)
    straps = src.crop((0, 0, src.width, STRAP_ROWS)).resize((src.width, strap_h), Image.LANCZOS)
    body = src.crop((0, STRAP_ROWS, src.width, src.height))
    im = Image.new("RGBA", (src.width, strap_h + body.height), (0, 0, 0, 0))
    im.alpha_composite(straps, (0, 0)); im.alpha_composite(body, (0, strap_h))
    return dict(im=im, w=w, y=neck)


APRON = fit_apron()


class TMDT(NganhScene):
    NAME = "13_tmdt"
    VOICE = "tmdt"
    SCRIPT = SCRIPT
    BG = "bg_warehouse"
    MAJOR = "THƯƠNG MẠI ĐIỆN TỬ"
    COLOR = ROSE
    ENTER, EXIT, NEXT = "land", "swipe", TTDPT
    LOOKS = [dict(body=[APRON])]
    # Tay trái gập ôm thùng hàng trước bụng: thùng nằm DƯỚI cánh tay (under), cẳng tay + nắm tay vắt ngang nửa dưới của thùng.
    LEFT_HOLD = dict(piece="acc_parcel", scale=0.58, grip=(0.30, 0.70), under=True)
    BOARD = [
        # câu 1 – nửa đêm vẫn chốt đơn
        dict(line=1, at=0.36, kind="info", title="Nửa đêm|vẫn chốt đơn", desc="Ngành này giải thích vì sao",
             icons=[dict(piece="it_moon", cell="tl"), dict(piece="it_phone", cell="br")]),
        # câu 2 – học gì: nửa kinh doanh, nửa công nghệ
        # (4 nhãn xếp 2 + 2 để giữ chữ to; thêm nhãn thứ 5 "Phân tích khách hàng" thì không vừa 2 hàng, cả cụm bị thu nhỏ)
        dict(line=2, at=0.111, kind="chip", text="Kinh doanh"),
        dict(line=2, at=0.26, kind="chip", text="Công nghệ"),
        dict(line=2, at=0.333, kind="chip", text="Bán hàng online"),
        dict(line=2, at=0.852, kind="chip", text="Marketing số"),
        # câu 3–6 – bốn cái ghế
        dict(line=3, kind="job", title="Chuyên viên|vận hành sàn", desc="Lo gian hàng, tồn kho,|khuyến mãi, đơn hàng",
             icons=[dict(piece="it_cart", cell="tl"), dict(piece="it_calendar", cell="br")]),
        dict(line=4, kind="job", title="Digital Marketing", desc="Chạy quảng cáo, làm SEO,|đo từng cú click",
             icons=[dict(piece="it_megaphone", cell="tl"), dict(piece="it_barchart", cell="br")]),
        dict(line=5, kind="job", title="Phân tích|nghiệp vụ", desc="Thiết kế cả luồng: từ bấm mua|tới lúc shipper giao hàng",
             icons=[dict(piece="it_clipboard", cell="tl"), dict(piece="it_scooter", cell="br")]),
        dict(line=6, kind="job", title="Tự kinh doanh|online", desc="Mở shop của riêng mình",
             icons=[dict(piece="it_shop", cell="tl"), dict(piece="it_money", cell="br")]),
    ]


    # ---------- CHI TIẾT PHỤ (câu 5 – "…tới lúc SHIPPER gọi em tới rồi nha"): anh shipper phóng xe máy giao hàng ngang sàn từ trái sang phải
    # (vẽ ở lớp sau nhân vật nên đi qua sau lưng Alex), xe hơi bốc đầu + nhấp nhô, phía sau có bụi.
    SHIP_H, SHIP_T = 285, 1.20                  # chiều cao hình shipper (px), thời gian chạy hết bề ngang khung hình (giây)
    SHIP_AT = 15 / 22                           # câu 5: "…tới lúc SHIPPER gọi…"

    def setup(self):
        super().setup()
        self.shipper = side_sprite("side_shipper", self.SHIP_H)
        self.dust2 = load("fx_puff")
        r = self.row(5)
        self.t_ship = r["cut"](self.SHIP_AT) - 0.15 if r else 1e9
        if r:
            self.sound(self.t_ship + 0.5 * self.SHIP_T, "vroom")        # tiếng xe to nhất lúc chạy ngang giữa khung hình

    def draw_back(self, f, t):
        super().draw_back(f, t)
        u = (t - self.t_ship) / self.SHIP_T
        if not 0 <= u < 1:
            return
        x = -220 + (W + 440) * u; floor = self.FEET_Y - 4
        for i in range(3):                                              # 3 cụm bụi nối đuôi phía sau xe, càng xa càng to và mờ
            k = 0.30 + 0.16 * i
            paste(f, self.dust2, x - 190 - 95 * i, floor - 46 - 10 * i, k, 0.0, 0.85 - 0.25 * i)
        on_floor(f, self.shipper, x, floor, lift=4 * abs(math.sin(2 * math.pi * u * 5)), rot=5, shadow=self.shadow)


if __name__ == "__main__":
    scenelib.run(TMDT)
