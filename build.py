# build.py – Chạy cả dây chuyền dựng video bằng 1 lệnh (từ thư mục gốc dự án, đã bật venv).
#
#   python3 build.py                 → chạy đủ 4 bước: cut → voice → scenes → ghep
#   python3 build.py scenes ghep     → chỉ chạy các bước nêu tên (theo đúng thứ tự dây chuyền)
#   python3 build.py scenes --only ktpm,httt     → chỉ dựng lại vài cảnh
#   python3 build.py scenes --jobs 4             → dựng 4 cảnh song song (mặc định 6)
#
# Dây chuyền:
#   1. cut     assets/sheets/*.png (ảnh nền trắng do ChatGPT vẽ)  →  assets/parts/*.png (mảnh trong suốt)      [pipeline/cut.py]
#   2. voice   assets/voice/<cảnh>_goc.mp3 (file TTS của cả cảnh)  →  <cảnh>_01.wav … (từng câu, đã chuẩn hoá)   [pipeline/voice.py]
#   3. scenes  scenes/<cảnh>.py dựng hoạt hình + ghép voice + hiệu ứng tiếng  →  output/clips/NN_<cảnh>.mp4 + .srt
#   4. ghep    nối 16 clip + nhạc nền  →  output/final-uit-12-nganh.mp4 + .srt                                  [pipeline/ghep.py]
import os, subprocess, sys, time

ROOT = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable                       # đúng trình Python đang chạy file này (Python trong venv)

# Thứ tự 16 cảnh trong video = tên file trong scenes/
SCENES = ["intro", "ban_do",
          "ktpm", "httt", "cntt",         # hội viết phần mềm
          "khmt", "ttnt", "khdl",         # hội dữ liệu & AI
          "mmt", "attt",                  # hội hạ tầng & bảo mật
          "ktmt", "tkvm",                 # hội phần cứng
          "tmdt", "ttdpt",                # hội kinh doanh & sáng tạo
          "luu_y", "ket"]

# Bước voice: đoạn nào trong file TTS KHÔNG thuộc kịch bản thì bỏ (--drop) – đó là câu giới thiệu trang TTS tự chèn ở cuối file.
VOICE_DROP = {"intro": 8, "httt": 6, "khmt": 6, "khdl": 6, "attt": 7, "tmdt": 7, "ket": 4}
# Các câu máy đọc sai đã được đọc lại riêng (file assets/voice/<cảnh>_<NN>_sua.mp3) → thay vào sau khi tách: (cảnh, số câu)
VOICE_FIX = [("ktpm", 2), ("httt", 2), ("cntt", 3), ("cntt", 4)]       # "Developer" / "dev" bị đọc sai ở bản TTS đầu


def run(*cmd):
    """Chạy 1 lệnh trong thư mục gốc dự án, in lệnh ra cho dễ theo dõi; lệnh lỗi thì dừng cả dây chuyền."""
    print("\n$ " + " ".join(os.path.relpath(c, ROOT) if os.path.isabs(c) and c.startswith(ROOT) else c for c in cmd), flush=True)
    subprocess.run(cmd, cwd=ROOT, check=True)


def step_cut():
    run(PY, "pipeline/cut.py")


def step_voice(only):
    for sc in only:
        run(PY, "pipeline/voice.py", sc, *(["--drop", str(VOICE_DROP[sc])] if sc in VOICE_DROP else []))
    for sc, line in VOICE_FIX:
        if sc in only:
            run(PY, "pipeline/voice.py", sc, "--line", str(line), f"assets/voice/{sc}_{line:02d}_sua.mp3")


def step_scenes(only, jobs):
    """Dựng các cảnh, mỗi lượt `jobs` cảnh chạy song song (mỗi cảnh là 1 tiến trình riêng, ghi log vào output/clips/_log/)."""
    log_dir = os.path.join(ROOT, "output", "clips", "_log"); os.makedirs(log_dir, exist_ok=True)
    t0 = time.time()
    for i in range(0, len(only), jobs):
        batch = only[i:i + jobs]
        print(f"\nDựng song song: {', '.join(batch)}", flush=True)
        procs = [(sc, subprocess.Popen([PY, f"scenes/{sc}.py"], cwd=ROOT, stdout=open(os.path.join(log_dir, sc + ".log"), "w"),
                                       stderr=subprocess.STDOUT)) for sc in batch]
        for sc, p in procs:
            if p.wait() != 0:
                sys.exit(f"LỖI khi dựng cảnh {sc} – xem output/clips/_log/{sc}.log")
            print(f"  xong {sc}  ({time.time() - t0:.0f}s)", flush=True)


def step_ghep():
    run(PY, "pipeline/ghep.py")


if __name__ == "__main__":
    args = sys.argv[1:]; only, jobs, steps = SCENES, 6, []
    while args:
        a = args.pop(0)
        if a == "--only":
            wanted = args.pop(0).split(","); only = [s for s in SCENES if s in wanted]      # giữ đúng thứ tự trong video
        elif a == "--jobs": jobs = int(args.pop(0))
        elif a in ("cut", "voice", "scenes", "ghep"): steps.append(a)
        else: sys.exit(f"Không hiểu tham số {a!r}. Các bước: cut voice scenes ghep; tuỳ chọn: --only a,b  --jobs N")
    steps = steps or ["cut", "voice", "scenes", "ghep"]
    if "cut" in steps: step_cut()
    if "voice" in steps: step_voice(only)
    if "scenes" in steps: step_scenes(only, jobs)
    if "ghep" in steps: step_ghep()
    print("\nXONG:", ", ".join(s for s in ("cut", "voice", "scenes", "ghep") if s in steps))
