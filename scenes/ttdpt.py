# scenes/ttdpt.py – Cảnh ngành TRUYỀN THÔNG ĐA PHƯƠNG TIỆN (ngành thứ 2 của "Hội kinh doanh & sáng tạo", ngành cuối cùng).
#   python3 scenes/ttdpt.py [--still 3,12] [--lines 1-2]   → output/clips/<NAME>.mp4 + .srt + _tile.png
# Vào cảnh: tay đang hạ sau cú QUẸT của cảnh Thương mại điện tử. Ra cảnh: nhảy vọt lên (sang cảnh Lưu ý).
# Alex đội mũ beret vàng (nghiêng nhẹ 10° về bên phải), tay trái gập ôm bảng clap làm phim trước ngực (kiểu ôm thùng hàng ở cảnh TMĐT).
# Khung chung của các cảnh ngành (mặt trắng, thẻ job, phụ kiện) nằm trong nganh.py.
import os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "pipeline")); sys.path.insert(0, HERE)
import math
import numpy as np
import scenelib
from scenelib import W, H, T_REST, load, pop, ease, paste
from nganh import NganhScene, side_sprite, on_floor

ROSE = (232, 74, 96)             # màu của "Hội kinh doanh & sáng tạo" (giống ở cảnh Bản đồ)

# Tay trái cầm bảng clap suốt cảnh → chỉ dùng các dáng mà tay trái là tay buông (hang, point_screen, point_viewer, cheer),
# KHÔNG dùng "spread" / "yeah" / "think".
SCRIPT = [
    dict(id=1, head=[("surprised", 0.0), ("grin", 0.62)], arm=[("hang", 0.0), ("point_screen", 0.27), ("hang", 0.62)], prop=None, dur=None,
         text="Và ngành em út: Truyền thông đa phương tiện. Trường công nghệ mà dạy làm truyền thông thì khác gì? "
              "Khác ở chỗ có code, có dữ liệu, có AI đi kèm."),
    dict(id=2, head=[("grin", 0.0), ("wink", 0.62)], arm=[("point_screen", 0.0), ("hang", 0.42)], prop=None, dur=None,
         text="Hướng thiết kế: làm đồ hoạ, dựng video, làm hình cho game. Người biến một ý tưởng thành thứ người ta chịu dừng lại coi."),
    dict(id=3, head=[("neutral", 0.0), ("grin", 0.50), ("wink", 0.84)], arm=[("point_screen", 0.0), ("hang", 0.40)], prop=None, dur=None,
         text="Hướng nội dung số: lên chiến lược, sản xuất nội dung cho mạng xã hội. Đúng, có người được trả lương để lướt xu hướng, "
              "miễn là có báo cáo."),
    dict(id=4, head=[("neutral", 0.0), ("tired", 0.72)], arm=[("point_screen", 0.0), ("hang", 0.40)], prop=None, dur=None,
         text="Hướng MarTech, công nghệ marketing: dùng công cụ với dữ liệu để biết ai đang coi, và coi tới giây thứ mấy thì bỏ."),
    dict(id=5, head=[("grin", 0.0), ("wink", 0.87)], arm=[("hang", 0.0), ("point_screen", 0.28), ("hang", 0.62), ("point_viewer", 0.87)],
         prop=None, dur=None,
         text="Nói đâu xa, mình học Mạng mà vẫn có môn Công nghệ Truyền thông đa phương tiện, và cái video này chính là bài tập môn đó, "
              "nhân vật cử động bằng code Python hẳn hoi. Thấy chưa, các ngành ở UIT ít nhiều đều dính nhau. "
              "Coi như vừa giới thiệu ngành, vừa nộp bài."),
]

