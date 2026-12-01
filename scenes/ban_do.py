# scenes/ban_do.py – Cảnh 2 "BẢN ĐỒ 12 NGÀNH": Alex đeo kính, cầm que chỉ, đứng trong lớp gom 12 ngành thành 5 hội.
#
# Chạy (từ thư mục dự án, đã bật venv):
#   python3 scenes/ban_do.py                 → output/clips/<NAME>.mp4 + .srt + _tile.png
#   python3 scenes/ban_do.py --still 0.5,6   → output/clips/<NAME>_still_0.50.png ... (xem nhanh khung hình)
#
# Diễn biến: [vào cảnh] máy quay lia tới, Alex rơi xuống đáp đất → câu 1: 12 thẻ ngành bật ra trên bảng, gom thành 5 cột,
#            đọc tới hội nào cột đó lên màu + hiện nhãn hội → câu 2: bảng đổi sang 3 thẻ "Học gì · Ghế nào · Làm gì"
#            → [ra cảnh] Alex nhún rồi nhảy vọt lên. Phần chuyển cảnh và mọi thứ dùng chung nằm trong scenelib.py.
# Thẻ ngành, nhãn hội, thẻ luật chơi đều VẼ BẰNG CODE (chữ rõ, sửa được); ảnh ChatGPT chỉ có nền lớp học + kính + que chỉ + ghế.
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import scenelib
from scenelib import SceneBase, W, H, OUTLINE, RED, NAVY, FONT_CARD, font, load, ENTER_LAND
from scenelib import mix, make_card, paste, bump, find_board       # thẻ chữ vẽ bằng code + dò mặt bảng (dùng chung)
from rig import capinfo, ease, pop, put, sA, sT, NECK, SH_R, TORSO_H, LEGS_H, LEG_OVERLAP

# ===================== 1. KỊCH BẢN =====================
# Cách viết giống scenes/intro.py. `arm` = tên dáng trong POSES (scenelib.py + 2 dáng riêng của cảnh này: "hang", "pointer").
SCRIPT = [
    dict(id=1, head="grin", arm="pointer", prop=None, dur=None,
         text="Mười hai ngành nghe thì nhiều, nhưng gom lại chỉ có năm hội thôi. Hội viết phần mềm, hội dữ liệu với AI, "
              "hội hạ tầng với bảo mật, hội phần cứng, và hội kinh doanh sáng tạo."),
    dict(id=2, head=[("neutral", 0.0), ("wink", 0.72)], arm=[("pointer", 0.0), ("hang", 0.72)], prop=None, dur=None,
         text="Luật chơi: mỗi ngành mình nói ba thứ. Học cái gì, ra trường ngồi ghế nào, và cái ghế đó mỗi ngày làm gì. "
              "Nhanh, gọn, không chèn quảng cáo điện thoại. Rồi, vô!"),
]
# Mốc trong câu (phần lời đã đọc, 0..1 – tính theo số âm tiết) để hình trên bảng chạy đúng theo chữ:
GATHER = 0.20                                     # câu 1: "…nhưng GOM LẠI…" → 12 thẻ trượt về 5 cột
NAMED = [0.36, 0.46, 0.615, 0.77, 0.846]          # câu 1: lúc đọc tên từng hội → cột đó lên màu + hiện nhãn
RULES_AT = [0.235, 0.32, 0.47]                    # câu 2: "Học cái gì" / "ngồi ghế nào" / "mỗi ngày làm gì"

