# voice.py – Giọng đọc (voice) cho các cảnh: chuẩn hoá độ to, tách 1 file voice dài thành từng câu,
#            và các hàm để cảnh (scenes/*.py) lấy thời lượng, nhép miệng, ghép tiếng theo voice.
#
# Quy trình:
#   1. Gen voice bằng trang TTS: dán cả lời thoại của cảnh, mỗi câu trong bảng SCRIPT là 1 đoạn, cách nhau 1 dòng trống
#      (để máy nghỉ rõ giữa 2 câu). Lưu file tải về thành  assets/voice/<cảnh>_goc.mp3  (vd. assets/voice/intro_goc.mp3).
#   2. Tách câu (chạy 1 lần mỗi khi có file voice mới):
#        python3 pipeline/voice.py intro             → voice/intro_01.wav ... (mỗi câu 1 file, đã chuẩn hoá độ to) + voice/intro.json
#        python3 pipeline/voice.py intro --drop 8    → bỏ đoạn số 8 (đoạn không thuộc kịch bản, vd. câu giới thiệu trang TTS tự chèn ở cuối)
#        python3 pipeline/voice.py intro --gap 0.7   → đổi ngưỡng "chỗ nghỉ giữa 2 câu" (mặc định 0.6 giây)
#        python3 pipeline/voice.py ktpm --line 2 doc_lai.mp3   → THAY riêng câu 2 bằng 1 file đọc lại câu đó (máy đọc sai 1 chữ thì khỏi gen lại cả cảnh)
#      Số đoạn tìm được ≠ số câu trong SCRIPT thì chương trình DỪNG và in bảng các đoạn (giống cut.py khi đếm sai số mảnh).
#   3. Dựng cảnh như cũ (python3 scenes/intro.py): cảnh tự thấy file voice của từng câu và đi theo nó.
#
# Chỉ cần numpy + ffmpeg (đã có sẵn trong dự án), không thêm thư viện nào.
import glob, importlib, json, os, subprocess, sys, wave
import numpy as np

from paths import ROOT as BASE, VOICE as VOICE_DIR, SFX as SFX_DIR      # BASE = thư mục gốc dự án

SR = 48000                        # tần số lấy mẫu chuẩn của âm thanh video (Hz)
LOUD = -16                        # độ to đích (LUFS) – mức thường dùng cho giọng nói trong video đăng mạng
HOP = 0.01                        # đo độ to theo từng khung 10 ms
THR_DB = -40                      # khung nhỏ hơn mức này (dBFS) coi là LẶNG
GAP_MOUTH = 0.15                  # lặng ngắn hơn mức này vẫn coi là đang nói (miệng không khép lại)
GAP_LINE = 0.60                   # lặng dài từ mức này trở lên = chỗ nghỉ giữa 2 câu thoại
PAD_HEAD, PAD_TAIL = 0.03, 0.10   # chừa chút lặng trước/sau mỗi câu để không bị cụt tiếng
FADE = 0.005                      # làm mềm 5 ms ở 2 đầu mỗi câu → không nghe tiếng "tạch" chỗ cắt


# ===================== 1. ĐỌC / GHI ÂM THANH =====================
def decode(path, normalize=False):
    """Giải mã file âm thanh bất kỳ (mp3, wav, m4a...) bằng ffmpeg → mảng numpy mono 48 kHz, giá trị trong -1..1.
    normalize=True: chuẩn hoá độ to về LOUD bằng bộ lọc loudnorm (chuẩn EBU R128), đỉnh không vượt -1.5 dB."""
    af = ["-af", f"loudnorm=I={LOUD}:TP=-1.5:LRA=11"] if normalize else []
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, *af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def write_wav(path, x):
    """Ghi mảng -1..1 ra file wav mono 16 bit."""
    with wave.open(path, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def read_wav(path):
    """Đọc file wav mono 16 bit 48 kHz (do write_wav ghi) → mảng -1..1."""
    with wave.open(path, "rb") as f:
        assert (f.getnchannels(), f.getsampwidth(), f.getframerate()) == (1, 2, SR), f"{path}: không phải wav mono 16 bit {SR} Hz"
        return np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32767


# ===================== 2. TÌM QUÃNG CÓ TIẾNG / QUÃNG LẶNG =====================
def level_db(x):
    """Độ to theo thời gian: RMS (căn trung bình bình phương) của từng khung 10 ms, đổi ra dB."""
    n = int(SR * HOP); k = len(x) // n
    rms = np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(axis=1))
    return 20 * np.log10(rms + 1e-9)