# Mũ beret: ép dẹt còn 85% chiều cao, đội LỆCH (nghiêng 12°, bên phải cao hơn nên che luôn chỏm tóc dựng), vành mũ nằm trên trán.
# Số đo đã thử trên ảnh nhân vật: nguyên tỉ lệ + đặt cao thì trông như mũ đầu bếp (lỗi cũ của mũ trùm tóc).
BERET_W, BERET_FLAT, BERET_BOTTOM = 1.10, 0.85, 0.43
BERET_DX, BERET_ROT = 0.06, -10      # đội nghiêng 10° về bên PHẢI, hình mũ LẬT ngang. Người dùng chọn sau 3 vòng ảnh thử: bản đầu (dx=0.05,
                                     # rot=12) "hơi lệch" → xéo trái 26° "hơi nghiêng rồi, cho vừa đầu" → 14° trái "cho nghiêng về phía
                                     # bên còn lại" → chốt phương án C = 10° sang phải.


def fit_beret():
    src = load("acc_beret")
    im = src.resize((src.width, int(src.height * BERET_FLAT)), Image.LANCZOS).transpose(Image.FLIP_LEFT_RIGHT)
    h_on_head = im.height * (342 * BERET_W) / im.width                   # chiều cao mũ khi đã đặt lên đầu (px ảnh đầu; mặt rộng 342)
    return dict(im=im, w=BERET_W, y=BERET_BOTTOM - h_on_head / 404, rot=BERET_ROT, dx=BERET_DX)


BERET = fit_beret()


