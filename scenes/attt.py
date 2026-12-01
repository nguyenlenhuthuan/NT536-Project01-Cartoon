# scenes/attt.py – Cảnh ngành AN TOÀN THÔNG TIN (ngành thứ 2 của "Hội hạ tầng & bảo mật").
#   python3 scenes/attt.py [--still 3,12] [--lines 1-2]   → output/clips/<NAME>.mp4 + .srt + _tile.png
# Vào cảnh: tay đang hạ sau cú QUẸT của cảnh Mạng máy tính. Ra cảnh: nhảy vọt lên (sang hội kế tiếp).
# Alex đội mũ phớt TRẮNG (chơi chữ "white hat" = hacker mũ trắng). Kính đen chỉ đeo ở câu 1 cho ra dáng hacker,
# sang câu 2 thì nháy 1 cái tháo kính ra – đeo suốt cảnh sẽ che mắt, mất hết biểu cảm.
# Khung chung của các cảnh ngành (mặt trắng, thẻ job, phụ kiện) nằm trong nganh.py.
import os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "pipeline")); sys.path.insert(0, HERE)
import math
import scenelib
from scenelib import T_REST, pop, ease, paste
from nganh import NganhScene, side_sprite, on_floor

GREEN = (18, 160, 122)           # màu của "Hội hạ tầng & bảo mật" (giống ở cảnh Bản đồ)

SCRIPT = [
    dict(id=1, head="grin", arm=[("hang", 0.0), ("point_viewer", 0.72)], prop=None, dur=None,
         text="An toàn thông tin: ngành duy nhất mà đi hack là được trả lương. Miễn là có hợp đồng."),
    dict(id=2, head="grin", arm=[("point_screen", 0.0), ("hang", 0.42)], prop=None, dur=None,
         text="Pentester: được công ty thuê để tấn công chính công ty đó. Tìm ra lỗ hổng trước khi kẻ xấu tìm ra, rồi viết báo cáo cho người ta vá."),
    dict(id=3, head=[("neutral", 0.0), ("wink", 0.62)], arm=[("spread", 0.0), ("hang", 0.30)], prop=None, dur=None,
         text="SOC Analyst: ngồi phòng giám sát, canh cảnh báo suốt ngày đêm. Giống bảo vệ toà nhà, nhưng toà nhà là hệ thống mạng."),
    dict(id=4, head=[("think", 0.0), ("neutral", 0.55)], arm=[("think", 0.0), ("hang", 0.55)], prop=None, dur=None,
         text="Ứng cứu sự cố với điều tra số: lỡ bị hack rồi thì ai vô dọn, lần theo dấu vết, tìm xem kẻ gian vô bằng cửa nào."),
    dict(id=5, head="grin", arm=[("yeah", 0.0), ("hang", 0.28)], prop=None, dur=None,
         text="Sinh viên ngành này hay đi thi CTF, giải đấu hack có luật. Kiểu thể thao điện tử, nhưng chiến lợi phẩm là một dòng chữ gọi là flag."),
    dict(id=6, head=[("neutral", 0.0), ("nervous", 0.66)], arm=[("hang", 0.0), ("hang_shake", 0.66)], prop=None, dur=None,
         text="Nghề này, hệ thống yên bình thì không ai nhớ tới bạn. Có biến thì ai cũng nhớ."),
]

# Phụ kiện (số đo đã thử trên ảnh nhân vật): mũ phớt trắng vành nằm trên lông mày; kính đen che đúng 2 mắt, lệch trái như kính tròn.
WHITEHAT = dict(piece="acc_whitehat", w=1.18, y=-0.121)      # (bản đầu w=1.30, y=-0.18 bị chê to → thu còn 1.18, đáy vành mũ giữ nguyên chỗ)
SUNGLASSES = dict(piece="acc_sunglasses", w=0.86, y=0.54, dx=-0.05)


