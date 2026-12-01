# scenes/luu_y.py – Cảnh "LƯU Ý" (nằm giữa cảnh Truyền thông đa phương tiện và cảnh Kết): quay lại lớp học của cảnh Bản đồ,
# Alex đeo kính cầm que nói thêm 1 ý: 5 hội chia ra cho dễ nhớ thôi, ngành KHÔNG khoá chết nghề; muốn chính xác thì đọc chương trình đào tạo.
#
#   python3 scenes/luu_y.py [--still 3,12] [--lines 1-2]   → output/clips/<NAME>.mp4 + .srt + _tile.png
#
# Diễn biến: [vào cảnh] rơi xuống đáp đất, trên bảng có sẵn 5 hội như cuối cảnh Bản đồ
#   câu 1: "Năm hội này…" 5 cột nảy lần lượt → "…không khoá chết nghề" 1 nhãn đỏ bật ra ở chỗ trống dưới 3 cột bên phải
#   câu 2: dọn bảng → 2 hàng  [ngành] ➜ [nghề]:  Kỹ thuật phần mềm ➜ DevOps,  Mạng máy tính ➜ IoT (có dấu tích xanh)
#   câu 3: dọn bảng → 3 bước đánh số (trang web → chương trình đào tạo → kế hoạch giảng dạy), câu chốt đổi tiêu đề thành "CÓ MÔN LÀ CÓ CỬA!"
#   [ra cảnh] nhún rồi nhảy vọt lên (cảnh Kết đáp đất).
# Dùng lại của cảnh Bản đồ (scenes/ban_do.py): nền lớp học + chỗ đặt bảng, 5 hội, cỡ thẻ, cách điều khiển que chỉ.
# Thông tin đã tra trên trang chính thức (2026-11-24): daa.uit.edu.vn → "Chương trình đào tạo" → mỗi ngành có mục "Kế hoạch giảng dạy";
# Kỹ thuật phần mềm có môn tự chọn về DevOps, Mạng máy tính & TTDL có môn về IoT → lời thoại chỉ nói "có môn", không nói "bắt buộc".
import math, os, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "pipeline")); sys.path.insert(0, HERE)
import scenelib
from scenelib import OUTLINE, RED, NAVY, FONT_CARD, font, load, mix, make_card, paste, bump
from rig import ease, pop, sA, sT, NECK, SH_R, TORSO_H, LEGS_H, LEG_OVERLAP
from nganh import stick_arm
from ban_do import BanDo, GROUPS, COL_W, COL_GAP, HEAD_H, CARD_H, ROW_GAP, CARD_FONT, RULE_W, RULE_H, RULE_GAP, TITLE_H, TITLE_GAP

# ===================== 1. KỊCH BẢN =====================
SCRIPT = [
    dict(id=1, head=[("neutral", 0.0), ("grin", 0.40)], arm="pointer", prop=None, dur=None,
         text="Khoan đã, trước khi chào, mình nói thêm một ý. Năm hội này chia ra cho dễ nhớ thôi, chứ ngành không khoá chết nghề."),
    dict(id=2, head=[("grin", 0.0), ("wink", 0.72)], arm="pointer", prop=None, dur=None,
         text="Học Kỹ thuật phần mềm vẫn làm DevOps được. Học Mạng như mình vẫn có môn IoT, ra trường làm IoT cũng được luôn."),
    dict(id=3, head=[("neutral", 0.0), ("wink", 0.86)], arm=[("pointer", 0.0), ("hang", 0.86)], prop=None, dur=None,
         text="Muốn biết chính xác thì lên trang web của UIT, mở chương trình đào tạo của từng ngành, coi kế hoạch giảng dạy có những môn gì. "
              "Có môn là có cửa."),
]
# Mốc trong câu = phần lời đã đọc (số âm tiết đứng trước / tổng số âm tiết của câu)
FIVE, UNLOCK = 10 / 25, 19 / 25                   # câu 1: "NĂM HỘI này…" | "CHỨ NGÀNH không khoá chết nghề"
DEVOPS, NET, IOT = 7 / 29, 10 / 29, 17 / 29       # câu 2: "…làm DEVOPS được" | "HỌC MẠNG như mình…" | "…có môn IOT"
STEPS = [5 / 34, 12 / 34, 20 / 34]                # câu 3: "LÊN trang web…" | "MỞ chương trình đào tạo…" | "COI kế hoạch giảng dạy…"
PUNCH = 29 / 34                                   # câu 3: "CÓ MÔN là có cửa"

