# pipeline/ghep.py – BƯỚC 4: ghép các cảnh (output/clips/<tên>.mp4) theo thứ tự thành 1 video, trải NHẠC NỀN xuyên suốt bên dưới,
#                    và gộp phụ đề của các cảnh thành 1 file .srt cho cả video.
#
#   python3 pipeline/ghep.py                      → output/final-uit-12-nganh.mp4 + .srt (đủ các cảnh trong SCENES)
#   python3 pipeline/ghep.py 01_intro 02_ban_do   → chỉ ghép các cảnh nêu tên → output/xem_thu.mp4 (bản xem thử, không đè lên video cuối)
#   python3 pipeline/ghep.py --no-music           → ghép không nhạc nền
#
# Clip từng cảnh đã có sẵn voice + hiệu ứng tiếng (scenelib.py). Nhạc nền thêm ở bước này vì nó chạy liên tục qua các chỗ chuyển cảnh.
# Khung cuối của cảnh trước và khung đầu của cảnh sau nối liền nhau (xem phần chuyển cảnh trong scenelib.py) nên chỉ cần nối sát nhau.
import os, re, subprocess, sys
from paths import ROOT, CLIPS, MUSIC as MUSIC_DIR, OUTPUT, FINAL

os.chdir(ROOT)

# Tên clip trong output/clips/ (không đuôi), đúng thứ tự trong video: INTRO → Bản đồ → 12 ngành (5 hội) → Lưu ý → Kết.
# Số ở đầu tên = thứ tự; tên này khai báo trong hằng NAME của từng file scenes/<cảnh>.py.
SCENES = ["01_intro", "02_ban_do",
          "03_ktpm", "04_httt", "05_cntt",        # hội viết phần mềm
          "06_khmt", "07_ttnt", "08_khdl",        # hội dữ liệu & AI
          "09_mmt", "10_attt",                    # hội hạ tầng & bảo mật
          "11_ktmt", "12_tkvm",                   # hội phần cứng
          "13_tmdt", "14_ttdpt",                  # hội kinh doanh & sáng tạo
          "15_luu_y", "16_ket"]
MUSIC = os.path.join(MUSIC_DIR, "nhac_nen.mp3")   # nhạc nền (nguồn + giấy phép: assets/sfx/NGUON.txt); ngắn hơn video thì tự lặp lại
MUSIC_LUFS = -31                         # độ to nhạc nền. Voice ở khoảng -16 LUFS → nhạc nhỏ hơn giọng ~15 dB. Muốn nhạc to hơn: -28; nhỏ hơn: -34
FADE_IN, FADE_OUT = 1.0, 2.5             # nhạc to dần lúc đầu video / nhỏ dần lúc cuối (giây)


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True, check=True).stdout)


def loudness(path):
    """Độ to trung bình của cả file (LUFS, chuẩn EBU R128) – đo bằng bộ lọc loudnorm của ffmpeg."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "loudnorm=print_format=summary", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(re.search(r"Input Integrated:\s*(-?[\d.]+)", err).group(1))


def merge_srt(names, durs, path):
    """Gộp phụ đề .srt của từng cảnh thành 1 file cho cả video: mốc giờ của cảnh sau được cộng thêm tổng thời lượng các cảnh trước nó.
    Trả về số đoạn phụ đề. (Dùng để bật phụ đề khi đăng video, hoặc import vào CapCut.)"""
    def shift(ts, off):                                               # "00:00:12,340" + off giây → chuỗi mốc giờ mới
        h, m, rest = ts.split(":"); sec, ms = rest.split(",")
        t = round((int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000 + off) * 1000)
        return f"{t // 3600000:02d}:{t // 60000 % 60:02d}:{t // 1000 % 60:02d},{t % 1000:03d}"
    out, k, off = [], 0, 0.0
    for name, d in zip(names, durs):
        src = os.path.join(CLIPS, name + ".srt")
        if os.path.exists(src):
            for block in open(src, encoding="utf-8").read().strip().split("\n\n"):
                lines = block.split("\n")
                if len(lines) < 3 or "-->" not in lines[1]:
                    continue
                a, b = (x.strip() for x in lines[1].split("-->")); k += 1
                out.append(f"{k}\n{shift(a, off)} --> {shift(b, off)}\n" + "\n".join(lines[2:]))
        off += d
    open(path, "w", encoding="utf-8").write("\n\n".join(out) + "\n")
    return k


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    names = args or SCENES
    out = FINAL if not args else os.path.join(OUTPUT, "xem_thu.mp4")      # ghép vài cảnh = bản xem thử, không đè lên video cuối
    clips = [os.path.join(CLIPS, name + ".mp4") for name in names]
    for c in clips:
        if not os.path.exists(c): sys.exit(f"Chưa có {os.path.relpath(c, ROOT)} – dựng cảnh đó trước (python3 scenes/<cảnh>.py)")
    total = sum(duration(c) for c in clips); n = len(clips)
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for c in clips: cmd += ["-i", c]
    # nối hình + tiếng của các cảnh; tiếng đổi sang stereo để trộn với nhạc
    flt = "".join(f"[{i}:v][{i}:a]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][talk];[talk]aformat=channel_layouts=stereo[talk2]"
    if "--no-music" in sys.argv:
        flt += ";[talk2]anull[a]"
    else:
        gain = MUSIC_LUFS - loudness(MUSIC)                           # tăng/giảm bao nhiêu dB để nhạc về đúng MUSIC_LUFS
        cmd += ["-stream_loop", "-1", "-i", MUSIC]                    # lặp nhạc vô hạn, cắt đúng bằng độ dài video ở dưới
        flt += (f";[{n}:a]aformat=channel_layouts=stereo,volume={gain:.1f}dB,atrim=0:{total:.3f},"
                f"afade=t=in:d={FADE_IN},afade=t=out:st={total - FADE_OUT:.3f}:d={FADE_OUT}[bed]"
                f";[talk2][bed]amix=inputs=2:normalize=0:duration=first[a]")
        print(f"Nhạc nền: {MUSIC}, chỉnh {gain:+.1f} dB → {MUSIC_LUFS} LUFS")
    cmd += ["-filter_complex", flt, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
            "-c:a", "aac", "-b:a", "192k", out]
    subprocess.run(cmd, check=True)
    n_sub = merge_srt(names, [duration(c) for c in clips], os.path.splitext(out)[0] + ".srt")
    print(f"OK {os.path.relpath(out, ROOT)}: {n} cảnh, {total:.1f}s ({int(total // 60)}:{total % 60:04.1f}) + .srt ({n_sub} đoạn phụ đề)")


if __name__ == "__main__":
    main()
