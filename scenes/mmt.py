# scenes/mmt.py – Cảnh ngành MẠNG MÁY TÍNH & TRUYỀN THÔNG DỮ LIỆU (ngành đầu tiên của "Hội hạ tầng & bảo mật", cũng là ngành của Alex).
#   python3 scenes/mmt.py [--still 3,12] [--lines 1-2]   → output/clips/<NAME>.mp4 + .srt + _tile.png
# Vào cảnh: Alex rơi xuống đáp đất (nối với cú nhảy cuối cảnh Khoa học dữ liệu). Ra cảnh: QUẸT tay sang cảnh An toàn thông tin.
# Khung chung của các cảnh ngành (mặt trắng, thẻ job, phụ kiện) nằm trong nganh.py.
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "pipeline")); sys.path.insert(0, HERE)
import math
from PIL import Image, ImageEnhance
import scenelib
from scenelib import T_REST, pop, ease, paste, bump, load
from rig import sticker
from nganh import NganhScene, side_sprite, on_floor, smoke
from attt import ATTT, GREEN

# Tay trái cầm cuộn cáp suốt cảnh → chỉ dùng các dáng mà tay trái là tay buông (hang, wave, point_screen, point_viewer, cheer),
# KHÔNG dùng "spread" / "yeah" (tay trái đổi mảnh, cuộn cáp sẽ biến mất) và "think" (nắm tay đưa lên cằm đè vào đồ đang cầm).
# Câu 4: lời đọc ghi "Lập trình viên" thay cho "Dev" của kịch bản gốc (máy đọc chữ "dev" thành từng chữ cái).
SCRIPT = [
    dict(id=1, head=[("grin", 0.0), ("nervous", 0.74)], arm=[("wave", 0.0), ("hang", 0.20)], prop=None, dur=None,
         text="Tới ngành ruột của mình rồi: Mạng máy tính và Truyền thông dữ liệu. Tụi mình là mấy đứa lo cho internet của bạn chạy, "
              "và bị réo tên mỗi khi nó không chạy."),
    dict(id=2, head=[("neutral", 0.0), ("grin", 0.70)], arm=[("point_screen", 0.0), ("hang", 0.42)], prop=None, dur=None,
         text="Network Engineer: thiết kế, cấu hình hệ thống mạng cho công ty, ngân hàng, nhà mạng. Router, switch, tường lửa, "
              "và rất nhiều sợi cáp."),
    dict(id=3, head=[("neutral", 0.0), ("tired", 0.72)], arm=[("point_screen", 0.0), ("hang", 0.40)], prop=None, dur=None,
         text="System Admin với kỹ sư hạ tầng: nuôi dàn máy chủ. Cài đặt, cập nhật, sao lưu, canh cho nó sống khoẻ hai mươi bốn trên bảy."),
    dict(id=4, head=[("grin", 0.0), ("surprised", 0.80)], arm=[("point_screen", 0.0), ("hang", 0.38)], prop=None, dur=None,
         text="DevOps, Cloud Engineer: đưa mọi thứ lên mây rồi tự động hoá hết. Lập trình viên viết code xong, bấm một nút là lên sóng. "
              "Bấm lộn nút thì cả công ty biết."),
    dict(id=5, head=[("tired", 0.0), ("grin", 0.75)], arm=[("hang", 0.0), ("point_viewer", 0.28), ("hang", 0.72)], prop=None, dur=None,
         text="IT Helpdesk: tuyến đầu. Câu thần chú của nghề là anh chị thử tắt đi mở lại chưa ạ. Và đáng sợ là nó hiệu quả thiệt."),
    dict(id=6, head="wink", arm=[("point_screen", 0.0), ("hang", 0.50)], prop=None, dur=None,
         text="Học thêm bảo mật thì rẽ qua Security được luôn. Mà cái đó để ngành kế bên kể."),
]

HARDHAT = dict(piece="acc_hardhat", w=1.02, y=-0.14)       # mũ bảo hộ vàng: vành mũ nằm trên lông mày, cỡ gọn như mũ lưỡi trai của CNTT