# ===================== 2. NỘI DUNG TRÊN BẢNG =====================
GREEN = (18, 160, 122)
# 2 ví dụ ở câu 2: (hội thứ mấy trong GROUPS → lấy màu, tên ngành, hình + tên nghề)
PAIRS = [
    dict(group=0, major="Kỹ thuật|phần mềm", icon="it_cloud_gear", job="DevOps"),
    dict(group=2, major="Mạng máy tính &|Truyền thông dữ liệu", icon="it_smarthome", job="IoT"),
]
# 3 bước ở câu 3: (hình, chữ trên thẻ – dấu | = xuống dòng)
GUIDE = [("it_globe", "daa.uit.edu.vn"), ("it_books", "Chương trình|đào tạo"), ("it_calendar", "Kế hoạch|giảng dạy")]

PAIR_H, PAIR_GAP = 150, 30                        # cao 1 hàng ví dụ, khe giữa 2 hàng
MAJOR_W, JOB_W, ARROW_W, PAIR_SP = 440, 440, 130, 34     # bề ngang thẻ ngành, thẻ nghề, mũi tên; khe giữa chúng
PAIR_TITLE_GAP = 44                               # khe giữa tiêu đề và hàng ví dụ đầu
MAJOR_FONT = 38                                   # cỡ chữ thẻ ngành – 2 thẻ CÙNG cỡ (tên ngành Mạng dài, để 42 thì riêng thẻ đó bị thu chữ)


def draw_icon(card, name, box):
    """Dán mảnh `name` vào giữa ô box = (x0, y0, x1, y1) trên thẻ, thu cho vừa ô."""
    pic = load(name); x0, y0, x1, y1 = box
    s = min((x1 - x0) / pic.width, (y1 - y0) / pic.height)
    pic = pic.resize((max(1, int(pic.width * s)), max(1, int(pic.height * s))), Image.LANCZOS)
    card.alpha_composite(pic, (int((x0 + x1 - pic.width) / 2), int((y0 + y1 - pic.height) / 2)))


def make_job_card(icon, text):
    """Thẻ nghề ở câu 2: hình bên trái + tên nghề chữ to, cả cụm căn giữa thẻ."""
    card = make_card([], JOB_W, PAIR_H, (255, 255, 255), NAVY, 10, shadow=6)
    f = font(FONT_CARD, 56); tw = f.getlength(text); ih = PAIR_H - 56
    pic = load(icon); iw = int(pic.width * ih / pic.height)
    x = (JOB_W - (iw + 24 + tw)) / 2                                       # mép trái của cụm hình + chữ
    draw_icon(card, icon, (x, 28, x + iw, 28 + ih))
    ImageDraw.Draw(card).text((x + iw + 24, PAIR_H / 2 - 2), text, font=f, fill=NAVY + (255,), anchor="lm")
    return card


def make_arrow(w=ARROW_W, h=70):
    """Mũi tên chỉ sang phải vẽ bằng code (thân bo tròn + đầu tam giác, có viền đậm cho hợp nét vẽ tay). Vẽ gấp đôi rồi thu nhỏ."""
    K = 2; im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    mid, head, th = h * K / 2, 58 * K, 11 * K                              # trục giữa, chiều dài đầu mũi tên, nửa bề dày thân
    pts = [(8 * K, mid - th), (w * K - head, mid - th), (w * K - head, 8 * K), (w * K - 8 * K, mid),
           (w * K - head, h * K - 8 * K), (w * K - head, mid + th), (8 * K, mid + th)]
    d.polygon(pts, fill=RED + (255,)); d.line(pts + pts[:2], fill=OUTLINE + (255,), width=5 * K, joint="curve")
    return im.resize((w, h), Image.LANCZOS)


