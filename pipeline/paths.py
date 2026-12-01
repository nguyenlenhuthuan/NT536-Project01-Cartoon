# pipeline/paths.py – MỌI đường dẫn thư mục của dự án khai báo ở một chỗ.
# Các file khác chỉ `from paths import ...`, không tự ghép đường dẫn → đổi cấu trúc thư mục thì chỉ sửa file này.
#
#   project1/
#   ├── pipeline/   thư viện dùng chung + công cụ của từng bước (file này nằm ở đây)
#   ├── scenes/     mỗi cảnh của video 1 file
#   ├── assets/     tài nguyên đầu vào: sheets/ (ảnh gốc) → parts/ (mảnh đã cắt), voice/, sfx/, music/, fonts/
#   ├── docs/       kịch bản
#   ├── legacy/     bản demo đầu tiên (không thuộc dây chuyền)
#   └── output/     kết quả: clips/ (từng cảnh) + video cuối
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # thư mục gốc của dự án
PIPELINE = os.path.join(ROOT, "pipeline")
SCENES_DIR = os.path.join(ROOT, "scenes")

ASSETS = os.path.join(ROOT, "assets")
SHEETS = os.path.join(ASSETS, "sheets")        # ảnh gốc nền trắng (ChatGPT vẽ): nhân vật, phụ kiện, đồ vật, nền
PARTS = os.path.join(ASSETS, "parts")          # các mảnh PNG trong suốt do cut.py cắt ra từ sheets/
VOICE = os.path.join(ASSETS, "voice")          # giọng đọc: <cảnh>_goc.mp3 (file TTS) → <cảnh>_01.wav … (từng câu)
SFX = os.path.join(ASSETS, "sfx")              # hiệu ứng tiếng
MUSIC = os.path.join(ASSETS, "music")          # nhạc nền
FONTS = os.path.join(ASSETS, "fonts")          # font chữ Be Vietnam Pro
SHEETS_YAML = os.path.join(PIPELINE, "sheets.yaml")     # khai báo cách cắt từng sheet

OUTPUT = os.path.join(ROOT, "output")
CLIPS = os.path.join(OUTPUT, "clips")          # video từng cảnh: 01_intro.mp4 … 16_ket.mp4 (+ .srt, _tile.png)
FINAL = os.path.join(OUTPUT, "final-uit-12-nganh.mp4")  # video hoàn chỉnh (ghep.py xuất ra)
