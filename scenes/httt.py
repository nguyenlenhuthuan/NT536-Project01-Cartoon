# scenes/httt.py – Cảnh ngành HỆ THỐNG THÔNG TIN (ngành thứ 2 của "Hội viết phần mềm").
#   python3 scenes/httt.py [--still 3,12] [--lines 1-2]   → output/clips/<NAME>.mp4 + .srt + _tile.png
# Vào cảnh: tay đang hạ sau cú QUẸT của cảnh Kỹ thuật phần mềm. Ra cảnh: lại QUẸT tay, nền trượt sang cảnh Công nghệ thông tin.
# Khung chung của các cảnh ngành (mặt trắng, thẻ job, phụ kiện) nằm trong nganh.py.
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "pipeline")); sys.path.insert(0, HERE)
import math
from PIL import Image, ImageDraw
import scenelib
from scenelib import T_REST, ease, paste, load
from rig import sticker
from nganh import NganhScene
from cntt import CNTT

SCRIPT = [
    dict(id=1, head=[("neutral", 0.0), ("surprised", 0.70)], arm=[("spread", 0.0), ("hang", 0.28)], prop=None, dur=None,
         text="Hệ thống thông tin là ngành đứng giữa hai thế giới. Một bên là dân kinh doanh nói anh cần cái hệ thống nó thông minh thông minh. "
              "Bên kia là dân code hỏi lại: thông minh là sao anh?"),
    dict(id=2, head="grin", arm=[("point_screen", 0.0), ("hang", 0.45)], prop=None, dur=None,
         text="Người phiên dịch giữa hai bên gọi là Business Analyst, BA. Đi hỏi yêu cầu, vẽ quy trình, viết tài liệu, để dev làm đúng cái "
              "khách cần chứ không phải cái khách nói."),
    dict(id=3, head=[("think", 0.0), ("neutral", 0.42), ("nervous", 0.68)], arm=[("think", 0.0), ("hang", 0.42)], prop=None, dur=None,
         text="Thứ hai là Database Administrator, người giữ kho dữ liệu của công ty. Dữ liệu chạy chậm thì tối ưu. Dữ liệu mất thì cầu trời là "
              "hôm qua đã sao lưu."),
    dict(id=4, head=[("neutral", 0.0), ("tired", 0.80)], arm=[("point_screen", 0.0), ("hang", 0.45)], prop=None, dur=None,
         text="Thứ ba là tư vấn triển khai ERP: đem một phần mềm quản lý to đùng về cho doanh nghiệp, rồi dạy cả công ty xài. "
              "Kiên nhẫn là kỹ năng chính."),
    dict(id=5, head=[("wink", 0.0), ("nervous", 0.62)], arm="hang", prop=None, dur=None,
         text="Đi đủ lâu thì lên quản lý dự án, hoặc CIO, giám đốc công nghệ thông tin. Lúc đó hệ thống sập không phải bạn sửa, "
              "nhưng bạn là người bị gọi."),
]

TIE = dict(piece="acc_tie", w=0.27, y=0.19)        # cà vạt: nút thắt nằm dưới chữ V của cổ áo (để cao hơn thì bị chê "nằm cao xấu")