# ===================== 2. NỘI DUNG TRÊN BẢNG =====================
# 5 hội × các ngành (dấu | = xuống dòng trên thẻ). Màu mỗi hội: nhãn tô màu đậm, thẻ ngành tô màu đó pha nhạt.
GROUPS = [
    dict(name="Hội viết|phần mềm",       color=(52, 120, 246), majors=["Kỹ thuật|phần mềm", "Hệ thống|thông tin", "Công nghệ|thông tin"]),
    dict(name="Hội dữ liệu|& AI",         color=(142, 92, 222), majors=["Khoa học|máy tính", "Trí tuệ|nhân tạo", "Khoa học|dữ liệu"]),
    dict(name="Hội hạ tầng|& bảo mật",    color=(18, 160, 122), majors=["Mạng máy tính|& Truyền thông|dữ liệu", "An toàn|thông tin"]),
    dict(name="Hội|phần cứng",            color=(240, 140, 36), majors=["Kỹ thuật|máy tính", "Thiết kế|vi mạch"]),
    dict(name="Hội kinh doanh|& sáng tạo", color=(232, 74, 96), majors=["Thương mại|điện tử", "Truyền thông|đa phương tiện"]),
]
RULES = [("it_books", "Học gì"), ("it_chair", "Ghế nào"), ("it_laptop", "Làm gì")]     # 3 thứ sẽ nói ở mỗi ngành
# Thứ tự 12 thẻ lúc mới bật ra (xếp lưới 4×3, cố ý lộn xộn để thấy rõ là sau đó chúng được "gom" lại): (hội, ngành trong hội)
SHUFFLE = [(2, 0), (0, 1), (4, 0), (1, 2), (3, 1), (1, 0), (0, 2), (2, 1), (4, 1), (0, 0), (3, 0), (1, 1)]

# ===================== 3. BỐ CỤC =====================
# Nền phóng to một chút (neo góc dưới-phải) để cái BẢNG to ra → nội dung trên bảng có lề thoáng, không sát mép bảng.
# Cửa sổ bên trái vì thế chỉ còn thấy một dải hẹp. Vùng đặt thẻ = mặt bảng trắng, tự dò trong make_background().
BG_ZOOM = 1.08
LOGO_UP = 56                 # dời logo trên tường lên bấy nhiêu px (ở chỗ cũ nó nằm ngay sau đầu nhân vật, bị tóc che mất phần dưới)
MARGIN_X, MARGIN_Y = 55, 45  # lề tối thiểu từ mép mặt bảng trắng tới nội dung (ngang, dọc)
COL_W, COL_GAP = 218, 14     # 5 cột: bề rộng 1 cột (= bề rộng thẻ), khe giữa 2 cột
HEAD_H, CARD_H, ROW_GAP = 90, 116, 14             # cao nhãn hội, cao thẻ ngành, khe dọc giữa các thẻ
CARD_FONT = 28               # cỡ chữ thẻ; dòng nào dài quá bề rộng thẻ thì cả thẻ tự thu chữ lại cho vừa
GRID_SCALE = 1.2             # lúc mới bật ra (lưới 4×3 rải gần kín bảng) thẻ to gấp 1.2 lần; gom về cột thì thu về cỡ thường
RULE_W, RULE_H, RULE_GAP = 350, 330, 45           # thẻ luật chơi
TITLE_H, TITLE_GAP = 84, 60                       # thanh tiêu đề phía trên 3 thẻ luật chơi; khe giữa tiêu đề và hàng thẻ


