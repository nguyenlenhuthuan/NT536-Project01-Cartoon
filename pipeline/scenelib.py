# scenelib.py – Phần DÙNG CHUNG của mọi cảnh trong scenes/ (tách từ scenes/intro.py khi làm cảnh thứ 2).
#
# Mỗi cảnh (scenes/<tên>.py) chỉ khai báo: bảng SCRIPT, bố cục, PROPS và 1 class kế thừa SceneBase có hàm background().
# File này lo: dòng thời gian (theo voice hoặc tạm tính), phụ đề + .srt, dáng tay/biểu cảm theo thời gian, hiệu ứng prop,
#              CHUYỂN CẢNH (nhảy lên / đáp đất + máy quay lia theo), vòng render + ghép tiếng + ảnh tile.
import math, os, re, subprocess, sys, time
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

from paths import ROOT, FONTS, CLIPS
from rig import Character, ease, load, pop, put, sticker, talking
import voice

W, H, FPS = 1920, 1080, 30

# ===================== 1. THỜI GIAN =====================
SYL, PAUSE = 0.27, 0.40      # giây cho 1 âm tiết (khi chưa có voice); quãng nghỉ cuối mỗi câu
T_IN = 0.30                  # thời gian đưa tay từ buông vào dáng mới ở đầu mỗi dòng
T_REST, T_DOWN = 0.30, 0.20  # cuối mỗi dòng: 0.3s về neutral + tay buông (0.2s đầu là hạ tay) rồi mới sang dòng sau
MOUTH_STEP = 0.15            # nhép miệng: mỗi nhịp mở/đóng giữ bấy nhiêu giây. Tăng lên = nhép chậm hơn
SUB_MAX = 42                 # số ký tự tối đa của 1 đoạn phụ đề
# Từ không đọc theo kiểu "1 chữ = 1 âm tiết" (chữ viết tắt, tiếng Anh)
SYL_FIX = {"hello": 2, "alex": 2, "tp.hcm": 5, "uit": 3, "it": 2, "ai": 2, "ctf": 3,
           "iot": 3, "wifi": 2, "robot": 2, "silicon": 3, "tape-out": 2,
           "online": 2, "marketing": 3, "digital": 3, "seo": 3, "viral": 2, "shipper": 2, "martech": 2, "python": 2, "video": 3, "devops": 2}

# ===================== 2. DÁNG TAY (dùng chung; cảnh có thể thêm/sửa trong POSES riêng của nó) =====================
# Mỗi tay: piece = tên mảnh trong parts/, sh = gắn vào vai nào ("L" = bên trái màn hình, "R" = bên phải),
#          ang = góc đích (dương = ngược chiều kim đồng hồ; tay R giơ ra ngoài là dương, tay L là âm)
#                – hoặc 1 HÀM ang(t, row) trả về góc, khi góc cần đổi theo thời gian (vd. que chỉ lia qua từng cột),
#          wig/spd = biên độ (độ) và tốc độ lắc quanh góc đích, front = vẽ trên đầu (tay đang chuyển động luôn trên cùng).
# Tay "hang" tự đung đưa nhẹ theo nhịp thở. jump = nhảy 1 cái (px) lúc vừa vào dáng.
POSES = {
    "hang":           dict(arms=[dict(piece="armL_hang", sh="L"), dict(piece="armR_hang", sh="R")]),
    "wave":           dict(arms=[dict(piece="armL_hang", sh="L"), dict(piece="armR_open", sh="R", ang=150, wig=20, spd=13, front=True)]),
    "point_building": dict(arms=[dict(piece="armL_hang", sh="L"), dict(piece="armR_point", sh="R", ang=55, wig=2, spd=9, front=True)]),
    "think":          dict(arms=[dict(piece="armL_hang", sh="L"), dict(piece="bentR_fist", sh="R", ang=-62, front=True)]),
    "spread":         dict(arms=[dict(piece="armR_open", sh="R", ang=55, front=True), dict(piece="armL_open", sh="L", ang=-55, front=True)]),
    "hang_shake":     dict(arms=[dict(piece="armL_hang", sh="L", wig=5, spd=16), dict(piece="armR_hang", sh="R", wig=-5, spd=16)]),
    # "yeah": 2 mảnh tay gập đặt CHÉO vai (tay gập trái gắn vai phải và ngược lại) rồi giơ nắm đấm lên
    "yeah":           dict(arms=[dict(piece="bentL_fist", sh="R", ang=95, wig=6, spd=12, front=True),
                                 dict(piece="bentR_fist", sh="L", ang=-95, wig=-6, spd=12, front=True)], jump=56),
    "point_viewer":   dict(arms=[dict(piece="armL_hang", sh="L"), dict(piece="armR_point", sh="R", ang=20, wig=3, spd=8, front=True)]),
}
HEAD_TILT = {"think": 8, "wink": -4}      # độ nghiêng đầu riêng của vài biểu cảm

# ===================== 3. MÀU + CHỮ =====================
OUTLINE, RED, BLUE, NAVY = (40, 40, 40), (232, 74, 60), (40, 90, 200), (30, 45, 80)
# Font chữ: Be Vietnam Pro (thư mục fonts/, giấy phép mở OFL, thiết kế riêng cho tiếng Việt)
FONT_CARD = os.path.join(FONTS, "BeVietnamPro-ExtraBold.ttf")    # đậm nhất → thẻ/tiêu đề
FONT_SUB = os.path.join(FONTS, "BeVietnamPro-Bold.ttf")          # phụ đề


def font(path, size):
    return ImageFont.truetype(path, size)

# Phụ đề xem thử: chữ nhỏ, khung dày (lề quanh chữ rộng)
SUB_SIZE, SUB_PAD_X, SUB_PAD_Y, SUB_BASE = 38, 48, 25, 1036    # cỡ chữ, lề ngang, lề dọc, y của đường chân chữ
font_sub = font(FONT_SUB, SUB_SIZE)


# ===================== 4. DÒNG THỜI GIAN + PHỤ ĐỀ =====================
def syllables(text):
    """Đếm âm tiết: tiếng Việt 1 chữ = 1 âm tiết; chữ viết tắt/tiếng Anh tra bảng SYL_FIX."""
    n = 0
    for word in text.split():
        w = word.strip(".,!?:;'\"…()").lower()
        if w and any(ch.isalnum() for ch in w):
            if w == "ai" and "AI" not in word:        # chữ "ai" tiếng Việt (không ai nhớ) – khác với "AI" viết hoa đọc là "ây ai"
                n += 1
            else:
                n += SYL_FIX.get(w, 1)
    return n


def build_timeline(script, voice_name, lead_in, tail, syl=SYL):
    """Từ bảng SCRIPT tính mốc thời gian từng dòng: t0 (bắt đầu), say1 (hết thoại), t1 (hết dòng). Trả về (rows, tổng thời lượng).
    Mỗi dòng có thêm: clip = voice của câu (None nếu chưa có) và at(frac) = thời điểm đọc xong `frac` (0..1) phần lời của câu –
    mọi mốc giữa câu (đổi biểu cảm, đổi dáng tay, hiện prop) đều tính qua at().
    cut(frac) = như at() nhưng nếu gần đó có chỗ ngắt giọng thì dời về CUỐI chỗ ngắt (đúng lúc cụm lời kế tiếp bắt đầu) – dùng cho
    mốc rơi vào đầu 1 cụm lời (vd. "Học cái gì, …"): tốc độ đọc trong câu không đều nên at() có thể lệch cả nửa giây."""
    rows, t = [], lead_in
    for r in script:
        n = syllables(r["text"])
        clip = voice.load_clip(voice_name, r["id"]) if voice_name else None
        if clip:                                      # có voice: quãng thoại = đúng độ dài voice
            dur = r["dur"] if r["dur"] is not None else clip.dur + PAUSE
            assert dur >= clip.dur + T_REST, f"dòng {r['id']}: dur={dur} ngắn hơn voice ({clip.dur:.2f}s) + {T_REST}s"
            say1 = t + clip.dur
            at = lambda frac, t0=t, clip=clip: t0 + clip.time_at(frac)       # bỏ qua các quãng lặng trong câu
            cut = lambda frac, t0=t, clip=clip: t0 + clip.cut_near(frac)     # dời về chỗ ngắt giọng gần đó
        else:                                         # chưa có voice: tạm tính theo số âm tiết
            dur = r["dur"] if r["dur"] is not None else round(n * syl + PAUSE, 2)
            say1 = t + dur - PAUSE
            at = cut = lambda frac, t0=t, span=say1 - t: t0 + frac * span
        rows.append(dict(r, n=n, dur=dur, t0=t, say1=say1, t1=t + dur, clip=clip, at=at, cut=cut))
        t += dur
    return rows, t + tail