class HTTT(NganhScene):
    NAME = "04_httt"
    VOICE = "httt"
    SCRIPT = SCRIPT
    BG = "bg_meeting"
    MAJOR = "HỆ THỐNG THÔNG TIN"
    BALANCE = False                                # giữ cách ngắt dòng của bản đã duyệt (xem nganh.py)
    ENTER, EXIT, NEXT = "swipe", "swipe", CNTT
    LOOKS = [dict(body=[TIE])]                     # dân đi gặp khách: thắt cà vạt
    BOARD = [
        # câu 1 – hai thế giới nói chuyện không hiểu nhau
        dict(line=1, at=0.275, kind="say", side="L", text="Anh cần cái hệ thống nó thông minh thông minh!"),
        dict(line=1, at=0.700, kind="say", side="R", text="Thông minh là sao anh?", rate=1.15),
        dict(line=1, at=0.900, kind="pic", piece="fx_question", x=0.80, y=0.22, h=0.40, sfx="boing"),
        # câu 2–5 – bốn cái ghế
        dict(line=2, kind="job", title="Business Analyst (BA)", desc="Hỏi yêu cầu, vẽ quy trình, viết tài liệu cho đội dev", icons=["it_clipboard"]),
        dict(line=3, kind="job", title="Database Administrator (DBA)", desc="Giữ kho dữ liệu: tối ưu, sao lưu, phục hồi", icons=["it_database"]),
        dict(line=4, kind="job", title="Tư vấn triển khai ERP", desc="Đưa phần mềm quản lý về doanh nghiệp rồi dạy mọi người dùng", icons=["it_bigbox"]),
        dict(line=5, kind="job", title="PM · PMO · CIO", desc="Quản lý dự án: lo tiến độ, con người, ngân sách", icons=["it_phone"]),
    ]


    # ---------- CHI TIẾT PHỤ (câu 3 – DBA "người giữ kho dữ liệu của công ty"): từng THÙNG DỮ LIỆU rơi từ trên xuống, chồng lên nhau thành
    # 1 cột bên trái Alex (người dùng dặn: "cho cái thùng hiệu ứng rơi xuống, rơi thành chồng"). Tới "Dữ liệu mất thì cầu trời…" cả chồng lắc lư.
    DRUM_X, DRUM_W, DRUM_N = 150, 150, 5        # chồng thùng: tâm x, bề ngang 1 thùng (px), số thùng
    DRUM_STEP = 0.62                            # thùng trên chồng lên thùng dưới: nhích lên bấy nhiêu lần chiều cao thùng (che mặt elip của thùng dưới)
    DROP_AT, DROP_GAP, DROP_T = 5 / 32, 0.30, 0.26     # thùng đầu rơi lúc "NGƯỜI GIỮ kho dữ liệu"; mỗi thùng cách nhau 0.30s; rơi mất 0.26s
    SHAKE_AT = 20 / 32                          # "DỮ LIỆU MẤT thì cầu trời…"

    def setup(self):
        super().setup()
        im = load("side_drum"); k = self.DRUM_W / im.width
        self.drum = im.resize((self.DRUM_W, round(im.height * k)), Image.LANCZOS)
        r = self.row(3)
        self.t_land = [r["cut"](self.DROP_AT) + self.DROP_T + self.DROP_GAP * i for i in range(self.DRUM_N)] if r else []     # lúc từng thùng chạm chồng
        self.t_shake = r["cut"](self.SHAKE_AT) if r else 1e9
        self.t_drum_off = r["t1"] - T_REST if r else 1e9
        if r:
            self.sound(self.t_land[0] - self.DROP_T, "fall")            # tiếng huýt "rơi tự do" suốt lúc 5 thùng rơi
            for i, tl in enumerate(self.t_land): self.sound(tl, "thud", rate=1.5 + 0.12 * i, gain=0.32)     # "cộp" nhỏ, cao dần
            self.sound(self.t_shake + 0.1, "boing", gain=0.7)

    def draw_back(self, f, t):
        super().draw_back(f, t)
        if not self.t_land or not self.t_land[0] - self.DROP_T <= t < self.t_drum_off + 0.2:
            return
        out = 1 - ease((t - self.t_drum_off) / 0.15)
        dw, dh = self.drum.size; step = dh * self.DRUM_STEP; floor = self.FEET_Y - 4
        # Vẽ cả chồng lên 1 lớp riêng rồi mới tô viền sticker 1 lần (tô từng thùng thì giữa các thùng có vạch trắng, nhìn rời rạc)
        LW, LH = dw + 200, int(step * self.DRUM_N + dh + 760)
        lay = Image.new("RGBA", (LW, LH), (0, 0, 0, 0)); base = LH - 30
        for i, tl in enumerate(self.t_land):                            # thùng dưới vẽ trước, thùng trên đè lên
            u = (t - (tl - self.DROP_T)) / self.DROP_T                  # 0 = bắt đầu rơi, 1 = chạm chồng
            if u < 0:
                continue
            y = base - dh - step * i
            if u < 1:
                y -= 700 * (1 - u * u)                                  # đang rơi nhanh dần
                lay.alpha_composite(self.drum, (100, int(y)))
            else:                                                       # vừa chạm: bẹp xuống 1 nhịp rồi nảy lại
                q = 1 - 0.20 * math.sin(math.pi * min((t - tl) / 0.16, 1.0))
                d2 = self.drum.resize((int(dw * (2 - q)), max(1, int(dh * q))), Image.BICUBIC)
                lay.alpha_composite(d2, (100 - (d2.width - dw) // 2, int(y + dh - d2.height)))
        lay = sticker(lay, 13)
        v = t - self.t_shake                                            # lắc lư quanh chân chồng, tắt dần sau ~1.6s
        rot = 6 * math.sin(2 * math.pi * v / 0.42) * max(0.0, 1 - v / 1.6) if v >= 0 else 0.0
        if rot:                                                         # xoay quanh đáy chồng: dời tâm xoay về (giữa, đáy)
            big = Image.new("RGBA", (LW, 2 * base), (0, 0, 0, 0)); big.alpha_composite(lay.crop((0, 0, LW, base)), (0, 0))
            lay2 = big.rotate(rot, resample=Image.BICUBIC, center=(LW / 2, base))
            lay = Image.new("RGBA", (LW, LH), (0, 0, 0, 0)); lay.alpha_composite(lay2.crop((0, 0, LW, LH)), (0, 0))
        ImageDraw.Draw(f).ellipse((self.DRUM_X - dw * 0.5, floor - 12, self.DRUM_X + dw * 0.5, floor + 6), fill=self.shadow + (255,))
        paste(f, lay, self.DRUM_X, floor + 30 - LH / 2, out)            # đáy chồng (y = base trên lớp) nằm đúng mặt sàn


if __name__ == "__main__":
    scenelib.run(HTTT)