class ATTT(NganhScene):
    NAME = "10_attt"
    VOICE = "attt"
    SCRIPT = SCRIPT
    BG = "bg_soc"
    MAJOR = "AN TOÀN THÔNG TIN"
    COLOR = GREEN
    ENTER, EXIT = "swipe", "jump"
    LOOKS = [dict(head=[SUNGLASSES, WHITEHAT]),            # câu 1: mũ trắng + kính đen
             dict(line=2, head=[WHITEHAT])]                # đầu câu 2: tháo kính, chỉ có sao vàng lấp lánh (không nhảy, không loé trắng)
    BOARD = [
        # câu 1 – đi hack mà được trả lương
        dict(line=1, at=0.21, kind="info", title="Đi hack|được trả lương", desc="Miễn là có hợp đồng",
             icons=[dict(piece="it_money", cell="tl"), dict(piece="it_clipboard", cell="br")]),
        # câu 2–4 – ba cái ghế
        dict(line=2, kind="job", title="Pentester", desc="Tấn công thử theo hợp đồng,|tìm lỗ hổng trước kẻ xấu",
             icons=[dict(piece="it_shield", cell="tl"), dict(piece="it_bug", cell="br")]),
        dict(line=3, kind="job", title="SOC Analyst", desc="Trực phòng giám sát,|canh cảnh báo suốt ngày đêm", icons=["it_siren"]),
        dict(line=4, kind="job", title="Ứng cứu sự cố|Điều tra số", desc="Bị hack rồi: vô dọn dẹp,|lần theo dấu vết kẻ gian",
             icons=[dict(piece="it_footprints", h=0.56, dx=-0.10, dy=-0.08), dict(piece="it_magnifier", h=0.56, dx=0.16, dy=0.14)]),
        # câu 5 – sân chơi của sinh viên ngành này
        dict(line=5, kind="info", title="Thi CTF", desc="Giải đấu hack có luật,|ai lấy được “flag” thì thắng",
             icons=[dict(piece="it_trophy", cell="tl"), dict(piece="it_flag", cell="br")]),
        # câu 6 – yên bình thì không ai nhớ
        dict(line=6, at=0.11, kind="say", side="L", text="Yên bình: không ai nhớ", size=40),
        dict(line=6, at=0.11, kind="pic", piece="it_shield", x=0.82, y=0.24, h=0.42, sfx="pop"),
        dict(line=6, at=0.667, kind="say", side="R", text="Có biến: ai cũng nhớ!", size=40, rate=1.15),
        dict(line=6, at=0.667, kind="pic", piece="it_siren", x=0.16, y=0.76, h=0.42, sfx="boing"),
    ]


    # ---------- CHI TIẾT PHỤ (câu 4 – điều tra số "lần theo dấu vết, tìm xem kẻ gian vô bằng cửa nào"): dấu chân hiện TỪNG BƯỚC trên sàn,
    # đi từ phải sang trái (qua sau lưng Alex) tới 1 cánh cửa hé mở; tới nơi thì đèn báo động trên cửa bật lên nháy.
    DOOR_X, DOOR_H = 132, 270                   # cánh cửa đứng sát mép trái
    STEPS_FROM, STEP_GAP, STEP_N = 1500, 172, 8 # bước đầu ở x nào, mỗi bước cách nhau bao nhiêu px, mấy bước
    TRACE_AT, DOOR_AT = 16 / 28, 26 / 28        # câu 4: "LẦN THEO dấu vết…" | "…vô bằng CỬA NÀO"

    def setup(self):
        super().setup()
        # 1 "bước" = mảnh it_footprints (1 cặp dấu giày) xoay cho mũi giày chĩa sang trái; bước lẻ lật dọc cho so le trái – phải
        step = side_sprite("it_footprints", 84, rot=90, px=9)
        self.steps = [step, step.transpose(Image.FLIP_TOP_BOTTOM)]
        self.door = side_sprite("side_gate", self.DOOR_H)               # cửa an ninh hé mở, có khoá số (it_door bị chê xấu)
        self.siren = side_sprite("it_siren", 96, px=9)
        r = self.row(4)
        self.t_trace = r["cut"](self.TRACE_AT) if r else 1e9
        self.t_door = r["cut"](self.DOOR_AT) if r else 1e9
        self.t_trace_off = r["t1"] - T_REST if r else 1e9
        self.t_door_in = r["t0"] + 0.10 if r else 1e9                   # cánh cửa có sẵn từ đầu câu
        gap = (self.t_door - 0.15 - self.t_trace) / self.STEP_N         # các bước hiện đều nhau, bước cuối tới cửa ngay trước "cửa nào"
        self.step_t = [self.t_trace + gap * i for i in range(self.STEP_N)]
        if r:
            for i, ts in enumerate(self.step_t): self.sound(ts + 0.03, "pop", rate=0.75 + 0.05 * i, gain=0.55)
            self.sound(self.t_door + 0.05, "alarm")                     # đèn báo động bật lên: còi kêu 1 tiếng (0.5s – vừa kịp trước khi hết câu)

    def draw_back(self, f, t):
        super().draw_back(f, t)
        if not self.t_door_in <= t < self.t_trace_off + 0.2:
            return
        out = 1 - ease((t - self.t_trace_off) / 0.15)
        floor = self.FEET_Y - 4
        on_floor(f, self.door, self.DOOR_X, floor, scale=pop(t, self.t_door_in) * out, shadow=self.shadow)
        for i, ts in enumerate(self.step_t):                            # dấu chân: nằm sát chân tường (cao hơn vùng phụ đề)
            if t >= ts:
                paste(f, self.steps[i % 2], self.STEPS_FROM - self.STEP_GAP * i, floor - 52 + 12 * (i % 2), pop(t, ts, 0.18) * out)
        if t >= self.t_door:                                            # đèn báo động trên nóc cửa: bật ra rồi nháy to nhỏ + lắc
            u = t - self.t_door
            paste(f, self.siren, self.DOOR_X, floor - self.DOOR_H - 52, pop(t, self.t_door) * out * (1 + 0.10 * math.sin(2 * math.pi * u / 0.30)), 7 * math.sin(2 * math.pi * u / 0.30))


if __name__ == "__main__":
    scenelib.run(ATTT)