class MMT(NganhScene):
    NAME = "09_mmt"
    VOICE = "mmt"
    SCRIPT = SCRIPT
    BG = "bg_server"
    MAJOR = "MẠNG MÁY TÍNH & TRUYỀN THÔNG DỮ LIỆU"
    COLOR = GREEN
    ENTER, EXIT, NEXT = "land", "swipe", ATTT
    LOOKS = [dict(head=[HARDHAT])]
    # Tay trái nắm vành bên trái của cuộn cáp: cuộn cáp nằm DƯỚI cánh tay (under), bàn tay che lên vành → thấy trọn cuộn + dây rút.
    # (Đã thử: xách ở dây rút phía trên → nắm tay che mất dây rút, cuộn cáp tụt xuống bụng. Và kiểu fist_top → lộ đường cắt thẳng
    #  ở cổ tay, người dùng báo lỗi.)
    LEFT_HOLD = dict(piece="acc_cablecoil", scale=0.58, grip=(0.14, 0.36), under=True)
    BOARD = [
        # câu 1 – tụi mình là ai
        dict(line=1, at=0.41, kind="info", title="Lo cho internet|của bạn chạy", desc="…và bị réo tên khi nó không chạy", icons=["it_globe"]),
        # câu 2–6 – năm cái ghế
        dict(line=2, kind="job", title="Network Engineer", desc="Thiết kế, cấu hình hệ thống mạng:|router, switch, tường lửa",
             icons=[dict(piece="it_router", cell="tl"), dict(piece="it_switch", cell="br")]),
        dict(line=3, kind="job", title="System Admin", desc="Nuôi dàn máy chủ: cài đặt,|cập nhật, sao lưu 24/7", icons=["it_server"]),
        dict(line=4, kind="job", title="DevOps|Cloud Engineer", desc="Đưa hệ thống lên mây, tự động hoá:|bấm một nút là lên sóng",
             icons=[dict(piece="it_cloud_gear", cell="tl"), dict(piece="it_button", cell="br")]),
        dict(line=5, kind="job", title="IT Helpdesk", desc="Tuyến đầu hỗ trợ người dùng:|“Thử tắt đi mở lại chưa ạ?”",
             icons=[dict(piece="it_headset", cell="tl"), dict(piece="it_power", cell="br")]),
        dict(line=6, kind="job", title="Security Engineer", desc="Học thêm bảo mật là rẽ qua|giữ an toàn cho hệ thống", icons=["it_lock"]),
    ]


    # ---------- CHI TIẾT PHỤ (câu 5 – IT Helpdesk "anh chị thử tắt đi mở lại chưa ạ"): cục router dưới sàn đang CHẾT (tối màu, bốc khói, run).
    # Tới "tắt đi" thì nó tắt hẳn (hết khói, đứng im, xẹp xuống); nửa giây sau "mở lại" → sáng đèn lại, nảy lên, có sao lấp lánh.
    # (Bản đầu có thêm 1 nút nguồn xanh lá bật ra phía trên router – người dùng bảo bỏ.)
    ROUTER_X, ROUTER_H = 165, 128               # cục router đứng bên trái Alex
    REBOOT_AT = 14 / 28                         # câu 5: "…thử TẮT ĐI mở lại chưa ạ"
    OFF_T = 0.55                                # tắt bao lâu thì mở lại (giây)

    def setup(self):
        super().setup()
        ok = side_sprite("it_router", self.ROUTER_H)
        dead = ImageEnhance.Brightness(ImageEnhance.Color(load("it_router")).enhance(0.15)).enhance(0.55)      # bản "chết": bạc màu + tối đi
        k = self.ROUTER_H / dead.height; dead = dead.resize((round(dead.width * k), self.ROUTER_H), Image.LANCZOS)
        pad = Image.new("RGBA", ok.size, (0, 0, 0, 0)); pad.alpha_composite(dead, (20, 20))
        self.router = dict(ok=ok, dead=sticker(pad, 13))
        self.spark2 = load("fx_sparkles")
        r = self.row(5)
        self.t_router = r["t0"] + 0.10 if r else 1e9
        self.t_off = r["cut"](self.REBOOT_AT) if r else 1e9             # "tắt đi": tắt hẳn
        self.t_alive = self.t_off + self.OFF_T                          # "mở lại": đèn sáng lại
        self.t_router_off = r["t1"] - T_REST if r else 1e9
        if r:
            self.sound(self.t_router + 0.05, "pop_big", rate=0.8)
            self.sound(self.t_off + 0.03, "pop", rate=0.7)              # "tạch" tắt
            self.sound(self.t_alive + 0.03, "ting")                     # sống lại
            self.sound(self.t_alive + 0.10, "sparkle", gain=0.7)

    def draw_back(self, f, t):
        super().draw_back(f, t)
        if not self.t_router <= t < self.t_router_off + 0.2:
            return
        out = 1 - ease((t - self.t_router_off) / 0.15)
        floor, x = self.FEET_Y - 4, self.ROUTER_X
        alive, off = t >= self.t_alive, self.t_off <= t < self.t_alive
        if not alive and not off:                                       # còn chết: khói bốc lên từ nóc, thân run nhẹ
            smoke(f, x + 10, floor - self.ROUTER_H + 30, t - self.t_router)
        s = pop(t, self.t_router) * out
        if off: s *= 1 - 0.10 * math.sin(math.pi * min((t - self.t_off) / 0.18, 0.5))       # tắt: xẹp xuống một chút rồi nằm im
        if alive: s *= bump(t - self.t_alive, 0.34, 0.16)
        hop = 30 * math.sin(math.pi * (t - self.t_alive) / 0.34) if alive and t - self.t_alive < 0.34 else 0.0
        shake = 0 if alive or off else 2 * math.sin(40 * t)
        on_floor(f, self.router["ok" if alive else "dead"], x + shake, floor, lift=hop, scale=s, shadow=self.shadow)
        if alive and t - self.t_alive < 0.9:                            # sao lấp lánh lúc sống lại
            v = t - self.t_alive; s2 = 0.40 * pop(t, self.t_alive, 0.25) * (1 - ease((v - 0.6) / 0.3))
            paste(f, self.spark2, x + 95, floor - self.ROUTER_H - 20, s2); paste(f, self.spark2.transpose(Image.FLIP_LEFT_RIGHT), x - 95, floor - self.ROUTER_H + 10, s2 * 0.8)


if __name__ == "__main__":
    scenelib.run(MMT)