def voiced_spans(x, min_gap):
    """Các quãng CÓ TIẾNG [(bắt đầu, kết thúc)] tính bằng giây. Quãng lặng ngắn hơn min_gap thì nối 2 bên lại làm một."""
    spans = []
    for i in np.flatnonzero(level_db(x) > THR_DB):
        t = i * HOP
        if spans and t - spans[-1][1] < min_gap:
            spans[-1][1] = t + HOP                    # sát quãng trước → kéo dài quãng trước
        else:
            spans.append([t, t + HOP])                # cách xa → mở quãng mới
    return [(a, b) for a, b in spans if b - a >= 0.04]        # bỏ tiếng lách tách cực ngắn


# ===================== 3. VOICE CỦA 1 CÂU (cho cảnh dùng) =====================
class Clip:
    """Voice của 1 câu thoại: mẫu âm thanh + các quãng có tiếng bên trong câu."""

    def __init__(self, path):
        self.path, self.x = path, read_wav(path)
        self.dur = len(self.x) / SR                                          # độ dài câu (giây)
        self.spans = voiced_spans(self.x, GAP_MOUTH) or [(0.0, self.dur)]
        self.voiced = sum(b - a for a, b in self.spans)                      # tổng thời gian có tiếng
        self.pauses = [(self.spans[i][1], self.spans[i + 1][0]) for i in range(len(self.spans) - 1)]    # các chỗ ngắt giọng

    def span_at(self, u):
        """u = giây tính từ đầu câu. Đang có tiếng → trả về (bắt đầu, kết thúc) của cụm tiếng đó; đang lặng → None."""
        for a, b in self.spans:
            if a <= u < b:
                return a, b
        return None

    def time_at(self, frac):
        """Thời điểm (giây từ đầu câu) mà `frac` (0..1) phần LỜI đã đọc xong – chỉ đếm thời gian có tiếng, bỏ qua quãng lặng.
        Dùng để đặt mốc giữa câu (đổi biểu cảm, đổi dáng tay, hiện prop, chia phụ đề) đúng vào chữ thay vì bị các chỗ nghỉ làm lệch."""
        need = frac * self.voiced
        for a, b in self.spans:
            if need <= b - a:
                return a + need
            need -= b - a
        return self.spans[-1][1]

    def cut_near(self, frac, reach=0.45):
        """Như time_at, nhưng nếu trong vòng `reach` giây có chỗ ngắt giọng thì dời mốc về CUỐI chỗ ngắt đó (ngay trước khi đọc tiếp).
        Dùng cho ranh giới phụ đề: người đọc thường ngắt ở dấu câu, phụ đề cũng đổi dòng ở dấu câu."""
        te = self.time_at(frac)
        best, best_d = None, reach
        for a, b in self.pauses:
            d = 0.0 if a <= te <= b else min(abs(te - a), abs(te - b))
            if d <= best_d:
                best, best_d = (a, b), d
        return max(best[0], best[1] - 0.05) if best else te


_cache = {}


def load_clip(scene, line_id):
    """Voice của câu `line_id` trong cảnh `scene` (voice/<scene>_<id 2 chữ số>.wav); chưa có file → None."""
    path = os.path.join(VOICE_DIR, f"{scene}_{line_id:02d}.wav")
    if path not in _cache:
        _cache[path] = Clip(path) if os.path.exists(path) else None
    return _cache[path]


def write_track(placed, total, path, sounds=()):
    """Ghép thành 1 đường tiếng dài `total` giây: placed = [(thời điểm bắt đầu trên video, Clip voice), ...],
    sounds = [(thời điểm bắt đầu, mảng mẫu âm, độ to), ...] = các hiệu ứng tiếng."""
    track = np.zeros(int(round(total * SR)) + 1, np.float32)
    for t0, clip in placed:
        i = int(round(t0 * SR)); n = min(len(clip.x), len(track) - i)
        track[i:i + n] += clip.x[:n]
    for t0, x, gain in sounds:
        i = int(round(t0 * SR))
        if i < 0:                                     # tiếng bắt đầu trước đầu cảnh → bỏ phần đầu của tiếng
            x, i = x[-i:], 0
        n = min(len(x), len(track) - i)
        if n > 0:
            track[i:i + n] += x[:n] * gain
    # Chống vỡ tiếng khi voice và hiệu ứng chồng lên nhau: phần vượt 0.9 được nén mềm lại (dưới 0.9 giữ nguyên)
    a = np.abs(track); over = a > 0.9
    track[over] = np.sign(track[over]) * (0.9 + 0.1 * np.tanh((a[over] - 0.9) / 0.1))
    write_wav(path, track)


