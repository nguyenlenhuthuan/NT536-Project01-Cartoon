import math, subprocess, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS = 1920, 1080, 30
S = 0.80                                  # body-sheet units -> frame px
import os
BASE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(BASE), "assets", "parts") + os.sep      # mảnh nằm ở assets/parts của dự án
FONT = next((f for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                           "/Library/Fonts/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"] if os.path.exists(f)), None)

def load(n): return Image.open(P + n + ".png").convert("RGBA")
def capinfo(im):
    a = np.array(im)[:, :, 3]; top = a[: int(a.shape[0] * 0.12)] > 0; ys, xs = np.where(top)
    return xs.max() - xs.min(), (xs.max() + xs.min()) / 2

class Sprite:
    def __init__(self, im, pivot, scale=1.0, flip=False, dark=1.0):
        if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT); pivot = (im.width - pivot[0], pivot[1])
        if dark != 1.0:
            rgb = ImageEnhance.Brightness(im.convert("RGB")).enhance(dark); rgb.putalpha(im.getchannel("A")); im = rgb
        s = scale * S
        self.img = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
        self.pivot = (pivot[0] * s, pivot[1] * s)
    def draw(self, layer, pos, angle=0.0):
        im, (px, py) = self.img, self.pivot
        if angle:
            R = int(math.hypot(max(px, im.width - px), max(py, im.height - py))) + 2
            c = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0)); c.alpha_composite(im, (int(R - px), int(R - py)))
            c = c.rotate(angle, resample=Image.BICUBIC, center=(R, R)); layer.alpha_composite(c, (int(pos[0] - R), int(pos[1] - R)))
        else:
            layer.alpha_composite(im, (int(pos[0] - px), int(pos[1] - py)))

# ---------------- FRONT RIG ----------------
sT, sH, sA, sB, sSit = 0.48, 1.056, 0.875, 0.91, 0.50
torsoF = Sprite(load("torsoF"), (0, 0), sT)
NECK, SH_L, SH_R, HIP_L, HIP_R = (290, 55), (70, 175), (520, 175), (195, 690), (395, 690)
def TP(p, tx, ty): return (tx + p[0] * sT * S, ty + p[1] * sT * S)
TORSO_H = 722 * sT
EXPR = ["neutral", "grin", "surprised", "think", "nervous", "wink", "angry", "tired"]
heads = {}
for e in EXPR:
    for suf in ["", "_talk"]:
        im = load("head_" + e + suf); heads[e + suf] = Sprite(im, (im.width / 2, im.height), sH)
arms = {}
for side in "LR":
    im = load(f"arm{side}_hang"); cw, cx = capinfo(im); arms[f"{side}_hang"] = Sprite(im, (cx, 0.45 * cw), 1.0)
    for hnd in ["open", "point", "thumb", "fist", "phone"]:
        im = load(f"arm{side}_{hnd}"); cw, cx = capinfo(im); arms[f"{side}_{hnd}"] = Sprite(im, (cx, 0.45 * cw), sA)
    for hnd in ["open", "fist"]:
        im = load(f"bent{side}_{hnd}"); cw, cx = capinfo(im); arms[f"{side}_bent_{hnd}"] = Sprite(im, (cx, 0.45 * cw), sB)
legs = Sprite(load("legs"), (205, 0)); LEGS_H = 287 * S
sit = Sprite(load("sit"), (443, 0), sSit)
LEG_H = 289 * S

# (Rig nhìn ngang đã gỡ: không làm cảnh đi ngang nữa. Các mảnh side vẫn nằm trong parts/ nếu sau này cần.)

# ---------------- utils ----------------
def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def seg(t, a, b): return ease((t - a) / (b - a))
def pop(t, a, dur=0.35):
    if t < a: return 0
    k = (t - a) / dur
    if k < 0.6: return 1.25 * math.sin(k / 0.6 * math.pi / 2)
    if k < 1: return 1.25 - 0.25 * ease((k - 0.6) / 0.4)
    return 1