def split_subs(text):
    """Cắt 1 câu thoại dài thành các đoạn phụ đề ngắn (<= SUB_MAX ký tự): ngắt ở dấu câu, cụm quá dài thì ngắt theo từ."""
    chunks = []
    for sentence in re.split(r"(?<=[.!?…])\s+", text.strip()):           # không gộp qua dấu kết câu
        cur = ""
        for clause in re.split(r"(?<=[,:;])\s+", sentence):
            pieces, words = [], clause.split()
            if len(clause) <= SUB_MAX:
                pieces = [clause]
            else:                                                          # chia đều thành n phần theo ranh giới từ
                limit = min(SUB_MAX, len(clause) / math.ceil(len(clause) / SUB_MAX) + 2)
                part = ""
                for w in words:
                    if part and len(part) + 1 + len(w) > limit:
                        pieces.append(part); part = w
                    else:
                        part = (part + " " + w).strip()
                pieces.append(part)
            for p in pieces:
                if cur and len(cur) + 1 + len(p) <= SUB_MAX:
                    cur += " " + p
                else:
                    if cur: chunks.append(cur)
                    cur = p
        if cur: chunks.append(cur)
    return chunks


def build_subs(rows):
    """Danh sách phụ đề (bắt đầu, kết thúc, chữ): thời gian mỗi đoạn tỉ lệ với số âm tiết của nó trong quãng thoại của dòng.
    Dòng có voice: ranh giới giữa 2 đoạn tính theo thời gian CÓ TIẾNG rồi dời về chỗ ngắt giọng gần đó (clip.cut_near)."""
    subs = []
    for r in rows:
        chunks = split_subs(r["text"])
        total = sum(syllables(c) for c in chunks)
        t = r["t0"]
        if r["clip"]:
            done = 0                                  # số âm tiết đã đọc xong
            for i, c in enumerate(chunks):
                done += syllables(c)
                end = r["say1"] if i == len(chunks) - 1 else r["t0"] + r["clip"].cut_near(done / total)
                subs.append((t, end, c)); t = end
            continue
        for c in chunks:
            d = (r["say1"] - r["t0"]) * syllables(c) / total
            subs.append((t, t + d, c)); t += d
    return subs