def make_rule_card(icon, text, number):
    """Thẻ luật chơi: số thứ tự trong vòng tròn đỏ ở góc, hình minh hoạ ở giữa, chữ to bên dưới."""
    card = make_card([], RULE_W, RULE_H, (255, 255, 255), NAVY, 10, shadow=8)
    pic = load(icon); s = min(190 / pic.height, 230 / pic.width)
    pic = pic.resize((int(pic.width * s), int(pic.height * s)), Image.LANCZOS)
    card.alpha_composite(pic, ((RULE_W - pic.width) // 2, 34 + (190 - pic.height) // 2))
    d = ImageDraw.Draw(card)
    d.text((RULE_W / 2, RULE_H - 56), text, font=font(FONT_CARD, 50), fill=NAVY + (255,), anchor="mm")
    d.ellipse((16, 16, 78, 78), fill=RED + (255,), outline=OUTLINE + (255,), width=5)
    d.text((47, 46), str(number), font=font(FONT_CARD, 36), fill="white", anchor="mm")
    return card


# ===================== 4. CẢNH =====================
class BanDo(SceneBase):
    NAME = "02_ban_do"
    VOICE = "ban_do"         # voice/ban_do_01.wav ... (chưa có thì tạm tính giờ theo số âm tiết và video không có tiếng)
    SYL = 0.22               # tốc độ đọc đo được từ voice INTRO (~0,22 giây mỗi âm tiết) – dùng khi chưa có voice của cảnh này
    BURN_SUB = True
    SCRIPT = SCRIPT
    CHAR_SCALE, CHAR_X, FEET_Y = 0.87, 445, 968
    GLASSES = dict(piece="acc_glasses", w=0.86, y=0.52, dx=-0.05)     # kính tròn; dx âm = dịch sang trái cho cầu kính nằm trên mũi
    ENTER, EXIT = "land", "jump"                  # vào cảnh: rơi xuống đáp đất | ra cảnh: nhảy vọt lên

    # ---- chuẩn bị 1 lần
    def setup(self):
        self.bg = self.make_background()
        x0, y0, x1, y1 = self.board                                    # vùng trắng dùng được của mặt bảng
        bw, bh = x1 - x0, y1 - y0

        # Tay cầm que chỉ = mảnh tay nắm đấm có sẵn (armR_fist) + cây que rời (acc_pointer) đặt SAU nắm tay, thò ra phía dưới.
        # (Mảnh tay cầm que ChatGPT vẽ lệch màu da và hình tay áo so với bộ tay cũ nên không dùng.)
        fist, stick = load("armR_fist"), load("acc_pointer")
        g = 0.60                                                       # cỡ que so với mảnh tay
        stick = stick.resize((int(stick.width * g), int(stick.height * g)), Image.LANCZOS)
        a = np.array(fist)[int(fist.height * 0.80):, :, 3]
        fist_cx = int(np.where(a > 0)[1].mean())                       # tâm ngang của nắm tay (lấy ở 20% phía dưới mảnh)
        top = fist.height - 50                                         # đầu trên của que giấu sau nắm tay 50px
        arm = Image.new("RGBA", (max(fist.width, fist_cx + stick.width), top + stick.height), (0, 0, 0, 0))
        arm.alpha_composite(stick, (fist_cx - stick.width // 2, top))
        arm.alpha_composite(fist, (0, 0))
        self.char.add_arm("armR_pointer", arm, capinfo(fist), sA)      # pivot vai lấy theo mảnh tay gốc
        REST = 68                                                      # góc nghỉ: que chĩa chếch xuống, đầu que nằm dưới mép bảng (không che thẻ)
        self.POSES = dict(scenelib.POSES,
            hang=dict(arms=[dict(piece="armL_hang", sh="L"), dict(piece="armR_pointer", sh="R", ang=16)]),       # tay buông: vẫn cầm que
            pointer=dict(arms=[dict(piece="armL_hang", sh="L"), dict(piece="armR_pointer", sh="R", ang=self.pointer_angle, front=True)]))

        # Vị trí vai phải trên khung hình (để tính góc chĩa que tới 1 điểm trên bảng)
        k = self.char.k
        ty = self.FEET_Y - LEGS_H * k + LEG_OVERLAP * k - TORSO_H * sT * k
        self.shoulder = (self.CHAR_X + (SH_R[0] - NECK[0]) * sT * k, ty + SH_R[1] * sT * k)

        # Mốc thời gian
        r1, r2 = self.rows[0], self.rows[-1]
        self.t_pop = max(r1["t0"] - 0.12, ENTER_LAND + 0.30)           # thẻ bắt đầu bật ra (sau khi Alex đã đáp đất)
        self.t_gather = r1["at"](GATHER)
        self.t_named = [r1["cut"](v) for v in NAMED]                   # cut(): bám vào chỗ ngắt giọng = đúng lúc bắt đầu đọc tên hội
        self.t_clear = r2["t0"] - 0.10 if len(self.rows) > 1 else 1e9  # sang câu 2: dọn bảng
        self.t_rules = [r2["cut"](v) for v in RULES_AT] if len(self.rows) > 1 else []
        self.t_title = self.t_clear + 0.30

        # --- 5 cột (nhãn hội + thẻ ngành): cả khối nằm GIỮA bảng theo cả 2 chiều
        cols_w = 5 * COL_W + 4 * COL_GAP
        cols_h = HEAD_H + 3 * (CARD_H + ROW_GAP)                        # cột cao nhất có 3 thẻ
        cx0, cy0 = x0 + (bw - cols_w) / 2, y0 + (bh - cols_h) / 2
        # --- lưới 4×3 lúc mới bật ra: thẻ to GRID_SCALE lần, rải đều kín vùng đặt thẻ (vùng này đã chừa lề so với mép bảng)
        gw, gh = round(COL_W * GRID_SCALE), round(CARD_H * GRID_SCALE)
        gap_x, gap_y = (bw - 4 * gw) / 3, (bh - 3 * gh) / 2
        rnd = np.random.RandomState(3)
        self.cards = []
        for slot, (gi, mi) in enumerate(SHUFFLE):
            grp = GROUPS[gi]; lines = grp["majors"][mi].split("|")
            self.cards.append(dict(
                group=gi,
                big=make_card(lines, gw, gh, (255, 255, 255), NAVY, round(CARD_FONT * GRID_SCALE)),     # bản to, trắng (trong lưới)
                plain=make_card(lines, COL_W, CARD_H, (255, 255, 255), NAVY, CARD_FONT),                # về cột, chưa lên màu
                color=make_card(lines, COL_W, CARD_H, mix(grp["color"], 0.24), NAVY, CARD_FONT),        # đã lên màu của hội
                grid=(x0 + (slot % 4) * (gw + gap_x) + gw / 2 + rnd.uniform(-9, 9),
                      y0 + (slot // 4) * (gh + gap_y) + gh / 2 + rnd.uniform(-7, 7)),
                tilt=rnd.uniform(-5, 5),                               # thẻ trong lưới hơi nghiêng như giấy dán
                home=(cx0 + gi * (COL_W + COL_GAP) + COL_W / 2, cy0 + HEAD_H + ROW_GAP + mi * (CARD_H + ROW_GAP) + CARD_H / 2),
                t_pop=self.t_pop + 0.055 * slot,
                t_go=self.t_gather + 0.035 * (gi * 3 + mi)))
        self.heads = [dict(im=make_card(g["name"].split("|"), COL_W, HEAD_H, g["color"], (255, 255, 255), 25),
                           pos=(cx0 + i * (COL_W + COL_GAP) + COL_W / 2, cy0 + HEAD_H / 2)) for i, g in enumerate(GROUPS)]
        # --- thẻ luật chơi + tiêu đề: cũng canh giữa bảng
        rules_w = 3 * RULE_W + 2 * RULE_GAP; rules_h = TITLE_H + TITLE_GAP + RULE_H
        rx, ry = x0 + (bw - rules_w) / 2, y0 + (bh - rules_h) / 2
        self.title = make_card(["MỖI NGÀNH, MÌNH NÓI 3 THỨ"], 620, TITLE_H, NAVY, (255, 255, 255), 36, shadow=6)
        self.title_pos = ((x0 + x1) / 2, ry + TITLE_H / 2)
        self.rules = [dict(im=make_rule_card(icon, text, i + 1),
                           pos=(rx + i * (RULE_W + RULE_GAP) + RULE_W / 2, ry + TITLE_H + TITLE_GAP + RULE_H / 2)) for i, (icon, text) in enumerate(RULES)]

        # Hiệu ứng tiếng (bảng SFX trong scenelib.py; tiếng đáp đất và tiếng nhảy đi do SceneBase tự đặt)
        for i, c in enumerate(self.cards):                             # 12 thẻ bật ra: 12 tiếng "pop" cao dần như chạy 1 gam
            self.sound(c["t_pop"] + 0.05, "pop", rate=0.85 + 0.04 * i)
        self.sound(self.t_gather + 0.45, "whoosh", gain=0.8)           # "gom lại": tiếng vút, dứt lúc thẻ về tới cột
        for i, t in enumerate(self.t_named):                           # đọc tên hội nào: 1 tiếng pop to, hội sau cao hơn hội trước
            self.sound(t + 0.05, "pop_big", rate=1.0 + 0.07 * i)
        if len(self.rows) > 1:
            self.sound(self.t_title + 0.05, "pop_big", rate=0.85)      # tiêu đề luật chơi
            for i, t in enumerate(self.t_rules):
                self.sound(t + 0.05, "pop_big", rate=1.0 + 0.10 * i)   # 3 thẻ luật chơi

        # Mốc góc của que chỉ: (thời điểm, góc, có gõ hay không). Tới mỗi mốc que xoay sang góc mới trong ~0.28s.
        # Đọc tới hội/luật nào thì vung que lên chỉ vào đó, gõ 1 cái rồi hạ về góc nghỉ REST để chữ không bị che lâu.
        aim = lambda x, y: math.degrees(math.atan2(x - self.shoulder[0], y - self.shoulder[1]))    # góc từ vai tới điểm (x, y)
        self.keys = [(0.0, REST, False), (r1["t0"], aim((x0 + x1) / 2, (y0 + y1) / 2), True), (r1["t0"] + 0.75, REST, False),
                     (self.t_gather - 0.1, aim(x0 + 380, y0 + 40), False), (self.t_gather + 0.50, REST, False)]     # "gom lại": vung que 1 vòng
        for t, h in zip(self.t_named, self.heads):
            self.keys += [(t - 0.12, aim(h["pos"][0], h["pos"][1] + 150), True), (t + 0.50, REST, False)]
        if len(self.rows) > 1:
            # thẻ luật chơi: thẻ 1 thì chỉ vào hình của nó; thẻ 2, 3 ở xa hơn tầm que → que gõ ngang ngay DƯỚI thẻ 1 (không đè lên chữ "Học gì")
            for i, (t, r) in enumerate(zip(self.t_rules, self.rules)):
                target = aim(r["pos"][0], r["pos"][1] - 70) if i == 0 else 86 - 1.5 * (i - 1)
                self.keys += [(t - 0.12, target, True), (t + 0.55, REST, False)]

    def make_background(self):
        """Nền lớp học (phóng BG_ZOOM lần, cắt đúng 1 khung hình neo góc dưới-phải) + 2 việc: dời logo trên tường lên cao,
        và dò vùng trắng của mặt bảng rồi chừa lề → self.board = vùng đặt thẻ."""
        im = load("bg_classroom").convert("RGB").resize((round(W * BG_ZOOM), round(H * BG_ZOOM)), Image.LANCZOS)
        bg = np.array(im.crop((im.width - W, im.height - H, im.width, im.height)))
        # 1) Logo: tìm các điểm màu xanh dương ở nửa trái-trên của tường → hộp bao; xoá chỗ cũ (tô lại màu tường quanh đó) rồi dán lên cao hơn
        r, g, b = (bg[:, :, i].astype(int) for i in range(3))
        blue = np.zeros((H, W), bool); blue[: H // 2, 90: W // 3] = True      # bỏ dải sát mép trái (trời xanh trong cửa sổ)
        blue &= (b > r + 45)                                           # logo xanh dương; tường màu kem (đỏ > xanh)
        ys, xs = np.where(blue)
        ly0, ly1, lx0, lx1 = ys.min() - 14, ys.max() + 14, xs.min() - 14, xs.max() + 14
        patch = bg[ly0:ly1, lx0:lx1].copy()
        wall = np.median(bg[ly0 - 30:ly0 - 6, lx0:lx1].reshape(-1, 3), axis=0)          # màu tường ngay phía trên logo
        ink = cv2.dilate((np.abs(patch.astype(int) - wall).max(axis=2) > 22).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        bg[ly0:ly1, lx0:lx1] = wall                                    # xoá logo ở chỗ cũ
        dst = bg[ly0 - LOGO_UP:ly1 - LOGO_UP, lx0:lx1]; dst[ink] = patch[ink]            # dán nét logo vào chỗ mới
        # 2) Mặt bảng trắng (trừ lề) = vùng đặt thẻ
        self.board = find_board(bg, MARGIN_X, MARGIN_Y)
        return Image.fromarray(bg).convert("RGBA")

    def pointer_angle(self, t, row):
        """Góc của tay cầm que tại thời điểm t: đi lần lượt qua các mốc trong self.keys, tới nơi thì gõ nhẹ 1 cái."""
        ang = self.keys[0][1]
        for tk, target, tap in self.keys[1:]:
            if t < tk:
                break
            ang += (target - ang) * ease((t - tk) / 0.28)
            u = t - tk - 0.26
            if tap and 0 <= u < 0.22:
                ang -= 8 * math.sin(math.pi * u / 0.22)                # gõ: hạ que 8° rồi nâng lại
        return ang

    # ---- nền + thứ nằm sau nhân vật
    def background(self, t):
        return self.bg.copy()

    def draw_back(self, f, t):
        """Vẽ nội dung trên bảng: thẻ ngành + nhãn hội (câu 1) rồi thẻ luật chơi (câu 2)."""
        out = t - self.t_clear                                         # > 0: đang dọn bảng để sang câu 2
        if out < 0.45:
            for i, hd in enumerate(self.heads):                        # nhãn hội: bật ra lúc đọc tên hội
                k = ease((out - 0.03 * i) / 0.30) if out > 0 else 0.0  # dọn bảng: trượt lên + mờ dần, lần lượt từng cột
                paste(f, hd["im"], hd["pos"][0], hd["pos"][1] - 70 * k, pop(t, self.t_named[i]), 0.0, 1 - k)
            moving = []
            for c in self.cards:
                if t < c["t_pop"]:
                    continue
                g = ease((t - c["t_go"]) / 0.55)                       # 0 = còn trong lưới, 1 = đã về cột của hội mình
                x = c["grid"][0] + (c["home"][0] - c["grid"][0]) * g
                y = c["grid"][1] + (c["home"][1] - c["grid"][1]) * g - 46 * math.sin(math.pi * g)     # bay theo đường vòng lên một chút
                named = t - self.t_named[c["group"]]
                s = pop(t, c["t_pop"], 0.30) * bump(named)
                k = ease((out - 0.03 * c["group"]) / 0.30) if out > 0 else 0.0
                if g < 1:                                              # còn trong lưới / đang bay: dùng bản to, thu dần về cỡ thường
                    im, s = c["big"], s * (1 + (1 / GRID_SCALE - 1) * g)
                else:
                    im = c["color"] if named >= 0 else c["plain"]
                item = (im, x, y - 70 * k, s, c["tilt"] * (1 - g), 1 - k)
                if 0 < g < 1: moving.append(item)                      # thẻ đang bay vẽ SAU để nằm trên thẻ đứng yên
                else: paste(f, *item)
            for item in moving:
                paste(f, *item)
        if out > 0.15:
            paste(f, self.title, self.title_pos[0], self.title_pos[1], pop(t, self.t_title))
            for r, tr in zip(self.rules, self.t_rules):
                paste(f, r["im"], r["pos"][0], r["pos"][1], pop(t, tr) * bump(t - tr - 0.35, 0.25, 0.05), 2.0 * math.sin(2.2 * (t - tr)) if t > tr else 0.0)


if __name__ == "__main__":
    scenelib.run(BanDo)