# ===================== 3b. HIỆU ỨNG TIẾNG (thư mục sfx/) =====================
_sfx = {}


def sfx(name, rate=1.0):
    """Mẫu âm của sfx/<name>.wav, đưa về cùng mức đỉnh 0.8. rate ≠ 1 = phát nhanh/chậm hơn (tiếng cao/trầm hơn) –
    dùng cho các tiếng lặp lại liên tiếp (12 thẻ bật ra) để chúng không giống hệt nhau."""
    if name not in _sfx:
        x = decode(os.path.join(SFX_DIR, name + ".wav"))
        _sfx[name] = x * (0.8 / max(float(np.abs(x).max()), 1e-6))
    x = _sfx[name]
    if rate != 1.0:
        x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x).astype(np.float32)
    return x


# ===================== 4. TÁCH FILE VOICE DÀI THÀNH TỪNG CÂU (chạy từ dòng lệnh) =====================
def split(scene, drop, gap_line):
    found = sorted(glob.glob(os.path.join(VOICE_DIR, scene + "_goc.*")))
    if not found:
        sys.exit(f"Không thấy file gốc voice/{scene}_goc.mp3 (hoặc .wav, .m4a)")
    src = found[0]
    sys.path.insert(0, BASE)
    mod = importlib.import_module("scenes." + scene)             # lấy bảng SCRIPT của chính cảnh đó
    script = mod.SCRIPT
    from scenelib import syllables                               # hàm đếm âm tiết dùng chung của các cảnh

    x = decode(src, normalize=True)                              # chuẩn hoá cả file 1 lần → các câu to đều nhau
    segs = voiced_spans(x, gap_line)                             # mỗi quãng = 1 đoạn đọc liền, ngăn nhau bởi chỗ nghỉ >= gap_line
    print(f"{os.path.relpath(src, BASE)}: {len(x) / SR:.2f}s, chuẩn hoá về {LOUD} LUFS, tìm được {len(segs)} đoạn (nghỉ >= {gap_line}s):")
    for i, (a, b) in enumerate(segs, 1):
        print(f"  đoạn {i}: {a:6.2f} → {b:6.2f}  ({b - a:5.2f}s){'   ← BỎ (--drop)' if i in drop else ''}")
    keep = [s for i, s in enumerate(segs, 1) if i not in drop]
    if len(keep) != len(script):
        sys.exit(f"DỪNG: còn {len(keep)} đoạn nhưng SCRIPT có {len(script)} câu.\n"
                 f"  Thừa đoạn (tiếng không thuộc kịch bản) → thêm --drop <số đoạn>.  Thiếu/thừa do ngưỡng nghỉ → thử --gap 0.5 hoặc --gap 0.8.")

    info, rates = [], []
    print(" câu |  trong file gốc  |  dài   | âm tiết | âm tiết/giây | lời")
    for row, (a, b) in zip(script, keep):
        a, b = max(0.0, a - PAD_HEAD), min(len(x) / SR, b + PAD_TAIL)
        y = x[int(a * SR):int(b * SR)].copy()
        f = int(FADE * SR); ramp = np.linspace(0, 1, f, dtype=np.float32)
        y[:f] *= ramp; y[-f:] *= ramp[::-1]
        name = f"{scene}_{row['id']:02d}.wav"
        write_wav(os.path.join(VOICE_DIR, name), y)
        clip = Clip(os.path.join(VOICE_DIR, name))
        n = syllables(row["text"]); rates.append(n / clip.voiced)
        info.append(dict(id=row["id"], file=name, start=round(a, 3), end=round(b, 3)))
        print(f"  {row['id']:>2} | {a:6.2f} → {b:6.2f}  | {b - a:5.2f}s | {n:>7} | {rates[-1]:>12.1f} | {row['text'][:38]}…")
    # Kiểm tra chéo với kịch bản: tốc độ đọc (âm tiết/giây có tiếng) của các câu phải gần nhau.
    # Câu nào lệch hẳn → nhiều khả năng tách sai chỗ, hoặc máy đọc thiếu/thừa chữ.
    med = float(np.median(rates))
    for row, r in zip(script, rates):
        if abs(r - med) > 0.25 * med:
            print(f"  CHÚ Ý câu {row['id']}: tốc độ đọc {r:.1f} âm tiết/giây lệch nhiều so với mức chung {med:.1f} → nghe lại câu này")
    json.dump(dict(source=os.path.basename(src), loudness_lufs=LOUD, gap_line=gap_line, dropped=sorted(drop), lines=info),
              open(os.path.join(VOICE_DIR, scene + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"OK voice/{scene}_01.wav … voice/{scene}_{script[-1]['id']:02d}.wav + voice/{scene}.json")


def replace_line(scene, line_id, src, gap_line):
    """THAY voice của ĐÚNG 1 CÂU bằng 1 file đọc lại riêng câu đó (vd. máy đọc sai 1 chữ) – không phải gen lại cả cảnh.
    File mới được chuẩn hoá độ to như cũ; nếu trong file có nhiều đoạn cách nhau >= gap_line (vd. câu quảng cáo trang TTS chèn ở cuối)
    thì chỉ lấy ĐOẠN ĐẦU. Bản gốc của file thay thế được chép vào voice/<cảnh>_<NN>_sua.<đuôi> để dựng lại được về sau.
    LƯU Ý: chạy lại `python3 pipeline/voice.py <cảnh>` (tách cả file gốc) sẽ ghi đè câu đã thay → phải chạy lại lệnh --line sau đó."""
    if not os.path.exists(src):
        sys.exit(f"Không thấy file {src}")
    x = decode(src, normalize=True)
    segs = voiced_spans(x, gap_line)
    print(f"{src}: {len(x) / SR:.2f}s, {len(segs)} đoạn:")
    for i, (a, b) in enumerate(segs, 1):
        print(f"  đoạn {i}: {a:6.2f} → {b:6.2f}  ({b - a:5.2f}s){'' if i == 1 else '   ← BỎ (chỉ lấy đoạn đầu)'}")
    a, b = max(0.0, segs[0][0] - PAD_HEAD), min(len(x) / SR, segs[0][1] + PAD_TAIL)
    y = x[int(a * SR):int(b * SR)].copy()
    f = int(FADE * SR); ramp = np.linspace(0, 1, f, dtype=np.float32)
    y[:f] *= ramp; y[-f:] *= ramp[::-1]
    name = f"{scene}_{line_id:02d}.wav"; path = os.path.join(VOICE_DIR, name)
    old = Clip(path).dur if os.path.exists(path) else None
    write_wav(path, y)
    keep = os.path.join(VOICE_DIR, f"{scene}_{line_id:02d}_sua{os.path.splitext(src)[1]}")
    if os.path.abspath(src) != os.path.abspath(keep):
        import shutil; shutil.copyfile(src, keep)
    meta = os.path.join(VOICE_DIR, scene + ".json")
    if os.path.exists(meta):                                     # ghi chú vào file thông tin của cảnh: câu này lấy từ file nào
        info = json.load(open(meta, encoding="utf-8"))
        for ln in info["lines"]:
            if ln["id"] == line_id: ln["replaced_by"] = os.path.basename(keep)
        json.dump(info, open(meta, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"OK voice/{name}: {b - a:.2f}s" + (f" (bản cũ {old:.2f}s)" if old else "") + f" – dựng lại cảnh: python3 scenes/{scene}.py")


if __name__ == "__main__":
    args = sys.argv[1:]; scene, drop, gap, line, src = None, set(), GAP_LINE, None, None
    while args:
        a = args.pop(0)
        if a == "--drop": drop = {int(v) for v in args.pop(0).split(",")}
        elif a == "--gap": gap = float(args.pop(0))
        elif a == "--line": line = int(args.pop(0)); src = args.pop(0)
        else: scene = a
    if not scene:
        sys.exit("Cách dùng: python3 pipeline/voice.py <tên cảnh> [--drop 8] [--gap 0.6]\n"
                 "  thay riêng 1 câu: python3 pipeline/voice.py <tên cảnh> --line <số câu> <file đọc lại câu đó>")
    if line:
        replace_line(scene, line, src, gap)
    else:
        split(scene, drop, gap)
