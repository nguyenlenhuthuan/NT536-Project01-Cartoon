# scenes/ktmt.py – Cảnh ngành KỸ THUẬT MÁY TÍNH (ngành đầu tiên của "Hội phần cứng").
#   python3 scenes/ktmt.py [--still 3,12] [--lines 1-2]   → output/clips/<NAME>.mp4 + .srt + _tile.png
# Vào cảnh: Alex rơi xuống đáp đất (nối với cú nhảy cuối cảnh An toàn thông tin). Ra cảnh: QUẸT tay sang cảnh Thiết kế vi mạch.
# Riêng cảnh này có 1 chiếc XE ROBOT nhỏ chạy ngang sàn ở câu 1, đúng lúc nói "…có cái gì đó nhúc nhích ngoài đời thật".
# Khung chung của các cảnh ngành (mặt trắng, thẻ job, phụ kiện) nằm trong nganh.py.
import math, os, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "pipeline")); sys.path.insert(0, HERE)
import scenelib
from scenelib import W, load, put
from rig import sticker
from nganh import NganhScene
from tkvm import TKVM, ORANGE

# Tay trái cầm mỏ hàn suốt cảnh → chỉ dùng các dáng mà tay trái là tay buông (hang, hang_shake, point_screen, point_viewer, cheer),
# KHÔNG dùng "spread" / "yeah" (tay trái đổi mảnh, mỏ hàn sẽ biến mất).
SCRIPT = [
    dict(id=1, head="grin", arm=[("hang", 0.0), ("point_screen", 0.16), ("hang", 0.55)], prop=None, dur=None,
         text="Kỹ thuật máy tính: nơi phần mềm gặp phần cứng. Dân ngành này viết code xong là có cái gì đó nhúc nhích ngoài đời thật."),
    dict(id=2, head=[("neutral", 0.0), ("wink", 0.70)], arm=[("point_screen", 0.0), ("hang", 0.42)], prop=None, dur=None,
         text="Nghề đông nhất là kỹ sư phần mềm nhúng: viết chương trình chạy trong máy giặt, xe hơi, máy đo huyết áp. "
              "Mấy thứ không có màn hình để hiện thông báo lỗi."),
    dict(id=3, head=[("grin", 0.0), ("tired", 0.82)], arm=[("point_screen", 0.0), ("hang", 0.40)], prop=None, dur=None,
         text="Rồi kỹ sư IoT: gắn cảm biến, nối mạng cho đồ vật. Nhà thông minh, nông trại thông minh, cái gì cũng thông minh, trừ lúc mất wifi."),
    dict(id=4, head=[("neutral", 0.0), ("nervous", 0.55)], arm=[("point_screen", 0.0), ("hang", 0.35), ("hang_shake", 0.55)], prop=None, dur=None,
         text="Thích cứng hơn nữa thì thiết kế bo mạch, làm robot. Sai một dòng code thì sửa. Sai một đường mạch thì đặt in lại, rồi chờ hai tuần."),
    dict(id=5, head=[("grin", 0.0), ("wink", 0.60)], arm=[("cheer", 0.0), ("hang", 0.45)], prop=None, dur=None,
         text="Bù lại, lúc khoe sản phẩm, bạn cầm nó lên được. Dân phần mềm chỉ gửi được cái link."),
]

GOGGLES = dict(piece="acc_goggles", w=0.95, y=0.05)        # kính bảo hộ đẩy lên trán: nằm trên tóc phía trên trán, không che mắt
CAR_AT, CAR_T, CAR_H = 0.65, 3.4, 140                      # xe robot: bắt đầu chạy lúc đọc tới phần nào của câu 1 | chạy hết khung trong mấy giây | cao (px)