def write_srt(subs, path):
    def ts(t):
        ms = int(round(t * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    with open(path, "w", encoding="utf-8") as f:
        for i, (a, b, text) in enumerate(subs, 1):
            f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{text}\n\n")


def draw_subtitle(f, subs, t):
    """Vẽ tạm phụ đề vào khung hình (chỉ để xem thử; bản đưa vào CapCut dùng file .srt)."""
    for a, b, text in subs:
        if a <= t < b:
            d = ImageDraw.Draw(f)
            tw = d.textlength(text, font=font_sub)
            # Căn chữ vào GIỮA khung theo chiều dọc: tiếng Việt có dấu chồng phía trên (ố, ậ...) cao gần bằng cỡ chữ,
            # còn phía dưới đường chân chữ ít nét hơn → lấy dải từ 10% dưới chân chữ tới 90% cỡ chữ phía trên làm thân chữ.
            top = SUB_BASE - 0.90 * SUB_SIZE - SUB_PAD_Y
            bottom = SUB_BASE + 0.10 * SUB_SIZE + SUB_PAD_Y
            d.rounded_rectangle((W / 2 - tw / 2 - SUB_PAD_X, top, W / 2 + tw / 2 + SUB_PAD_X, bottom), 28, fill=NAVY + (255,))
            d.text((W / 2, SUB_BASE), text, font=font_sub, fill="white", anchor="ms")    # "ms" = căn giữa theo đường chân chữ


# ===================== 5. NỀN (các hàm dựng nền dùng chung) =====================
GRASS_LINE = 5               # độ dày viền mép trên của mỗi dải cỏ vẽ bằng code (px)


def draw_grass(stage, g):
    """Vẽ 1 dải cỏ bằng code: màu phẳng từ mép trên lượn sóng xuống hết khung + viền đậm dọc mép trên.
    Vẽ ở độ phân giải gấp đôi rồi thu nhỏ để đường cong mịn (không răng cưa)."""
    K = 2                                                    # hệ số vẽ to
    y0 = g["y"] - 40                                         # chỉ cần lớp vẽ từ trên mép sóng một chút trở xuống
    layer = Image.new("RGBA", (W * K, (H - y0) * K), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    pts = []
    for x in range(-40, W + 41, 6):
        # sóng chính + 1 sóng phụ nhỏ, chu kỳ lệch → mép cỏ nhấp nhô tự nhiên như vẽ tay, tổng biên độ ~6–10px
        y = g["y"] + g["amp"] * math.sin(2 * math.pi * x / g["period"] + g["phase"]) \
                   + 0.35 * g["amp"] * math.sin(2 * math.pi * x / (g["period"] * 0.43) + 1.7 * g["phase"])
        pts.append((x * K, (y - y0) * K))
    d.polygon(pts + [((W + 40) * K, (H - y0) * K), (-40 * K, (H - y0) * K)], fill=g["color"] + (255,))
    d.line(pts, fill=OUTLINE + (255,), width=GRASS_LINE * K, joint="curve")
    put(stage, layer.resize((W, H - y0), Image.LANCZOS), 0, y0)


def build_stage(stage_list, grass=None, sky=(255, 255, 255)):
    """Dựng 1 lần lớp nền tĩnh trên nền trong suốt, vẽ theo thứ tự XA → GẦN. Các kiểu mục trong stage_list:
      backdrop = ảnh nền cả khung, phóng vừa khít khung hình
      piece    = 1 mảnh: x = tâm ngang, base = y của đáy mảnh; scale = thu phóng đều | height = thu phóng theo chiều cao mong muốn
                 haze = pha bao nhiêu phần màu trời vào mảnh (cảm giác ở xa) | flip = lật ngang
                 rot = xoay (độ, dương = ngược chiều kim đồng hồ) – khi có rot thì đặt theo TÂM mảnh: cx, cy
      grass    = vẽ 1 dải cỏ bằng code (tên trong bảng `grass`)"""
    stage = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for e in stage_list:
        if "grass" in e:
            draw_grass(stage, grass[e["grass"]])
            continue
        if "backdrop" in e:        # ảnh nền cả khung: phóng vừa khít khung hình
            stage.alpha_composite(load(e["backdrop"]).resize((W, H), Image.LANCZOS))
            continue
        im = load(e["piece"])
        s = e["height"] / im.height if "height" in e else e["scale"]
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        if e.get("flip"):
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        if e.get("haze"):          # pha màu trời vào RGB (không blur), giữ nguyên alpha
            sk = Image.new("RGBA", im.size, tuple(sky) + (255,))
            hazed = Image.blend(im, sk, e["haze"]); hazed.putalpha(im.getchannel("A")); im = hazed
        if "rot" in e:             # xoay quanh tâm rồi đặt theo tâm (cx, cy); mảnh được phép tràn ra ngoài khung
            im = im.rotate(e["rot"], resample=Image.BICUBIC, expand=True)
            put(stage, im, e["cx"] - im.width / 2, e["cy"] - im.height / 2)
        else:
            put(stage, im, e["x"] - im.width / 2, e["base"] - im.height)
    return stage


def build_clouds(clouds):
    out = []
    for c in clouds:
        im = load(c["piece"])
        out.append(dict(c, im=im.resize((round(im.width * c["scale"]), round(im.height * c["scale"])), Image.LANCZOS)))
    return out


def draw_clouds(frame, clouds, t):
    """Mây bay sang phải và nhấp nhô nhẹ; dịch theo phần lẻ pixel (nội suy) để chuyển động mượt, không giật từng px;
    bay hết khung thì vòng lại từ mép trái."""
    for c in clouds:
        im = c["im"]
        x = (c["x"] + c["v"] * t + im.width) % (W + im.width) - im.width
        y = c["y"] + c["bob"] * math.sin(2 * math.pi * t / c["period"])
        xi, yi = math.floor(x), math.floor(y)
        fx, fy = x - xi, y - yi
        im = im.transform((im.width + 1, im.height + 1), Image.AFFINE, (1, 0, -fx, 0, 1, -fy), resample=Image.BILINEAR)
        put(frame, im, xi, yi)


# ===================== 6. HIỆU ỨNG / ĐỒ VẬT (PROP) =====================
def build_props(props, char, char_x, feet_y):
    """Chuẩn bị ảnh + vị trí cho từng mục trong PROPS (đổi đơn vị "chiều cao đầu" ra pixel).
    Mục có `piece` = mảnh trong parts/ đặt theo nhân vật; mục có `make` = hàm tự dựng ảnh (vd. thẻ chữ) đặt tại `pos`."""
    hh = 404 * 1.056 * char.k                         # chiều cao đầu trên khung hình
    head_top = feet_y - char.height
    out = {}
    for name, p in props.items():
        if "piece" in p:
            im = load(p["piece"]); s = p["h"] * hh / im.height
            im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
            pos = (char_x + p["dx"] * hh, head_top + p["dy"] * hh)
        else:                                         # ảnh do hàm make() dựng (thẻ chữ)
            im = p["make"]()
            k = p.get("scale", 1.0)
            im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
            pos = p["pos"]
        out[name] = dict(p, im=im, pos=pos, fall_px=p.get("fall", 0) * hh, dx_px=p.get("dx", 0) * hh)
    return out


def prop_windows(rows, props):
    """Khoảng thời gian hiện của từng prop: [tên, bật, tắt]. Hai dòng liền nhau cùng prop → gộp thành 1 khoảng."""
    wins, prev = [], {}                               # prev: tên prop → khoảng đang mở ở dòng ngay trước
    for r in rows:
        items = r["prop"] if isinstance(r["prop"], list) else ([r["prop"]] if r["prop"] else [])
        cur = {}
        for it in items:
            name, frac = it if isinstance(it, tuple) else (it, 0.0)
            t_on = r["at"](frac)
            life = props[name].get("life")
            t_off = t_on + life if life else r["t1"] - T_REST     # không ghi life → biến mất lúc nhân vật về neutral cuối dòng
            if name in prev and not life:
                prev[name][2] = t_off; cur[name] = prev[name]     # dòng trước cũng có → kéo dài, không pop lại
            else:
                w = [name, t_on, t_off]; wins.append(w); cur[name] = w
        prev = cur
    return wins


def draw_prop(frame, p, t, t_on, t_off):
    """Vẽ 1 prop tại thời điểm t theo kiểu chuyển động của nó (pop / wobble / twinkle / fall)."""
    age = t - t_on
    if age < 0 or t > t_off + 0.2:
        return
    im, (x, y), anim = p["im"], p["pos"], p["anim"]
    s, alpha, angle = pop(t, t_on) * (1 - ease((t - t_off) / 0.15)), 1.0, 0.0     # pop lúc hiện, thu nhỏ nhanh lúc tắt
    if anim == "wobble":
        angle = 3 * math.sin(2 * math.pi * age / 1.1)                             # lắc nhẹ ±3°
    elif anim == "twinkle":
        s *= 1 + 0.08 * math.sin(2 * math.pi * age / 0.55)                        # nhấp nháy to nhỏ
    elif anim == "fall":
        life = t_off - t_on
        s = pop(t, t_on, 0.25)                                                    # không thu nhỏ lúc tắt mà mờ dần
        y += p["fall_px"] * (age / life)
        alpha = 1 - ease((age - (life - 0.35)) / 0.35)
    if s <= 0.01 or alpha <= 0.01:
        return
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    put(frame, im, x - im.width / 2, y - im.height / 2)
    if p.get("mirror"):                               # bản lật ngang ở phía bên kia nhân vật
        mx = x - 2 * p["dx_px"]
        put(frame, im.transpose(Image.FLIP_LEFT_RIGHT), mx - im.width / 2, y - im.height / 2)


# ===================== 6b. THẺ CHỮ VẼ BẰNG CODE + MẶT BẢNG =====================
def mix(c, k):
    """Pha màu c với trắng: k = 0 → trắng, k = 1 → nguyên màu."""
    return tuple(int(255 + (v - 255) * k) for v in c)


def make_card(lines, w, h, fill, ink, size, shadow=5):
    """Thẻ chữ kiểu sticker vẽ bằng code: nền bo tròn + viền đậm + bóng đổ phẳng, chữ căn giữa (0–3 dòng).
    Vẽ ở độ phân giải gấp đôi rồi thu nhỏ cho mép mịn."""
    K = 2
    im = Image.new("RGBA", ((w + shadow) * K, (h + shadow) * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((shadow * K, shadow * K, (w + shadow) * K - 1, (h + shadow) * K - 1), 18 * K, fill=NAVY + (255,))     # bóng
    d.rounded_rectangle((0, 0, w * K - 1, h * K - 1), 18 * K, fill=tuple(fill) + (255,), outline=OUTLINE + (255,), width=5 * K)
    while lines and max(font(FONT_CARD, size).getlength(x) for x in lines) > w - 26:      # chữ dài quá → thu nhỏ dần cho vừa thẻ
        size -= 1
    f = font(FONT_CARD, size * K); step = size * 1.22 * K
    y = h * K / 2 - step * (len(lines) - 1) / 2
    for s in lines:
        d.text((w * K / 2, y), s, font=f, fill=tuple(ink) + (255,), anchor="mm"); y += step
    return im.resize((w + shadow, h + shadow), Image.LANCZOS)


def paste(f, im, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    """Dán ảnh sao cho TÂM nằm tại (cx, cy), có thu phóng / xoay / làm mờ."""
    if scale <= 0.02 or alpha <= 0.02:
        return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    put(f, im, cx - im.width / 2, cy - im.height / 2)


def bump(u, dur=0.30, amount=0.14):
    """Nảy to lên rồi về cỡ cũ trong `dur` giây (u = giây kể từ lúc bắt đầu)."""
    return 1 + amount * math.sin(math.pi * u / dur) if 0 <= u < dur else 1.0


def wrap(text, fnt, max_w, balance=False):
    """Ngắt 1 câu thành nhiều dòng sao cho mỗi dòng không rộng quá max_w (đo bằng font thật).
    balance = True: giữ nguyên SỐ dòng nhưng thu hẹp bề ngang tới mức nhỏ nhất còn ngắt được ngần ấy dòng → các dòng dài gần bằng nhau,
    không còn cảnh dòng cuối lẻ loi 1 chữ."""
    def greedy(w):
        lines, cur = [], ""
        for word in text.split():
            if cur and fnt.getlength(cur + " " + word) > w:
                lines.append(cur); cur = word
            else:
                cur = (cur + " " + word).strip()
        return lines + [cur] if cur else lines
    lines = greedy(max_w)
    if balance and len(lines) > 1:
        lo, hi = max(fnt.getlength(w) for w in text.split()), max_w
        while hi - lo > 4:                                           # tìm nhị phân bề ngang nhỏ nhất vẫn cho đúng số dòng đó
            mid = (lo + hi) / 2
            if len(greedy(mid)) <= len(lines): hi = mid
            else: lo = mid
        lines = greedy(hi)
    return lines


def find_board(bg, margin_x, margin_y):
    """Dò MẶT TRẮNG (bảng, màn hình TV, màn chiếu) trên ảnh nền dạng mảng RGB: lấy cụm điểm trắng lớn nhất, bỏ các hàng chưa trắng
    gần hết (vd. hàng bút lông dưới đáy bảng), rồi chừa lề → (trái, trên, phải, dưới) = vùng đặt nội dung."""
    white = (bg.min(axis=2) > 243).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(white)
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); bx, by, bw, bh = (int(v) for v in st[i][:4])
    clean = np.where(white[by:by + bh, bx:bx + bw].mean(axis=1) > 0.985)[0]
    return (bx + margin_x, by + int(clean.min()) + margin_y, bx + bw - margin_x, by + int(clean.max()) - margin_y)


# ===================== 7. NHÂN VẬT THEO THỜI GIAN =====================
def head_of(row, t):
    """Biểu cảm của dòng tại thời điểm t (hỗ trợ đổi biểu cảm giữa câu)."""
    if isinstance(row["head"], str):
        return row["head"]
    name = row["head"][0][0]
    for n, start in row["head"]:
        if t >= row["at"](start): name = n
    return name


def arm_of(row, t):
    """Dáng tay của dòng tại thời điểm t, kèm mốc bắt đầu/kết thúc của đoạn dáng đó (hỗ trợ đổi dáng giữa câu)."""
    if isinstance(row["arm"], str):
        return row["arm"], row["t0"], row["t1"], True
    segs = [(name, row["at"](frac)) for name, frac in row["arm"]]
    for i, (name, start) in enumerate(segs):
        is_last = i == len(segs) - 1
        end = row["t1"] if is_last else segs[i + 1][1]
        if t < end or is_last:
            return name, start, end, is_last


def character_state(rows, t, poses=POSES, head_tilt=HEAD_TILT):
    """Tại thời điểm t nhân vật đang thế nào: đầu, độ nghiêng, 2 nhóm tay (sau/trước đầu), độ nhảy."""
    row = next((r for r in rows if r["t0"] <= t < r["t1"]), None)
    last = rows[-1]
    if row is None and t >= last["t1"]:
        row = last                                    # sau câu cuối: giữ nguyên dáng cuối
    if row is None:                                   # trước câu đầu: đứng yên
        pose, k, head, speaking, u, v = "hang", 0.0, "neutral", False, 0.0, 0.0
    else:
        u = t - row["t0"]                             # thời gian tính từ đầu dòng
        pose, seg0, seg1, last_seg = arm_of(row, t)
        v = t - seg0                                  # thời gian tính từ lúc bắt đầu dáng tay hiện tại
        k = ease(v / T_IN)                            # 0→1: đưa tay vào dáng
        if not (row is last and last_seg) and t >= seg1 - T_REST:
            k = min(k, 1 - ease((t - (seg1 - T_REST)) / T_DOWN))    # hết đoạn dáng: hạ tay xuống rồi mới sang dáng sau
        resting = row is not last and t >= row["t1"] - T_REST       # cuối dòng: mặt cũng về neutral
        head = "neutral" if resting else head_of(row, t)
        speaking = row["t0"] <= t < row["say1"]
    if k <= 0:
        pose = "hang"
    sway = 4 * math.sin(2 * math.pi * t / 1.8)        # tay buông đung đưa theo nhịp thở
    rest = {a["sh"]: a for a in poses["hang"]["arms"]}             # dáng buông của từng vai (để tay trở về đúng dáng buông của CẢNH)
    back, front = [], []
    for a in poses[pose]["arms"]:
        target = a["ang"](t, row) if callable(a.get("ang")) else a.get("ang", 0)
        base = rest[a["sh"]].get("ang", 0) if a["piece"] == rest[a["sh"]]["piece"] else 0     # cùng mảnh với tay buông → xoay từ góc buông
        ang = base + (target - base) * k + a.get("wig", 0) * math.sin(a.get("spd", 0) * t) * k
        if a["piece"].endswith("_hang"):
            ang += -sway if a["sh"] == "L" else sway
        (front if a.get("front") else back).append((a["piece"], a["sh"], ang))
    jump = poses[pose].get("jump", 0)
    lift = jump * math.sin(math.pi * (v - 0.15) / 0.5) if jump and 0.15 <= v < 0.65 else 0.0
    tilt = head_tilt.get(head, 0) * (k if head != "neutral" else 1) + 2 * math.sin(2 * math.pi * t / 2.3)
    clip = row["clip"] if row else None
    if clip:      # có voice: chỉ nhép khi ĐANG CÓ TIẾNG; mỗi cụm tiếng bắt đầu bằng miệng mở, chỗ ngắt nghỉ thì khép miệng
        span = clip.span_at(u)                        # u = thời gian tính từ đầu câu; span = cụm tiếng đang phát (None = đang lặng)
        opened = False
        if span:
            beat = span[0] + int((u - span[0]) / MOUTH_STEP) * MOUTH_STEP     # lúc bắt đầu nhịp hiện tại
            # nhịp cuối của cụm tiếng mà còn chưa tới 0.1s thì không mở nữa (tránh miệng chớp đúng 1 khung hình)
            opened = talking(u - span[0], MOUTH_STEP) and min(span[1], beat + MOUTH_STEP) - beat >= 0.10
    else:         # chưa có voice: nhép theo nhịp suốt quãng thoại
        opened = speaking and talking(u, MOUTH_STEP)
    mouth = "_talk" if opened else ""
    return dict(head=head + mouth, tilt=tilt, back=back, front=front, lift=lift)


# ===================== 8. CHUYỂN CẢNH: NHẢY LÊN / ĐÁP ĐẤT =====================
# Ý tưởng: cuối cảnh nhân vật nhún lấy đà rồi nhảy vọt lên khỏi khung, máy quay lia LÊN theo (cảnh trôi xuống, nhoè theo chiều dọc)
# cho tới khi cả khung chỉ còn màu TRANSIT + vệt tốc độ. Cảnh sau bắt đầu đúng từ khung đó: máy quay HẠ XUỐNG (cảnh mới trồi lên từ
# mép dưới vào khung), nhân vật rơi từ trên xuống, đáp đất → người bẹp xuống rồi bật lại, bụi toé 2 bên, khung hình rung + giật zoom nhẹ.
# Cả hai nửa ghép lại thành 1 quỹ đạo: nhảy lên trời rồi rơi xuống chỗ mới.
# Vì khung cuối của cảnh trước và khung đầu của cảnh sau giống nhau nên trong CapCut chỉ cần ĐẶT 2 CLIP SÁT NHAU, không cần hiệu ứng.
TRANSIT = (190, 237, 245)        # màu "khoảng không" giữa 2 cảnh (xanh trời của INTRO)
EXIT_CROUCH, EXIT_FLY = 0.22, 0.42            # nhảy đi: nhún lấy đà → bay lên + máy quay lia theo
ENTER_PAN, ENTER_FALL, ENTER_LAND = 0.36, 0.26, 0.56    # tới nơi: máy quay lia tới | nhân vật bắt đầu rơi lúc | chạm đất lúc
ENTER_DUR = 1.00                 # sau chừng này giây kể từ đầu cảnh thì mới bắt đầu câu thoại đầu tiên
PAN = H * 1.06                   # quãng lia của máy quay (hơn 1 khung hình một chút → cảnh ra hẳn khỏi khung)
_rng = np.random.RandomState(7)
STREAKS = [(int(_rng.uniform(0, W)), int(_rng.uniform(0, 2 * H)), int(_rng.uniform(160, 460)), int(_rng.uniform(5, 15)))
           for _ in range(60)]   # vệt tốc độ: (x, y gốc, dài, dày) – cố định để 2 cảnh nối nhau liền mạch


# --- Kiểu thứ 2: QUẸT TAY đổi nền (dùng giữa các ngành trong cùng 1 hội). Nhân vật ĐỨNG YÊN tại chỗ, giơ tay phải lấy đà rồi quẹt
# một vòng qua đầu từ phải sang trái; nền cũ (cùng mọi thứ trên bảng) trượt ngang ra bên trái theo tay, nền của cảnh sau trượt vào
# từ bên phải. Giữa chừng nhân vật loé trắng 1 nhịp rồi hiện ra với bộ phụ kiện của cảnh sau. Cảnh trước tự vẽ luôn nền + nhân vật
# của cảnh sau (thuộc tính NEXT) nên khung cuối của nó trùng khung đầu của cảnh sau → trong CapCut vẫn chỉ cần nối sát 2 clip.
SWIPE_WIND, SWIPE_GO = 0.26, 0.46            # cảnh trước: giơ tay lấy đà | quẹt (nền trượt)
SWIPE_SETTLE, SWIPE_LEAD = 0.36, 0.60        # cảnh sau: tay hạ xuống | bắt đầu câu thoại đầu tiên
SWIPE_DIP, SWIPE_DIP_ANG = 0.12, -14         # lấy đà: trong 0.12s đầu tay phải đưa NGƯỢC ra sau 14° (và người hơi nhún) rồi mới vung


def swipe_pose(tau, rest_to=0):
    """Tay phải + thân người trong cả cú QUẸT, tau = giây kể từ lúc bắt đầu (t_exit của cảnh trước; ở cảnh sau tau = WIND + GO + t).
    Trả về (góc tay, co giãn chiều cao sy). Góc: 0 = buông, 90 = dang ngang, 180 = thẳng lên, 270 = vắt ngang trước mặt, 360 = buông lại.
    Cả cú vung là MỘT đường cong liền: lấy đà ngược ra sau → tăng tốc vung vòng qua đầu → chậm dần tới lúc buông hẳn ở cảnh sau, vận tốc
    không bị ngắt ở chỗ nối 2 clip. (Bản đầu chia 3 khúc ease riêng: giơ lên 105° – dừng – quẹt tới 255° – dừng chờ hết clip – hạ xuống;
    mỗi chỗ dừng là một lần khựng, người dùng bảo "tối ưu khúc xoay tay cho mượt".)
    rest_to = góc nghỉ của tay phải ở cảnh SAU (0 = buông thẳng). Cảnh ra bằng quẹt tay thì tay phải phải nghỉ ở góc 0."""
    if tau < SWIPE_DIP:
        ang = SWIPE_DIP_ANG * math.sin(math.pi / 2 * tau / SWIPE_DIP)              # đưa ngược ra sau, chậm dần tới điểm lấy đà
    else:
        x = min((tau - SWIPE_DIP) / (SWIPE_WIND + SWIPE_GO + SWIPE_SETTLE - SWIPE_DIP), 1.0)
        g = x ** 1.6 / (x ** 1.6 + (1 - x) ** 3) if x < 1 else 1.0                 # chữ S lệch: tăng tốc nhanh, giảm tốc dài (vận tốc = 0 ở 2 đầu)
        ang = SWIPE_DIP_ANG + (360 + rest_to - SWIPE_DIP_ANG) * g
    # thân người "ăn theo" cánh tay: nhún xuống lúc lấy đà, vươn dài nhất lúc tay lên tới đỉnh, rồi trở về bình thường
    sy = 1 + 0.04 * ang / abs(SWIPE_DIP_ANG) if ang < 0 else 1 + 0.045 * math.sin(math.pi * min(ang, 360) / 360)
    return ang, sy


def squash_curve(u):
    """Co giãn chiều cao sau khi chạm đất (u = giây kể từ lúc chạm): bẹp xuống 0.72 → bật lên 1.07 → về 1."""
    if u < 0.07:  return 1.16 + (0.72 - 1.16) * (u / 0.07)          # đang giãn dài lúc rơi → bẹp rất nhanh
    if u < 0.22:  return 0.72 + (1.07 - 0.72) * ease((u - 0.07) / 0.15)
    if u < 0.38:  return 1.07 + (1.00 - 1.07) * ease((u - 0.22) / 0.16)
    return 1.0


def draw_streaks(arr, travel, strength):
    """Vẽ các vệt tốc độ trắng chạy dọc khung hình. travel = quãng máy quay đã lia (px) → vệt trôi xuống theo; strength 0..1 = độ rõ."""
    if strength <= 0.02:
        return arr
    over = arr.copy()
    for x, y0, length, thick in STREAKS:
        y = (y0 + travel * 1.6) % (2 * H) - H * 0.5
        cv2.line(over, (x, int(y)), (x, int(y + length)), (255, 255, 255), thick, cv2.LINE_AA)
    return cv2.addWeighted(over, 0.95 * strength, arr, 1 - 0.95 * strength, 0)


# ===================== 8b. HIỆU ỨNG TIẾNG =====================
# tên → file = sfx/<file>.wav | gain = độ to (so với mức chuẩn của file; voice ở mức ~1) | hit = giây từ đầu file tới "cú đánh" của tiếng.
# Khi cảnh gọi self.sound(t, tên) thì cú đánh rơi đúng thời điểm t trên hình (tiếng bắt đầu sớm hơn `hit` giây).
# Nguồn và giấy phép của các file: sfx/NGUON.txt. Muốn đổi tiếng: chép file khác đè lên (cùng tên) rồi sửa `hit` cho khớp.
SFX = {
    "whoosh":  dict(file="whoosh",  gain=0.50, hit=0.72),      # tiếng vút: to dần rồi dứt ở 0.72s → dùng cho nhảy vọt lên, thẻ gom lại
    "thud":    dict(file="thud",    gain=0.95, hit=0.15),      # "đùng" lúc đáp đất
    "pop":     dict(file="pop",     gain=0.38, hit=0.04),      # thẻ nhỏ bật ra
    "pop_big": dict(file="pop_big", gain=0.55, hit=0.04),      # nhãn / thẻ lớn bật ra
    "ting":    dict(file="ting",    gain=0.50, hit=0.04),      # bóng đèn ý tưởng
    "boing":   dict(file="boing",   gain=0.50, hit=0.10),      # dấu ?! ngạc nhiên
    "sparkle": dict(file="sparkle", gain=0.40, hit=0.05),      # sao lấp lánh
    "shutter": dict(file="shutter", gain=0.60, hit=0.14),      # "tách" máy ảnh chụp (đèn flash ở cảnh Truyền thông đa phương tiện)
    "vroom":   dict(file="vroom",   gain=0.55, hit=0.68),      # xe máy vụt ngang qua (shipper ở cảnh Thương mại điện tử)
    "alarm":   dict(file="alarm",   gain=0.42, hit=0.04),      # 1 tiếng còi báo động ngắn 0.5s (đèn báo động ở cảnh An toàn thông tin)
    "scuttle": dict(file="scuttle", gain=0.40, hit=1.58),      # tiếng côn trùng chạy lạch cạch dài 1.6s; hit = lúc DỨT tiếng (con bọ bị bắt)
    "sweep":   dict(file="sweep",   gain=0.55, hit=0.10),      # 4 nhát chổi quét trong 2.4s; hit = nhát đầu (cảnh Khoa học dữ liệu)
    "fall":    dict(file="fall",    gain=0.32, hit=0.07),      # tiếng huýt "rơi tự do" kiểu hoạt hình ~1.5s; hit = lúc bắt đầu rơi (thùng dữ liệu)
}


# ===================== 9. KHUNG CẢNH DÙNG CHUNG =====================
class SceneBase:
    """Một cảnh. Class con khai báo các hằng dưới đây + viết hàm background(t) (và nếu cần: setup(), draw_back(), draw_front())."""
    NAME = "scene"               # tên file xuất: output/clips/<NAME>.mp4 (đánh số theo thứ tự trong video: 01_intro … 16_ket)
    VOICE = None                 # tên cảnh trong voice/ (voice/<VOICE>_01.wav ...). None = không dùng voice
    SCRIPT = []                  # bảng kịch bản (xem scenes/intro.py)
    BURN_SUB = True              # True = vẽ tạm phụ đề vào video để xem thử; False = video sạch (phụ đề lấy từ .srt trong CapCut)
    SYL = SYL                    # giây mỗi âm tiết cho câu CHƯA có voice
    LEAD_IN, TAIL = 0.5, 0.5     # đứng yên trước câu đầu / giữ dáng cuối sau câu cuối
    ENTER, EXIT = None, None     # chuyển cảnh: ENTER = "land" (rơi xuống đáp đất) | "swipe" (tay đang hạ sau cú quẹt của cảnh trước)
                                 #              EXIT  = "jump" (nhảy vọt lên) | "swipe" (quẹt tay, nền trượt sang cảnh NEXT)
    NEXT = None                  # class của cảnh kế tiếp – bắt buộc khi EXIT = "swipe" (cần nền + nhân vật của cảnh đó)
    SWIPE_ARM = "armR_open"      # mảnh tay phải dùng để quẹt (cảnh mà tay phải đang cầm đồ thì quẹt bằng chính tay cầm đồ đó)
    SWIPE_REST = 0               # góc nghỉ của tay phải ở cảnh này: vào cảnh kiểu quẹt thì tay hạ về góc này (0 = buông thẳng)
    HEAD_WEAR, BODY_WEAR = (), ()    # phụ kiện đeo trên đầu / trên thân (xem rig.overlay)
    CHAR_SCALE, CHAR_X, FEET_Y = 0.87, 600, 955
    STICKER_PX = 13              # kernel viền trắng (demo dùng 15 cho nhân vật cỡ scale 1.0)
    GLASSES = None               # đeo kính: dict(piece=..., w=..., y=...) (xem rig.Character)
    POSES, HEAD_TILT = POSES, HEAD_TILT
    PROPS = {}

    def __init__(self, light=False):
        """light = True: dựng bản "nhẹ" chỉ để cảnh TRƯỚC mượn nền + nhân vật (không dựng tiếp cảnh sau của chính nó)."""
        lead = {"land": max(self.LEAD_IN, ENTER_DUR), "swipe": max(self.LEAD_IN, SWIPE_LEAD)}.get(self.ENTER, self.LEAD_IN)
        self.rows, total = build_timeline(self.SCRIPT, self.VOICE, lead, self.TAIL, self.SYL)
        self.t_exit = total if self.EXIT else None                    # lúc bắt đầu ra cảnh (nhún để nhảy / giơ tay để quẹt)
        self.total = total + {"jump": EXIT_CROUCH + EXIT_FLY, "swipe": SWIPE_WIND + SWIPE_GO}.get(self.EXIT, 0)
        self.subs = build_subs(self.rows)
        self.props = prop_windows(self.rows, self.PROPS)
        self.char = Character(self.CHAR_SCALE, glasses=self.GLASSES, head_wear=self.HEAD_WEAR, body_wear=self.BODY_WEAR)
        self.sounds = []                                              # hiệu ứng tiếng của cảnh: (thời điểm cú đánh, tên, rate, hệ số to)
        self.setup()
        for name, t_on, t_off in self.props:                          # prop nào khai báo `sfx` thì kêu đúng lúc nó hiện ra
            if self.PROPS[name].get("sfx"):
                self.sound(t_on + 0.05, self.PROPS[name]["sfx"])
        if self.ENTER == "land":
            self.sound(ENTER_LAND, "thud")                            # "đùng" đúng lúc chân chạm đất
        if self.EXIT == "jump":
            self.sound(self.t_exit + EXIT_CROUCH + EXIT_FLY - 0.03, "whoosh")    # tiếng vút to dần, dứt đúng khung cuối của cảnh
        self.next = None
        if self.EXIT == "swipe" and not light:
            self.next = self.NEXT(light=True)                         # cảnh kế tiếp: mượn nền (lúc t = 0) + nhân vật đã thay đồ
            self.next_back = self.next.background(0.0); self.next.draw_back(self.next_back, 0.0)
            self.sound(self.t_exit + SWIPE_WIND + 0.62 * SWIPE_GO, "whoosh", gain=0.9)     # tiếng vút theo cú quẹt
            self.sound(self.t_exit + SWIPE_WIND + 0.50 * SWIPE_GO, "pop_big", rate=1.25)   # "póc" lúc thay đồ
        self.prop_def = build_props(self.PROPS, self.char, self.CHAR_X, self.FEET_Y)
        # Bóng dưới chân = màu nền ngay chỗ nhân vật đứng (trung vị 1 ô nhỏ quanh chân) làm đậm đi 14%
        X, Y = self.CHAR_X, self.FEET_Y
        patch = np.array(self.background(0.0).crop((X - 120, Y - 30, X + 120, Y + 10)))[:, :, :3].reshape(-1, 3)
        self.shadow = tuple(int(v * 0.86) for v in np.median(patch, axis=0))
        # Nhân vật vẽ trên 1 lớp nhỏ quanh chỗ đứng (nhanh hơn dilate cả khung 1920x1080); đủ chỗ cho tay giơ và cú nhảy
        ch = self.char.height
        self.box = (int(X - 0.8 * ch), int(Y - 1.4 * ch), int(1.6 * ch), int(1.45 * ch))
        self.puff = load("fx_puff"); self.spark = load("fx_sparkles")

    def sound(self, t, name, rate=1.0, gain=1.0):
        """Đặt 1 hiệu ứng tiếng (tên trong bảng SFX) sao cho cú đánh của nó rơi đúng thời điểm t. rate = cao độ, gain = hệ số to thêm."""
        self.sounds.append((t, name, rate, gain))

    # ---- các hàm class con viết lại
    def setup(self):
        """Chuẩn bị riêng của cảnh (dựng nền tĩnh, thêm mảnh tay...). Chạy 1 lần, sau khi đã có self.rows và self.char."""

    def background(self, t):
        """Trả về ảnh nền RGBA kín khung tại thời điểm t."""
        return Image.new("RGBA", (W, H), (255, 255, 255, 255))

    def character(self, t):
        """Nhân vật (bộ phụ kiện) dùng tại thời điểm t. Cảnh đổi phụ kiện giữa chừng thì viết lại hàm này."""
        return self.char

    def poses_at(self, t):
        """Bảng dáng tay dùng tại thời điểm t (mặc định luôn là self.POSES). Cảnh đổi đồ cầm tay giữa chừng thì viết lại hàm này."""
        return self.POSES

    def draw_held(self, layer, ch, st, t):
        """Vẽ thêm lên LỚP NHÂN VẬT (trước khi tô viền sticker) những thứ đi theo tay nhân vật, vd. lồng đèn treo ở đầu que.
        ch = nhân vật vừa vẽ (ch.last_shoulder = vị trí 2 vai trên lớp), st = trạng thái (danh sách tay và góc)."""

    def draw_back(self, f, t):
        """Vẽ thêm những thứ nằm SAU nhân vật (vd. thẻ trên bảng)."""

    def draw_front(self, f, t):
        """Vẽ những thứ nằm TRÊN nhân vật. Mặc định: các prop khai báo trong SCRIPT."""
        for name, t_on, t_off in self.props:
            draw_prop(f, self.prop_def[name], t, t_on, t_off)

    # ---- chuyển cảnh
    def motion(self, t):
        """Chuyển động của nhân vật + máy quay do chuyển cảnh tại thời điểm t. Trả về dict:
        dy = nhân vật lệch dọc (px, âm = lên cao) | sy = co giãn chiều cao (1 = bình thường) | cam = cảnh trôi dọc (px, dương = trôi xuống)
        blur = độ nhoè dọc (px) | streak = độ rõ vệt tốc độ 0..1 | travel = quãng máy quay đã lia | land/launch = giây kể từ lúc chạm đất / bật nhảy"""
        m = dict(dy=0.0, sy=1.0, cam=0.0, blur=0, streak=0.0, travel=0.0, land=None, launch=None,
                 slide=0.0, blur_x=0, arm=None, look=False, flash=False, spark=None)
        # Kiểu QUẸT: slide = nền đã trượt bao nhiêu phần (0..1) | blur_x = nhoè ngang | arm = góc tay phải đang quẹt
        #            look = True khi đã đổi sang nhân vật của cảnh sau | flash = đang loé trắng | spark = giây kể từ lúc thay đồ
        if self.EXIT == "swipe" and self.next and t >= self.t_exit:
            u = t - self.t_exit
            m["arm"], m["sy"] = swipe_pose(u, self.next.SWIPE_REST)                # tay vung liền 1 mạch (xem swipe_pose)
            if u >= SWIPE_WIND:                                                    # nền bắt đầu trượt khi tay đã vung lên
                v = min((u - SWIPE_WIND) / SWIPE_GO, 1.0)
                m["slide"] = ease(v)                                               # nền trượt: chậm → nhanh → chậm
                m["blur_x"] = int(6 * v * (1 - v) * W / SWIPE_GO / FPS * 0.8)      # nhoè ngang ~ quãng trượt trong 1 khung hình
                m["look"] = v >= 0.5
                m["flash"] = abs(v - 0.5) < 0.085
                m["spark"] = (v - 0.5) * SWIPE_GO if v >= 0.5 else None
        if self.ENTER == "swipe" and t < SWIPE_SETTLE + 0.3:
            if t < SWIPE_SETTLE:
                m["arm"], m["sy"] = swipe_pose(SWIPE_WIND + SWIPE_GO + t, self.SWIPE_REST)                           # tay hạ nốt vòng quẹt
            m["spark"] = 0.5 * SWIPE_GO + t
        if self.ENTER == "land" and t < ENTER_DUR + 0.2:
            p = min(t / ENTER_PAN, 1.0)
            m["cam"] = PAN * (1 - p) ** 2                               # máy quay hạ xuống tới nơi: cảnh trồi lên từ mép dưới, nhanh rồi chậm dần
            m["blur"] = int(2 * PAN * (1 - p) / ENTER_PAN / FPS * 0.9)  # nhoè ~ quãng trôi trong 1 khung hình
            m["streak"] = (1 - p) ** 1.5
            m["travel"] = PAN * (1 - p) ** 2                            # vệt tốc độ chạy ngược lên (đang rơi xuống)
            if t < ENTER_FALL:
                m["dy"] = -3000.0                                       # chưa xuất hiện
            elif t < ENTER_LAND:
                q = (t - ENTER_FALL) / (ENTER_LAND - ENTER_FALL)
                m["dy"] = -(self.FEET_Y + 80) * (1 - q * q)             # rơi nhanh dần
                m["sy"] = 1.16                                          # đang rơi: người giãn dài ra
            else:
                m["land"] = t - ENTER_LAND
                m["sy"] = squash_curve(m["land"])
        if self.EXIT == "jump" and t >= self.t_exit:
            u = t - self.t_exit
            if u < EXIT_CROUCH:                                         # nhún xuống lấy đà
                m["sy"] = 1 - 0.22 * ease(u / EXIT_CROUCH)
            else:
                v = u - EXIT_CROUCH; m["launch"] = v
                m["sy"] = 0.78 + (1.24 - 0.78) * min(v / 0.06, 1.0)     # bật lên: người giãn dài
                m["dy"] = -(3400 * v + 2600 * v * v)                    # vọt lên rất nhanh
                p = min(max((v - 0.05) / (EXIT_FLY - 0.05), 0.0), 1.0)
                m["cam"] = PAN * p * p                                  # máy quay lia theo: chậm rồi nhanh dần
                m["blur"] = int(2 * PAN * p / (EXIT_FLY - 0.05) / FPS * 0.9)
                m["streak"] = p ** 1.5
                m["travel"] = PAN * p * p
        return m

    def draw_dust(self, f, age, grow=1.0):
        """Bụi toé ra 2 bên chân: 2 cụm fx_puff (1 cụm lật ngang) to dần, trôi ra xa và mờ đi trong 0.5s."""
        if age is None or not 0 <= age < 0.5:
            return
        k = age / 0.5
        s = (0.48 + 0.70 * ease(k * 1.6)) * grow * self.char.height / 704
        im = self.puff.resize((max(1, int(self.puff.width * s)), max(1, int(self.puff.height * s))), Image.BICUBIC)
        alpha = 1 - ease((k - 0.35) / 0.65)
        if alpha < 1:
            im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
        dx = self.char.height * (0.16 + 0.24 * ease(k * 1.4))
        y = self.FEET_Y - im.height * 0.80 - 30 * ease(k)
        put(f, im, self.CHAR_X + dx - im.width * 0.35, y)                                     # cụm bên phải (đuôi vệt hướng vào trong)
        put(f, im.transpose(Image.FLIP_LEFT_RIGHT), self.CHAR_X - dx - im.width * 0.65, y)    # cụm bên trái

    def draw_sparkle(self, f, age):
        """Sao lấp lánh 2 bên người trong 0.45s sau khi thay đồ (age = giây kể từ lúc thay)."""
        if age is None or not 0 <= age < 0.45:
            return
        hh = 404 * 1.056 * self.char.k                              # chiều cao đầu
        s = (0.42 * hh / self.spark.height) * pop(age, 0.0, 0.25) * (1 - ease((age - 0.30) / 0.15))
        if s <= 0.02:
            return
        im = self.spark.resize((max(1, int(self.spark.width * s)), max(1, int(self.spark.height * s))), Image.BICUBIC)
        y = self.FEET_Y - self.char.height * 0.62
        put(f, im, self.CHAR_X + hh * 0.80 - im.width / 2, y - im.height / 2)
        put(f, im.transpose(Image.FLIP_LEFT_RIGHT), self.CHAR_X - hh * 0.80 - im.width / 2, y + hh * 0.35 - im.height / 2)

    # ---- vẽ 1 khung hình
    def frame(self, t):
        m = self.motion(t)
        f = self.background(t)
        self.draw_back(f, t)
        if m["slide"] > 0:                                          # QUẸT: nền cũ trượt ra trái, nền cảnh sau trượt vào từ phải
            dx = int(round(m["slide"] * W))
            both = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            both.paste(f, (-dx, 0)); both.paste(self.next_back, (W - dx, 0))
            if m["blur_x"] > 2:
                # Nhoè theo hướng trượt (ngang) + một chút theo chiều dọc, làm 2 lượt cho mịn. Nhân vật vẽ sau nên vẫn nét.
                # (Bản đầu chỉ nhoè ngang 1 lượt: đồ đạc tối màu như tủ rack bị kéo thành một KHỐI SỌC NGANG sắc nét ngay sau lưng nhân vật,
                #  đúng lúc nhân vật loé trắng – người dùng nhìn tưởng lỗi hình ở chỗ tay cầm đồ.)
                bx = min(m["blur_x"], 150); by = max(1, bx // 5)
                arr = cv2.blur(np.array(both), (bx, by))
                both = Image.fromarray(cv2.blur(arr, (max(1, bx // 2), by)))
            f = both
        # Ai đang đứng trên sân khấu: nhân vật của cảnh này, hay (sau khi thay đồ) nhân vật của cảnh sau – tính giờ theo cảnh sau
        # (số âm = trước khi cảnh sau bắt đầu) để nhịp thở, độ nghiêng đầu nối liền sang clip sau.
        actor, tt = (self.next, t - self.total) if m["look"] else (self, t)
        poses = actor.poses_at(tt)
        st = character_state(actor.rows, tt, poses, actor.HEAD_TILT)
        if m["arm"] is not None:                                    # đang quẹt: tay phải xoè bàn tay vung theo góc m["arm"], tay trái giữ dáng nghỉ
            rest = [a for a in poses["hang"]["arms"] if a["sh"] == "L"]
            sway = 4 * math.sin(2 * math.pi * tt / 1.8)
            st["back"] = [(a["piece"], "L", a.get("ang", 0) - (sway if a["piece"].endswith("_hang") else 0)) for a in rest]
            st["front"] = [(actor.SWIPE_ARM, "R", m["arm"])]
        ch = actor.character(tt)
        X, Y = self.CHAR_X, self.FEET_Y
        x0, y0, w, h = self.box
        up = st["lift"] - m["dy"]                                   # độ cao so với mặt đất (px)
        # bóng dưới chân (elip phẳng); lên càng cao bóng càng co lại, cao quá thì mất
        rx = self.char.height * max(0.0, 0.24 - 0.0008 * up) * (1 + 0.5 * (1 - min(m["sy"], 1.0))); ry = rx * 0.14
        if rx > 4:
            ImageDraw.Draw(f).ellipse((X - rx, Y - 8 - ry, X + rx, Y - 8 + ry), fill=actor.shadow + (255,))
        self.draw_dust(f, m["land"], 1.0)                           # bụi lúc đáp đất (nằm sau nhân vật)
        self.draw_dust(f, m["launch"], 0.75)                        # bụi lúc bật nhảy
        if m["dy"] > -2500:
            layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            bob = 2.5 * math.sin(2 * math.pi * tt / 1.8)            # idle: thân trên nhún nhẹ, chân đứng yên
            ch.draw(layer, X - x0, Y - y0, st["head"], st["tilt"], st["back"], st["front"], bob=bob, lift=st["lift"])
            actor.draw_held(layer, ch, st, tt)
            layer = sticker(layer, self.STICKER_PX)
            if m["flash"]:                                          # loé trắng 1 nhịp lúc thay đồ: chỉ còn hình bóng màu trắng
                white = Image.new("RGBA", layer.size, (255, 255, 255, 0)); white.putalpha(layer.getchannel("A")); layer = white
            if m["sy"] == 1.0 and m["dy"] == 0.0:
                put(f, layer, x0, y0)
            else:                                                   # co giãn quanh ĐIỂM ĐẶT CHÂN: thấp đi thì bè ra, dài ra thì gầy lại
                sy = m["sy"]; sx = 1 + (1 - sy) * 0.55
                layer = layer.resize((max(1, int(w * sx)), max(1, int(h * sy))), Image.BICUBIC)
                put(f, layer, X - (X - x0) * sx, Y - (Y - y0) * sy + m["dy"])
        self.draw_sparkle(f, m["spark"])
        if not m["look"]:
            self.draw_front(f, t)
        # máy quay: lia dọc (cảnh trôi + nhoè), vệt tốc độ, rung + giật zoom lúc chạm đất
        shake = m["land"] is not None and m["land"] < 0.45
        if m["cam"] or m["streak"] > 0.02 or shake:
            arr = np.array(f.convert("RGB"))
            if m["cam"]:
                out = np.empty_like(arr); out[:] = TRANSIT
                d = int(round(m["cam"]))
                if 0 < d < H:    out[d:] = arr[:H - d]              # cảnh trôi xuống, phía trên lộ ra khoảng không
                elif -H < d < 0: out[:H + d] = arr[-d:]             # cảnh còn ở phía trên, đang trôi xuống vào khung
                arr = out
            if m["blur"] > 2:
                arr = cv2.blur(arr, (1, min(m["blur"], 160)))       # nhoè theo chiều dọc
            arr = draw_streaks(arr, m["travel"], m["streak"])
            if shake:
                a = m["land"]; decay = math.exp(-a * 11)
                z = 1 + 0.035 * decay                               # giật zoom vào 3.5% rồi nhả ra
                dy = 16 * decay * math.cos(a * 58)                  # rung dọc tắt dần
                M = np.float32([[z, 0, (1 - z) * X], [0, z, (1 - z) * Y + dy]])   # zoom quanh điểm đặt chân
                arr = cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            f = Image.fromarray(arr).convert("RGBA")
        if self.BURN_SUB:
            draw_subtitle(f, self.subs, t)
        return f.convert("RGB")


# ===================== 10. CHẠY =====================
def run(scene_cls, name=None):
    """Dựng 1 cảnh từ dòng lệnh:
       (không tham số)   → output/clips/<NAME>.mp4 + .srt + _tile.png
       --lines a-b       → chỉ dựng dòng a..b của SCRIPT (bản xem thử ngắn): output/clips/<NAME>_dong<a>-<b>.mp4
       --still t1,t2     → output/clips/<NAME>_still_<t>.png (xem nhanh khung hình, không render video)"""
    name = name or scene_cls.NAME
    if "--lines" in sys.argv:            # chỉ dựng dòng a..b của SCRIPT; thời gian tính lại từ đầu
        a, b = (int(v) for v in sys.argv[sys.argv.index("--lines") + 1].split("-"))
        scene_cls.SCRIPT = [r for r in scene_cls.SCRIPT if a <= r["id"] <= b]
        name += f"_dong{a}-{b}"
    sc = scene_cls()
    out_dir = CLIPS; os.makedirs(out_dir, exist_ok=True)
    print(f"Nhân vật cao {sc.char.height:.0f}px ({sc.char.height / H:.0%} khung)")
    print(" id | âm tiết |   dur  | bắt đầu → kết thúc | voice  | đầu / tay / prop")
    for r in sc.rows:
        head = r["head"] if isinstance(r["head"], str) else "→".join(n for n, _ in r["head"])
        arm = r["arm"] if isinstance(r["arm"], str) else "→".join(n for n, _ in r["arm"])
        vo = f"{r['clip'].dur:5.2f}s" if r["clip"] else " tạm  "
        print(f" {r['id']:>2} | {r['n']:>7} | {r['dur']:>5.2f}s | {r['t0']:>6.2f} → {r['t1']:>6.2f}   | {vo} | {head} / {arm} / {r['prop']}")
    n = math.ceil(round(sc.total * FPS, 3))
    print(f"Tổng: {sc.total:.2f}s ({n} khung hình)" + (f" – vào cảnh: {scene_cls.ENTER}" if scene_cls.ENTER else "")
          + (f" – ra cảnh: {scene_cls.EXIT} từ {sc.t_exit:.2f}s" if scene_cls.EXIT else ""))

    if "--still" in sys.argv:            # chỉ xuất vài khung hình tĩnh để chỉnh bố cục
        for s in sys.argv[sys.argv.index("--still") + 1].split(","):
            p = os.path.join(out_dir, f"{name}_still_{float(s):.2f}.png"); sc.frame(float(s)).save(p); print("OK", p)
        return sc

    srt = os.path.join(out_dir, name + ".srt"); write_srt(sc.subs, srt); print("OK", srt, f"({len(sc.subs)} đoạn phụ đề)")
    tmp, mp4 = os.path.join(out_dir, name + ".tmp.mp4"), os.path.join(out_dir, name + ".mp4")
    vw = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    T0 = time.time()
    for i in range(n):
        if i % 150 == 0: print(f"  khung {i}/{n}  ({time.time() - T0:.0f}s)", flush=True)
        vw.write(cv2.cvtColor(np.array(sc.frame(i / FPS)), cv2.COLOR_RGB2BGR))
    vw.release()
    # Tiếng: đặt voice của từng câu vào đúng lúc câu đó bắt đầu (t0) + các hiệu ứng tiếng → 1 đường tiếng dài bằng video,
    # rồi ffmpeg ghép hình + tiếng. Cảnh chưa có voice vẫn có đường tiếng (chỉ hiệu ứng) để mọi clip cùng cấu trúc.
    # Nhạc nền KHÔNG nằm trong clip từng cảnh: nó trải suốt cả video nên được thêm lúc ghép các cảnh (ghep.py).
    placed = [(r["t0"], r["clip"]) for r in sc.rows if r["clip"]]
    sounds = [(t - SFX[nm]["hit"] / rate, voice.sfx(SFX[nm]["file"], rate), SFX[nm]["gain"] * g) for t, nm, rate, g in sc.sounds]
    wav = os.path.join(out_dir, name + ".tmp.wav")
    voice.write_track(placed, n / FPS, wav, sounds)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", mp4], check=True)
    os.remove(tmp); os.remove(wav)
    print("OK", mp4, f"(voice: {len(placed)}/{len(sc.rows)} câu, {len(sounds)} hiệu ứng tiếng)")

    # Ảnh tile: mỗi dòng thoại 1 khung hình (lấy ở 70% quãng thoại) – trích từ chính file mp4 bằng ffmpeg select + tile
    picks = [int((r["t0"] + 0.7 * (r["say1"] - r["t0"])) * FPS) for r in sc.rows]
    tile = os.path.join(out_dir, name + "_tile.png")
    sel = "+".join(f"eq(n,{p})" for p in picks)
    cols = min(4, len(picks)); grid = f"{cols}x{math.ceil(len(picks) / cols)}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp4, "-vf", f"select='{sel}',scale=960:-1,tile={grid}:color=0x303030",
                    "-frames:v", "1", "-update", "1", tile], check=True)
    print("OK", tile, "– khung:", picks)
    return sc