def make_tick(r=30):
    """Dấu tích trắng trong vòng tròn xanh lá (đặt ở góc thẻ nghề: "làm được")."""
    K = 2; im = Image.new("RGBA", (2 * r * K, 2 * r * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((2, 2, 2 * r * K - 3, 2 * r * K - 3), fill=GREEN + (255,), outline=OUTLINE + (255,), width=5 * K)
    c = r * K
    d.line([(c - 0.45 * c, c + 0.02 * c), (c - 0.12 * c, c + 0.36 * c), (c + 0.48 * c, c - 0.34 * c)], fill="white", width=int(0.21 * c), joint="curve")
    return im.resize((2 * r, 2 * r), Image.LANCZOS)


def make_guide_card(icon, text, number):
    """Thẻ 1 bước ở câu 3 – cùng kiểu với thẻ luật chơi của cảnh Bản đồ: số trong vòng tròn đỏ, hình ở giữa, chữ bên dưới (1–2 dòng)."""
    card = make_card([], RULE_W, RULE_H, (255, 255, 255), NAVY, 10, shadow=8)
    lines = text.split("|"); size = 38
    while max(font(FONT_CARD, size).getlength(s) for s in lines) > RULE_W - 44: size -= 1
    f = font(FONT_CARD, size); step = size * 1.22
    text_h = step * 2; pic_h = RULE_H - 54 - text_h - 30                     # chữ luôn chiếm chỗ 2 dòng → hình ở 3 thẻ to bằng nhau
    draw_icon(card, icon, (60, 30, RULE_W - 60, 30 + pic_h))
    d = ImageDraw.Draw(card); y = RULE_H - 30 - text_h / 2 - step * (len(lines) - 1) / 2     # thẻ chỉ có 1 dòng thì dòng đó nằm giữa chỗ 2 dòng
    for s in lines:
        d.text((RULE_W / 2, y), s, font=f, fill=NAVY + (255,), anchor="mm"); y += step
    d.ellipse((16, 16, 78, 78), fill=RED + (255,), outline=OUTLINE + (255,), width=5)
    d.text((47, 46), str(number), font=font(FONT_CARD, 36), fill="white", anchor="mm")
    return card


# ===================== 3. CẢNH =====================
class LuuY(BanDo):
    NAME = "15_luu_y"
    VOICE = "luu_y"
    SCRIPT = SCRIPT
    ENTER, EXIT = "land", "jump"                  # vào: đáp đất (sau cú nhảy cuối cảnh Truyền thông đa phương tiện) | ra: nhảy sang cảnh Kết

    def setup(self):
        self.bg = self.make_background()                               # nền lớp học + self.board (hàm của cảnh Bản đồ)
        x0, y0, x1, y1 = self.board; bw, bh = x1 - x0, y1 - y0; mx = (x0 + x1) / 2

        # Tay cầm que + 2 dáng tay của cảnh (giống cảnh Bản đồ)
        arm, cap, _ = stick_arm(0.60)
        self.char.add_arm("armR_pointer", arm, cap, sA)
        REST = 68                                                      # góc nghỉ: đầu que nằm dưới mép bảng
        self.POSES = dict(scenelib.POSES,
            hang=dict(arms=[dict(piece="armL_hang", sh="L"), dict(piece="armR_pointer", sh="R", ang=16)]),
            pointer=dict(arms=[dict(piece="armL_hang", sh="L"), dict(piece="armR_pointer", sh="R", ang=self.pointer_angle, front=True)]))
        k = self.char.k
        ty = self.FEET_Y - LEGS_H * k + LEG_OVERLAP * k - TORSO_H * sT * k
        self.shoulder = (self.CHAR_X + (SH_R[0] - NECK[0]) * sT * k, ty + SH_R[1] * sT * k)
        aim = lambda x, y: math.degrees(math.atan2(x - self.shoulder[0], y - self.shoulder[1]))    # góc từ vai tới điểm (x, y)

        r1, r2, r3 = (self.rows + [None, None])[:3]                    # (--lines có thể chỉ dựng 1–2 câu đầu)
        FAR = 1e9
        # ---------- câu 1: bảng 5 hội (đã lên màu, có sẵn từ đầu cảnh) + nhãn "không khoá chết nghề"
        cols_w = 5 * COL_W + 4 * COL_GAP; cols_h = HEAD_H + 3 * (CARD_H + ROW_GAP)
        cx0, cy0 = x0 + (bw - cols_w) / 2, y0 + (bh - cols_h) / 2
        self.t_five = r1["cut"](FIVE); self.t_unlock = r1["cut"](UNLOCK)
        self.cols = []                                                 # mỗi cột: danh sách (ảnh, x, y) – nhãn hội rồi các thẻ ngành
        for i, g in enumerate(GROUPS):
            x = cx0 + i * (COL_W + COL_GAP) + COL_W / 2
            col = [(make_card(g["name"].split("|"), COL_W, HEAD_H, g["color"], (255, 255, 255), 25), x, cy0 + HEAD_H / 2)]
            for j, m in enumerate(g["majors"]):
                col.append((make_card(m.split("|"), COL_W, CARD_H, mix(g["color"], 0.24), NAVY, CARD_FONT),
                            x, cy0 + HEAD_H + ROW_GAP + j * (CARD_H + ROW_GAP) + CARD_H / 2))
            self.cols.append(col)
        # nhãn đỏ nằm ở chỗ trống dưới 3 cột bên phải (mỗi cột đó chỉ có 2 ngành): ổ khoá + chữ
        note_w = 3 * COL_W + 2 * COL_GAP
        note = make_card([], note_w, CARD_H, RED, (255, 255, 255), 10, shadow=6)
        f = font(FONT_CARD, 37); text = "KHÔNG KHOÁ CHẾT NGHỀ!"; tw = f.getlength(text)
        ih = CARD_H - 30; lock = load("it_lock"); iw = int(lock.width * ih / lock.height)
        nx = (note_w - (iw + 20 + tw)) / 2
        draw_icon(note, "it_lock", (nx, 15, nx + iw, 15 + ih))
        ImageDraw.Draw(note).text((nx + iw + 20, CARD_H / 2 - 2), text, font=f, fill="white", anchor="lm")
        self.note = note
        self.note_pos = (cx0 + 3 * (COL_W + COL_GAP) + COL_W / 2, cy0 + HEAD_H + ROW_GAP + 2 * (CARD_H + ROW_GAP) + CARD_H / 2)

        # ---------- câu 2: tiêu đề + 2 hàng [ngành] ➜ [nghề]
        self.t_clear1 = r2["t0"] - 0.10 if r2 else FAR                 # dọn bảng 5 hội
        self.title2 = make_card(["HỌC NGÀNH NÀY, VẪN LÀM ĐƯỢC NGHỀ KIA"], 860, TITLE_H, NAVY, (255, 255, 255), 36, shadow=6)
        block_h = TITLE_H + PAIR_TITLE_GAP + 2 * PAIR_H + PAIR_GAP
        by0 = y0 + (bh - block_h) / 2
        self.title2_pos = (mx, by0 + TITLE_H / 2)
        row_w = MAJOR_W + ARROW_W + JOB_W + 2 * PAIR_SP; px0 = x0 + (bw - row_w) / 2
        self.arrow, self.tick = make_arrow(), make_tick()
        self.pairs = []
        if r2:
            t_major = [r2["t0"] + 0.15, r2["cut"](NET)]                # lúc đọc tên ngành
            t_job = [r2["at"](DEVOPS), r2["at"](IOT)]                  # lúc đọc tên nghề
            for i, p in enumerate(PAIRS):
                y = by0 + TITLE_H + PAIR_TITLE_GAP + i * (PAIR_H + PAIR_GAP) + PAIR_H / 2
                color = GROUPS[p["group"]]["color"]
                self.pairs.append(dict(
                    major=make_card(p["major"].split("|"), MAJOR_W, PAIR_H, mix(color, 0.24), NAVY, MAJOR_FONT, shadow=6),
                    job=make_job_card(p["icon"], p["job"]), y=y, t_major=t_major[i], t_job=t_job[i],
                    x_major=px0 + MAJOR_W / 2, x_arrow=px0 + MAJOR_W + PAIR_SP + ARROW_W / 2,
                    x_job=px0 + MAJOR_W + ARROW_W + 2 * PAIR_SP + JOB_W / 2))

        # ---------- câu 3: tiêu đề + 3 bước đánh số (cùng chỗ, cùng cỡ với 3 thẻ luật chơi của cảnh Bản đồ)
        self.t_clear2 = r3["t0"] - 0.10 if r3 else FAR
        rules_w = 3 * RULE_W + 2 * RULE_GAP; rules_h = TITLE_H + TITLE_GAP + RULE_H
        rx, ry = x0 + (bw - rules_w) / 2, y0 + (bh - rules_h) / 2
        self.title3 = make_card(["MUỐN BIẾT CHÍNH XÁC?"], 620, TITLE_H, NAVY, (255, 255, 255), 36, shadow=6)
        self.punch = make_card(["CÓ MÔN LÀ CÓ CỬA!"], 620, TITLE_H, RED, (255, 255, 255), 40, shadow=6)
        self.title3_pos = (mx, ry + TITLE_H / 2)
        self.t_steps = [r3["cut"](v) for v in STEPS] if r3 else []
        self.t_punch = r3["cut"](PUNCH) if r3 else FAR
        self.guide = [dict(im=make_guide_card(icon, text, i + 1),
                           pos=(rx + i * (RULE_W + RULE_GAP) + RULE_W / 2, ry + TITLE_H + TITLE_GAP + RULE_H / 2)) for i, (icon, text) in enumerate(GUIDE)]

        # ---------- hiệu ứng tiếng (tiếng đáp đất / nhảy đi do SceneBase tự đặt)
        for i in range(5):
            self.sound(self.t_five + 0.07 * i + 0.05, "pop", rate=0.9 + 0.06 * i)          # 5 cột nảy lần lượt
        self.sound(self.t_unlock + 0.05, "pop_big")
        if r2:
            self.sound(self.t_clear1 + 0.35, "pop_big", rate=0.85)                          # tiêu đề câu 2
            for i, p in enumerate(self.pairs):
                self.sound(p["t_major"] + 0.05, "pop", rate=1.0 + 0.1 * i)
                self.sound(p["t_job"] + 0.05, "pop_big", rate=1.05 + 0.1 * i)
                self.sound(p["t_job"] + 0.32, "ting", gain=0.7)                             # dấu tích xanh
        if r3:
            self.sound(self.t_clear2 + 0.35, "pop_big", rate=0.85)
            for i, t in enumerate(self.t_steps):
                self.sound(t + 0.05, "pop_big", rate=1.0 + 0.10 * i)
            self.sound(self.t_punch + 0.05, "sparkle")

        # ---------- mốc góc của que chỉ: (thời điểm, góc, có gõ không) – cách chạy giống cảnh Bản đồ (BanDo.pointer_angle)
        self.keys = [(0.0, REST, False),
                     (self.t_five - 0.12, aim(self.cols[1][0][1], cy0 + cols_h * 0.55), True), (self.t_five + 0.75, REST, False),
                     (self.t_unlock - 0.12, aim(self.note_pos[0] - 200, self.note_pos[1] + 30), True), (self.t_unlock + 0.70, REST, False)]
        for p in self.pairs:                                           # câu 2: chỉ vào thẻ ngành lúc đọc tên ngành
            self.keys += [(p["t_major"] - 0.05, aim(p["x_major"] - 80, p["y"] + 40), True), (p["t_major"] + 0.80, REST, False)]
        for i, (t, g) in enumerate(zip(self.t_steps, self.guide)):     # câu 3: thẻ 1 chỉ vào hình, thẻ 2–3 ngoài tầm que nên gõ ngang dưới thẻ 1
            target = aim(g["pos"][0], g["pos"][1] - 70) if i == 0 else 86 - 1.5 * (i - 1)
            self.keys += [(t - 0.12, target, True), (t + 0.55, REST, False)]
        self.keys.sort(key=lambda k: k[0])

    def draw_back(self, f, t):
        """Vẽ nội dung trên bảng theo 3 câu thoại."""
        # ----- câu 1: 5 hội + nhãn đỏ; sang câu 2 thì trượt lên + mờ dần, lần lượt từng cột
        out = t - self.t_clear1
        if out < 0.45:
            for i, col in enumerate(self.cols):
                k = ease((out - 0.03 * i) / 0.30) if out > 0 else 0.0
                s = bump(t - self.t_five - 0.07 * i, 0.32, 0.10)       # "Năm hội này": từng cột nảy lên 1 cái, từ trái qua phải
                for im, x, y in col:
                    paste(f, im, x, y - 70 * k, s, 0.0, 1 - k)
            k = ease((out - 0.09) / 0.30) if out > 0 else 0.0
            wob = 1.5 * math.sin(2.4 * (t - self.t_unlock)) if t > self.t_unlock else 0.0
            paste(f, self.note, self.note_pos[0], self.note_pos[1] - 70 * k, pop(t, self.t_unlock) * bump(t - self.t_unlock - 0.35, 0.25, 0.06), wob, 1 - k)
        # ----- câu 2: tiêu đề + 2 hàng ví dụ; sang câu 3 thì trượt lên + mờ dần
        out2 = t - self.t_clear2
        if out > 0.15 and out2 < 0.45:
            k = ease(out2 / 0.30) if out2 > 0 else 0.0
            paste(f, self.title2, self.title2_pos[0], self.title2_pos[1] - 70 * k, pop(t, self.t_clear1 + 0.30), 0.0, 1 - k)
            for p in self.pairs:
                y = p["y"] - 70 * k
                paste(f, p["major"], p["x_major"], y, pop(t, p["t_major"]), 0.0, 1 - k)
                a = ease((t - p["t_job"] + 0.22) / 0.22)                # mũi tên trượt ra trước thẻ nghề 1 nhịp
                paste(f, self.arrow, p["x_arrow"] - 26 * (1 - a), y, 1.0, 0.0, a * (1 - k))
                paste(f, p["job"], p["x_job"], y, pop(t, p["t_job"]) * bump(t - p["t_job"] - 0.30, 0.25, 0.06), 0.0, 1 - k)
                paste(f, self.tick, p["x_job"] + JOB_W / 2 - 14, y - PAIR_H / 2 + 12, pop(t, p["t_job"] + 0.27), 0.0, 1 - k)
        # ----- câu 3: tiêu đề + 3 bước; tới câu chốt thì tiêu đề lật sang thẻ đỏ "CÓ MÔN LÀ CÓ CỬA!"
        if out2 > 0.15:
            x, y = self.title3_pos
            if t < self.t_punch:
                paste(f, self.title3, x, y, pop(t, self.t_clear2 + 0.30))
            else:
                u = t - self.t_punch
                paste(f, self.punch, x, y, pop(t, self.t_punch) * 1.12 * bump(u - 0.35, 0.25, 0.06), 2.0 * math.sin(2.6 * u))
            for g, ts in zip(self.guide, self.t_steps):
                paste(f, g["im"], g["pos"][0], g["pos"][1], pop(t, ts) * bump(t - ts - 0.35, 0.25, 0.05), 2.0 * math.sin(2.2 * (t - ts)) if t > ts else 0.0)


if __name__ == "__main__":
    scenelib.run(LuuY)