class KTMT(NganhScene):
    NAME = "11_ktmt"
    VOICE = "ktmt"
    SCRIPT = SCRIPT
    BG = "bg_workshop"
    MAJOR = "KỸ THUẬT MÁY TÍNH"
    COLOR = ORANGE
    ENTER, EXIT, NEXT = "land", "swipe", TKVM
    LOOKS = [dict(head=[GOGGLES])]
    # Tay trái DUỖI, dang ra ngoài 60° cầm mỏ hàn dựng đứng (món đồ xoay +60° để sau khi cả cánh tay xoay -60° thì mũi hàn chĩa thẳng lên).
    # (Đã thử cho tay gập cầm mỏ hàn trước ngực như ly nước: mũi hàn + khói màu xám chìm hẳn vào áo đen, cán cam bị nắm tay che → không nhận ra.)
    LEFT_HOLD = dict(piece="acc_solder", arm="armL_fist", ang=-60, rot=60, scale=0.72, grip=(0.50, 0.70), under=True)
    BOARD = [
        # câu 1 – phần mềm gặp phần cứng
        dict(line=1, at=0.154, kind="info", title="Phần mềm|gặp phần cứng", desc="Viết code xong là có thứ|nhúc nhích ngoài đời thật",
             icons=[dict(piece="it_laptop", cell="tl"), dict(piece="it_pcb", cell="br")]),
        # câu 2–4 – ba cái ghế
        dict(line=2, kind="job", title="Embedded Engineer", desc="Viết chương trình chạy trong|máy giặt, xe hơi, thiết bị y tế",
             icons=[dict(piece="it_washer", cell="tl"), dict(piece="it_car", cell="br")]),
        dict(line=3, kind="job", title="IoT Engineer", desc="Gắn cảm biến, nối mạng cho đồ vật|như nhà, nông trại thông minh",
             icons=[dict(piece="it_smarthome", cell="tl"), dict(piece="it_sensor", cell="br")]),
        dict(line=4, kind="job", title="Kỹ sư thiết kế|bo mạch & Robot", desc="Thiết kế mạch điện tử,|phần cứng, hệ thống robot",
             icons=[dict(piece="it_pcb", cell="tl"), dict(piece="bot_stand", cell="br")]),
        # câu 5 – khoe sản phẩm
        dict(line=5, at=0.10, kind="say", side="L", text="Phần cứng: cầm lên khoe được!", size=40),
        dict(line=5, at=0.10, kind="pic", piece="it_pcb", x=0.82, y=0.24, h=0.40, sfx="pop"),
        dict(line=5, at=0.58, kind="say", side="R", text="Phần mềm: gửi cái link", size=40, rate=1.15),
        dict(line=5, at=0.58, kind="pic", piece="it_link", x=0.16, y=0.76, h=0.40, sfx="pop"),
    ]

    def setup(self):
        super().setup()
        im = load("it_robotcar"); k = CAR_H / im.height
        im = im.resize((round(im.width * k), CAR_H), Image.LANCZOS)
        pad = Image.new("RGBA", (im.width + 40, im.height + 40), (0, 0, 0, 0)); pad.alpha_composite(im, (20, 20))
        self.car = sticker(pad, self.STICKER_PX)                        # viền trắng kiểu sticker cho đồng bộ với nhân vật
        r1 = self.rows[0]
        self.t_car = r1["at"](CAR_AT) if r1["id"] == 1 else 1e9
        if self.t_car < 1e8:
            self.sound(self.t_car + 0.75, "whoosh", gain=0.45)

    def draw_back(self, f, t):
        super().draw_back(f, t)
        # Xe robot chạy ngang sàn từ trái sang phải (vẽ ở lớp sau nhân vật nên đi qua sau lưng Alex), hơi nhún nhảy như xe đồ chơi
        u = t - self.t_car
        if 0 <= u < CAR_T:
            x = -160 + (W + 320) * u / CAR_T
            hop = 5 * abs(math.sin(2 * math.pi * u / 0.42))
            base = self.FEET_Y + 20 - 4                                 # +20: lề viền sticker dưới bánh xe
            ImageDraw.Draw(f).ellipse((x - 62, self.FEET_Y - 14, x + 62, self.FEET_Y + 4), fill=self.shadow + (255,))
            put(f, self.car, x - self.car.width / 2, base - self.car.height - hop)


if __name__ == "__main__":
    scenelib.run(KTMT)