def talking(t): return (math.sin(t * 25) + 0.6 * math.sin(t * 37) + 0.3 * math.sin(t * 11)) > 0.25

font_sub = ImageFont.truetype(FONT, 46); font_card = ImageFont.truetype(FONT, 40); font_small = ImageFont.truetype(FONT, 36); font_big = ImageFont.truetype(FONT, 90)

def card(frame, x, y, title, lines, s, n):
    if s <= 0: return
    w, h = 820, 110 + 70 * len(lines)
    L = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=(255, 255, 255), outline=(40, 40, 40), width=8)
    d.rounded_rectangle((0, 0, w - 1, 90), 30, fill=(40, 90, 200), outline=(40, 40, 40), width=8)
    d.rectangle((0, 60, w - 1, 90), fill=(40, 90, 200)); d.line((0, 90, w, 90), fill=(40, 40, 40), width=8)
    d.text((28, 18), title, font=font_card, fill="white")
    for i, ln in enumerate(lines[:n]):
        d.ellipse((30, 118 + 70 * i, 54, 142 + 70 * i), fill=(230, 70, 70), outline=(40, 40, 40), width=4)
        d.text((75, 108 + 70 * i), ln, font=font_small, fill=(40, 40, 40))
    L = L.resize((max(1, int(w * s)), max(1, int(h * s))), Image.BICUBIC)
    frame.alpha_composite(L, (int(x + w / 2 - L.width / 2), int(y + h / 2 - L.height / 2)))