def light_clapper(color=(104, 112, 136)):
    """Bảng clap với THÂN sáng màu hơn. Thân gốc màu xám đen: khi ôm trước ngực nó chìm vào áo đen của nhân vật → đổi thân sang xám xanh
    (chỉ các điểm ảnh xám có độ sáng 48–74 = thân bảng; nét viền đen, sọc đỏ – kem và 3 vạch kem giữ nguyên)."""
    a = np.array(load("acc_clapper")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; lum = (r + g + b) / 3
    gray = (np.abs(r - g) < 16) & (np.abs(g - b) < 16)
    k = (np.clip((lum - 38) / 10, 0, 1) * np.clip((84 - lum) / 10, 0, 1) * gray)[..., None]      # 1 = đúng màu thân bảng
    a[..., :3] = a[..., :3] * (1 - k) + np.array(color, np.float32) * k
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


class TTDPT(NganhScene):
    NAME = "14_ttdpt"
    VOICE = "ttdpt"
    SCRIPT = SCRIPT
    BG = "bg_studio"
    MAJOR = "TRUYỀN THÔNG ĐA PHƯƠNG TIỆN"
    COLOR = ROSE
    ENTER, EXIT = "swipe", "jump"
    LOOKS = [dict(head=[BERET])]
    # Tay trái GẬP ôm bảng clap trước ngực, bảng nằm DƯỚI cánh tay (under) – cùng kiểu với thùng hàng ở cảnh Thương mại điện tử.
    # Người dùng bảo đổi từ kiểu tay duỗi dang ra (2026-11-24) để bên TRÁI nhân vật trống chỗ cho máy ảnh (tránh 2 máy quay đứng cạnh nhau).
    LEFT_HOLD = dict(piece=light_clapper(), scale=0.48, grip=(0.34, 0.80), under=True)
    BOARD = [
        # câu 1 – trường công nghệ dạy truyền thông thì khác gì
        dict(line=1, at=0.27, kind="info", title="Truyền thông ở|trường công nghệ", desc="Có code, có dữ liệu,|có AI đi kèm",
             icons=[dict(piece="it_codewin", cell="tl"), dict(piece="it_brain", cell="br")]),
        # câu 2–4 – ba hướng = ba cái ghế
        dict(line=2, kind="job", title="Thiết kế|đa phương tiện", desc="Làm đồ hoạ, dựng video,|làm hình cho game",
             icons=[dict(piece="it_tablet", cell="tl"), dict(piece="it_video", cell="br")]),
        dict(line=3, kind="job", title="Nội dung số|& mạng xã hội", desc="Lên chiến lược, sản xuất nội dung|cho các kênh mạng xã hội",
             icons=[dict(piece="it_phone", cell="tl"), dict(piece="it_like", cell="br")]),
        dict(line=4, kind="job", title="Chuyên viên MarTech", desc="Dùng công cụ + dữ liệu để biết|ai đang coi, coi tới đâu thì bỏ",
             icons=[dict(piece="it_eye", cell="tl"), dict(piece="it_linechart", cell="br")]),
        # câu 5 – lộ hậu trường: video này là bài tập, nhân vật cử động bằng code Python
        dict(line=5, at=0.279, kind="info", title="Video này =|bài tập môn học", desc="Nhân vật cử động bằng|code Python hẳn hoi",
             icons=[dict(piece="it_stickman", cell="tl"), dict(piece="it_codewin", cell="br")]),
    ]


    # ---------- CHI TIẾT PHỤ (câu 2 – "làm đồ hoạ, DỰNG VIDEO, làm hình cho game"): 1 máy ảnh có đèn flash trên chân máy trồi lên bên TRÁI
    # Alex, chĩa ống kính về phía Alex rồi NHÁY FLASH 3 cái (cả khung hình loé trắng) kèm tiếng "tách" – ý của người dùng.
    # (Bản đầu máy ảnh đứng bên phải, ngay cạnh cái máy quay có sẵn trong ảnh nền → 2 máy cạnh nhau, người dùng bảo dời sang trái.)
    CAM_X, CAM_H = 150, 300                     # máy ảnh đứng sát mép trái; hình gốc ống kính hướng PHẢI = hướng về Alex, không cần lật
    FLASH_AT, FLASH_N, FLASH_GAP = 6 / 27, 3, 0.42      # câu 2: nháy lúc "DỰNG VIDEO…"; 3 lần, cách nhau 0.42s (không nháy dày hơn 3 lần/giây
                                                        # và không trắng xoá 100% – nháy nhanh + gắt quá gây khó chịu cho người nhạy sáng)

    def setup(self):
        super().setup()
        self.cam = side_sprite("side_camera", self.CAM_H)
        self.burst = load("fx_boom")
        r = self.row(2)
        self.t_cam = r["t0"] + 0.10 if r else 1e9
        self.t_flash = [r["cut"](self.FLASH_AT) + self.FLASH_GAP * i for i in range(self.FLASH_N)] if r else []
        self.t_cam_off = r["t1"] - T_REST if r else 1e9
        if r:
            self.sound(self.t_cam + 0.05, "pop_big", rate=0.85)
            for tf in self.t_flash: self.sound(tf, "shutter")

    def draw_back(self, f, t):
        super().draw_back(f, t)
        if not self.t_cam <= t < self.t_cam_off + 0.25:
            return
        up = ease((t - self.t_cam) / 0.28) * (1 - ease((t - self.t_cam_off) / 0.22))     # trồi lên từ dưới mép khung, hết câu thì tụt xuống
        kick = sum(10 * math.sin(math.pi * (t - tf) / 0.14) for tf in self.t_flash if 0 <= t - tf < 0.14)      # mỗi lần chụp máy giật nhẹ
        on_floor(f, self.cam, self.CAM_X - kick, self.FEET_Y - 4 + (self.CAM_H + 60) * (1 - up), rot=4, shadow=self.shadow if up > 0.9 else None)

    def draw_front(self, f, t):
        super().draw_front(f, t)
        for tf in self.t_flash:                                         # đèn flash: chùm sáng ở nóc máy + cả khung hình loé trắng rồi tắt nhanh
            u = t - tf
            if 0 <= u < 0.20:
                k = 1 - u / 0.20
                paste(f, self.burst, self.CAM_X - 5, self.FEET_Y - self.CAM_H - 10, 0.55 * (0.6 + 0.4 * k), 12 * u, k)
                f.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(175 * k ** 1.5))))


if __name__ == "__main__":
    scenelib.run(TTDPT)