def bulb(frame, cx, cy, s):
    if s <= 0: return
    L = Image.new("RGBA", (400, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for a in range(0, 360, 45):
        r = math.radians(a); d.line((200 + 110 * math.cos(r), 180 + 110 * math.sin(r), 200 + 150 * math.cos(r), 180 + 150 * math.sin(r)), fill=(255, 215, 60), width=12)
    d.ellipse((120, 90, 280, 260), fill=(255, 230, 90), outline=(40, 40, 40), width=8)
    d.rounded_rectangle((165, 250, 235, 310), 12, fill=(130, 130, 140), outline=(40, 40, 40), width=6)
    L = L.resize((int(400 * s), int(400 * s)), Image.BICUBIC); frame.alpha_composite(L, (int(cx - 200 * s), int(cy - 180 * s)))

def desk(frame, y):
    d = ImageDraw.Draw(frame)
    d.rounded_rectangle((420, y, 1500, y + 60), 14, fill=(170, 120, 80), outline=(40, 40, 40), width=8)
    for x in (470, 1450): d.rectangle((x - 20, y + 60, x + 20, H), fill=(140, 95, 60), outline=(40, 40, 40), width=8)
    # laptop
    d.rounded_rectangle((760, y - 230, 1160, y - 10), 16, fill=(70, 70, 75), outline=(40, 40, 40), width=8)
    d.rounded_rectangle((785, y - 210, 1135, y - 30), 10, fill=(120, 190, 240))
    d.rounded_rectangle((720, y - 14, 1200, y + 6), 8, fill=(90, 90, 95), outline=(40, 40, 40), width=6)

K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
def sticker(frame, ch):
    a = cv2.dilate(np.array(ch.getchannel("A")), K)
    o = Image.new("RGBA", (W, H), (255, 255, 255, 0)); o.putalpha(Image.fromarray(a)); frame.alpha_composite(o); frame.alpha_composite(ch)

# ---------------- SCENE ----------------
GROUND = 940
bg = Image.new("RGBA", (W, H), (255, 243, 214, 255)); d = ImageDraw.Draw(bg)
d.ellipse((-300, -200, 1100, 500), fill=(255, 236, 190)); d.ellipse((1100, -300, 2300, 400), fill=(255, 236, 190))
d.rectangle((0, GROUND, W, H), fill=(150, 200, 120)); d.line((0, GROUND, W, GROUND), fill=(40, 40, 40), width=8)
bg2 = Image.new("RGBA", (W, H), (225, 238, 250, 255)); d = ImageDraw.Draw(bg2)
d.rectangle((0, 760, W, H), fill=(200, 180, 160)); d.line((0, 760, W, 760), fill=(40, 40, 40), width=8)
d.rounded_rectangle((1250, 120, 1750, 520), 20, fill=(255, 250, 230), outline=(40, 40, 40), width=8)   # cửa sổ
d.line((1500, 120, 1500, 520), fill=(40, 40, 40), width=6); d.line((1250, 320, 1750, 320), fill=(40, 40, 40), width=6)

SUBS = [(0.7, 3.2, "Hello cả nhà! Mình là sinh viên UIT nè!", True),
        (3.2, 5.8, "Học Mạng máy tính thì ra trường làm gì?", True), (5.8, 7.8, "Hmm… để coi…", False),
        (7.8, 9.4, "Ủa?! Nhiều vị trí vậy hả?", True), (9.4, 11.4, "Quá đã! Học là đúng rồi.", True),
        (11.6, 14.5, "Còn vụ ngồi code tới 2 giờ sáng thì… tính sau.", True)]
LINES = ["Network Engineer", "DevOps / SRE", "Cloud Engineer", "Security Engineer"]
DUR = 14.5

tmp = os.path.join(BASE, "scene.tmp.mp4")
vw = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
import time
T0=time.time()
for f in range(int(DUR * FPS)):
    t = f / FPS
    if f % 60 == 0: print(f, round(time.time()-T0,1), flush=True)
    frame = (bg2 if t >= 11.4 else bg).copy()
    ch = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    speaking = any(a <= t < b and sp for a, b, _, sp in SUBS)
    mouth = "_talk" if (speaking and talking(t)) else ""

    T_SIT = 11.4
    if t < T_SIT:   # ---- đứng chính diện ----
        tx0 = 600 - 290 * sT * S
        bob = 5 * math.sin(2 * math.pi * t / 1.8)
        jump = -70 * abs(math.sin((t - 9.4) / 1.0 * math.pi)) if 9.4 <= t < 10.4 else 0
        ty = GROUND - LEGS_H + 22 * S - TORSO_H * S + bob + jump
        tx = tx0
        shL, shR, neck = TP(SH_L, tx, ty), TP(SH_R, tx, ty), TP(NECK, tx, ty)
        legs.draw(ch, (tx + 290 * sT * S, ty + TORSO_H * S - 22 * S))
        torsoF.draw(ch, (tx, ty))
        if t < 3.2: hd, tilt = "neutral", 0
        elif t < 5.8: hd, tilt = "wink", -4
        elif t < 7.8: hd, tilt = "think", 8
        elif t < 9.4: hd, tilt = "surprised", 0
        else: hd, tilt = "grin", 0
        sway = 4 * math.sin(2 * math.pi * t / 1.8)
        # tay đứng yên vẽ trước, rồi đầu, rồi tay chuyển động LÊN TRÊN CÙNG
        if t < 3.2:     # vẫy tay
            arms["L_hang"].draw(ch, shL, angle=-sway)
            heads[hd + mouth].draw(ch, neck, angle=tilt + 2 * math.sin(2 * math.pi * t / 2.3))
            k = seg(t, 0.6, 1.0); arms["R_open"].draw(ch, shR, angle=150 * k + 20 * math.sin((t - 1.0) * 13) * (t > 1.0))
        elif t < 5.8:   # chỉ tay
            arms["L_hang"].draw(ch, shL, angle=-sway)
            heads[hd + mouth].draw(ch, neck, angle=tilt + 2 * math.sin(2 * math.pi * t / 2.3))
            arms["R_point"].draw(ch, shR, angle=70 * seg(t, 3.2, 3.6) + 2 * math.sin(t * 9))
        elif t < 7.8:   # suy nghĩ
            arms["L_hang"].draw(ch, shL, angle=-sway)
            heads[hd].draw(ch, neck, angle=tilt + 2 * math.sin(2 * math.pi * t / 2.3))
            arms["R_bent_fist"].draw(ch, shR, angle=-62 * seg(t, 5.8, 6.2))
        elif t < 9.4:   # ngạc nhiên
            heads[hd + mouth].draw(ch, neck, angle=tilt)
            k = seg(t, 7.8, 8.1); arms["R_open"].draw(ch, shR, angle=55 * k); arms["L_open"].draw(ch, shL, angle=-55 * k)
        else:           # "yeah": 2 tay gập đặt CHÉO vai, giơ nắm đấm lên
            heads[hd + mouth].draw(ch, neck, angle=tilt)
            k = seg(t, 9.4, 9.7); arms["L_bent_fist"].draw(ch, shR, angle=95 * k + 6 * math.sin(t * 12)); arms["R_bent_fist"].draw(ch, shL, angle=-95 * k - 6 * math.sin(t * 12))
        if t < 0.6:     # pop-in: phóng to từ mặt đất có nảy
            sc = pop(t, 0.0, 0.6) if t > 0 else 0.01
            if sc < 1.0 or sc > 1.0:
                ax, ay = 600, GROUND
                sm = ch.resize((max(1, int(W * sc)), max(1, int(H * sc))), Image.BILINEAR)
                ch = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ch.alpha_composite(sm, (int(ax - ax * sc), int(ay - ay * sc)))
    else:           # ---- ngồi bàn ----
        tx0 = 960 - 290 * sT * S
        bob = 4 * math.sin(2 * math.pi * t / 2.0)
        ty = 560 - TORSO_H * S + bob
        tx = tx0
        neck = TP(NECK, tx, ty); shL, shR = TP(SH_L, tx, ty), TP(SH_R, tx, ty)
        sit.draw(ch, (tx + 290 * sT * S, ty + TORSO_H * S - 20))
        torsoF.draw(ch, (tx, ty))
        hd = "tired" if t < T_SIT + 1.4 else ("angry" if t < T_SIT + 2.4 else "wink")
        heads[hd + mouth].draw(ch, neck, angle=(6 if hd == "tired" else -3) + 2 * math.sin(2 * math.pi * t / 2.3))
        typing = 6 * math.sin(t * 30)
        arms["R_bent_open"].draw(ch, shR, angle=-12 + typing); arms["L_bent_open"].draw(ch, shL, angle=12 - typing)
    sticker(frame, ch)
    if t >= 11.4: desk(frame, 600)
    # props
    if 3.2 <= t < 11.4:
        n = int(seg(t, 3.8, 5.4) * 4 + 1e-6) if t >= 3.8 else 0
        card(frame, 1020, 230, "Mạng máy tính & Truyền thông", LINES, pop(t, 3.4), n)
    if 6.4 <= t < 7.8: bulb(frame, 600 + 260, 180, pop(t, 6.4))
    if 7.8 <= t < 9.4:
        d = ImageDraw.Draw(frame); d.text((600 + 230, 90), "?!", font=font_big, fill=(230, 70, 70), stroke_width=6, stroke_fill=(40, 40, 40))
    d = ImageDraw.Draw(frame)
    for a0, b0, txt, _ in SUBS:
        if a0 <= t < b0:
            tw = d.textlength(txt, font=font_sub)
            d.rounded_rectangle((W / 2 - tw / 2 - 30, 985, W / 2 + tw / 2 + 30, 1060), 18, fill=(30, 45, 80, 220))
            d.text((W / 2 - tw / 2, 995), txt, font=font_sub, fill="white")
    vw.write(cv2.cvtColor(np.array(frame.convert("RGB")), cv2.COLOR_RGB2BGR))
vw.release()
out = os.path.join(BASE, "demo_v3.mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", out], check=True)
os.remove(tmp); print("OK", out)
