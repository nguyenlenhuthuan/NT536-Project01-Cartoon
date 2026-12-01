<div align="center">

# 12 ngành UIT – ra trường ngồi ghế nào?

**Video hoạt hình giới thiệu 12 ngành của Trường ĐH Công nghệ Thông tin (UIT) và các vị trí việc làm – dựng hoàn toàn bằng Python.**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?logo=opencv&logoColor=white)
![Pillow](https://img.shields.io/badge/Pillow-cutout%20rig-F2C94C)
![NumPy](https://img.shields.io/badge/NumPy-013243?logo=numpy&logoColor=white)
![FFmpeg](https://img.shields.io/badge/FFmpeg-H.264%20%2B%20AAC-007808?logo=ffmpeg&logoColor=white)

1920×1080 · 30 fps · 9 phút 38 giây · 16 cảnh · ~4.700 dòng Python

### ▶ [Xem / tải video hoàn chỉnh](https://github.com/nguyenlenhuthuan/NT536-Project01-Cartoon/releases/latest)

![Một số khung hình trong video](docs/images/screenshots.jpg)

</div>

## Giới thiệu

Đây là **Project 1 môn Công nghệ Truyền thông đa phương tiện** (UIT). Sản phẩm là một video explainer kiểu cartoon:
nhân vật Alex dẫn người xem đi qua 12 ngành của trường, chia thành 5 "hội", mỗi ngành nói ba thứ – *học gì, ra trường ngồi ghế nào,
cái ghế đó mỗi ngày làm gì*.

Điểm chính của dự án: **không dùng phần mềm dựng hoạt hình**. Hình vẽ tay (nhân vật, phụ kiện, phông nền) và giọng đọc chỉ là
nguyên liệu; mọi thứ còn lại do code trong kho này tạo ra:

- ghép nhân vật từ các mảnh rời và điều khiển như con rối (*cutout animation*);
- nhép miệng theo giọng đọc, biểu cảm và cử chỉ theo từng câu thoại;
- chữ, thẻ nội dung, biểu đồ trên màn hình;
- chuyển cảnh, hiệu ứng, phụ đề, trộn tiếng và xuất video.

| Chuyển cảnh "quẹt tay" đổi nền + đổi phụ kiện | Chi tiết phụ chạy theo đúng câu thoại |
|:---:|:---:|
| ![Chuyển cảnh quẹt tay](docs/images/chuyen_canh.gif) | ![Chổi gom dữ liệu bẩn thành bảng sạch](docs/images/chi_tiet_phu.gif) |

## Mô hình: dây chuyền 4 bước

```mermaid
flowchart LR
    A["assets/sheets/*.png<br/>ảnh vẽ nền trắng"] -->|"1 · cut"| B["assets/parts/*.png<br/>mảnh trong suốt"]
    C["assets/voice/*_goc.mp3<br/>giọng đọc cả cảnh"] -->|"2 · voice"| D["*_NN.wav<br/>từng câu, đã chuẩn hoá"]
    B --> E
    D --> E
    S["scenes/*.py<br/>kịch bản + bố cục"] --> E{{"3 · scenes<br/>dựng hoạt hình"}}
    E --> F["output/clips/NN_*.mp4<br/>16 cảnh + phụ đề"]
    F -->|"4 · ghep"| G["output/final-uit-12-nganh.mp4<br/>+ nhạc nền + .srt"]
```

| Bước | File | Kỹ thuật chính |
|---|---|---|
| **1 · cut** | `pipeline/cut.py`, `sheets.yaml` | Tách nền trắng bằng flood fill từ mép ảnh (giữ vùng trắng kín như mắt, cửa sổ), gom nét bằng dilate + connected components, đặt tên mảnh theo cấu hình YAML |
| **2 · voice** | `pipeline/voice.py` | Chuẩn hoá độ to EBU R128 (−16 LUFS), đo RMS từng khung 10 ms để tìm quãng có tiếng, cắt file TTS thành từng câu |
| **3 · scenes** | `scenes/*.py` + `pipeline/rig.py`, `scenelib.py`, `nganh.py` | Rig cutout có điểm xoay (vai, cổ, hông), dòng thời gian lấy từ voice, nhép miệng theo quãng có tiếng, nguyên tắc hoạt hình (lấy đà, co giãn, vệt nhoè chuyển động, rung máy) |
| **4 · ghep** | `pipeline/ghep.py` | Nối clip bằng FFmpeg, trộn nhạc nền thấp hơn giọng 15 dB, gộp phụ đề `.srt` |

Mọi bước đều **dựng lại được y nguyên**: chạy lại cho ra đúng từng điểm ảnh và từng mẫu âm thanh.

## Bắt đầu nhanh

```bash
brew install ffmpeg                       # macOS
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

python3 build.py                          # cả dây chuyền, ~15 phút trên Apple M4
```

Các lệnh hay dùng:

```bash
python3 build.py scenes ghep              # dựng lại 16 cảnh rồi ghép
python3 build.py scenes --only ktpm,httt  # chỉ dựng lại vài cảnh
python3 scenes/ktpm.py --still 3,12       # xuất khung hình tĩnh ở giây 3 và 12 (chỉnh bố cục, không dựng video)
python3 scenes/ktpm.py --lines 1-2        # chỉ dựng câu 1–2 của cảnh
python3 pipeline/check_parts.py           # ảnh soi các mảnh sau khi cắt
python3 pipeline/voice.py ktpm --line 2 doc_lai.mp3   # thay riêng một câu bằng file đọc lại
```

> **Lưu ý về âm thanh.** Hiệu ứng tiếng và nhạc nền lấy từ mixkit.co. Giấy phép của họ cho dùng trong video nhưng không cho
> phát tán lại các file gốc, nên chúng không nằm trong kho này. Muốn dựng lại, tải theo danh sách link trong
> [`assets/sfx/NGUON.txt`](assets/sfx/NGUON.txt) vào `assets/sfx/` và `assets/music/`.

## Cấu trúc thư mục

```
├── build.py              chạy cả dây chuyền hoặc từng bước
├── pipeline/             thư viện dùng chung + công cụ của từng bước
│   ├── paths.py          mọi đường dẫn thư mục, khai báo một chỗ
│   ├── cut.py            bước 1 – cắt sheet thành mảnh (cấu hình: sheets.yaml)
│   ├── check_parts.py    ảnh kiểm tra các mảnh đã cắt
│   ├── voice.py          bước 2 – tách voice theo câu; đọc, ghi, trộn âm thanh
│   ├── rig.py            nhân vật: ghép mảnh, xoay tay quanh vai, biểu cảm, nhép miệng, phụ kiện
│   ├── scenelib.py       khung cảnh: dòng thời gian, phụ đề, dáng tay, hiệu ứng, chuyển cảnh, vòng dựng hình
│   ├── nganh.py          khung riêng cho 12 cảnh ngành: bảng nội dung, thẻ việc làm, đồ cầm tay, chi tiết phụ
│   └── ghep.py           bước 4 – nối cảnh, nhạc nền, gộp phụ đề
├── scenes/               bước 3 – mỗi cảnh một file
│   ├── intro.py  ban_do.py             mở đầu · bản đồ 12 ngành chia 5 hội
│   ├── ktpm.py  httt.py  cntt.py       hội viết phần mềm
│   ├── khmt.py  ttnt.py  khdl.py       hội dữ liệu & AI
│   ├── mmt.py   attt.py                hội hạ tầng & bảo mật
│   ├── ktmt.py  tkvm.py                hội phần cứng
│   ├── tmdt.py  ttdpt.py               hội kinh doanh & sáng tạo
│   └── luu_y.py  ket.py                lưu ý · kết
├── assets/
│   ├── sheets/           ảnh gốc nền trắng: nhân vật, phụ kiện (acc_*), đồ vật (props_*), phông nền (bg_*)
│   ├── parts/            mảnh PNG trong suốt – sinh ra ở bước 1
│   ├── voice/            *_goc.mp3 = giọng đọc gốc · *_NN.wav = từng câu, sinh ra ở bước 2
│   ├── sfx/  music/      hiệu ứng tiếng, nhạc nền
│   └── fonts/            Be Vietnam Pro
├── docs/                 kịch bản tổng thể, ảnh minh hoạ
├── legacy/               bản demo đầu tiên của rig (tư liệu)
└── output/               clips/NN_<cảnh>.mp4 và video cuối – sinh ra khi dựng
```

## Một cảnh được viết thế nào

Mỗi file trong `scenes/` chủ yếu là **dữ liệu**; phần máy móc nằm trong `pipeline/`.

```python
SCRIPT = [   # mỗi dòng = 1 câu thoại: biểu cảm, dáng tay (đổi được giữa câu), lời – cũng là phụ đề
    dict(id=2, head=[("grin", 0.0), ("wink", 0.75)], arm=[("point_screen", 0.0), ("hang", 0.45)],
         text="Ra trường phổ biến nhất là Developer. Frontend lo cái bạn nhìn thấy, ..."),
]

class KTPM(NganhScene):
    NAME, VOICE, BG = "03_ktpm", "ktpm", "bg_office_clean"     # tên clip xuất ra · giọng đọc · phông nền
    ENTER, EXIT, NEXT = "land", "swipe", HTTT                  # vào cảnh: đáp đất · ra cảnh: quẹt tay sang cảnh kế
    LOOKS = [dict(head=[HEADPHONES])]                          # phụ kiện của ngành
    BOARD = [dict(line=2, kind="job", title="Developer", desc="Viết ra cái app: Frontend, Backend, Mobile")]
```

- **Thời lượng** từng câu lấy từ file voice; không phải canh giờ bằng tay.
- **Miệng** chỉ nhép khi đang có tiếng; chỗ ngắt giọng thì khép lại.
- **Nội dung trên bảng** bật ra đúng lúc chữ tương ứng được đọc (mốc tính theo số âm tiết, bám vào chỗ ngắt giọng).
- **Chuyển cảnh** được dựng sẵn ở hai đầu clip, nên chỉ cần đặt các clip sát nhau là liền mạch.

## Nguồn tài nguyên

| Thành phần | Nguồn |
|---|---|
| Hình vẽ nhân vật, phụ kiện, phông nền | Tạo bằng ChatGPT (image generation) theo prompt của người làm, sau đó cắt và dựng bằng code |
| Giọng đọc | Text-to-speech (vbee.vn) |
| Hiệu ứng tiếng, nhạc nền | mixkit.co – Mixkit Free License, chi tiết từng file trong [`assets/sfx/NGUON.txt`](assets/sfx/NGUON.txt) |
| Font chữ | Be Vietnam Pro – SIL Open Font License |
| Thông tin ngành và nghề nghiệp | Trang tuyển sinh và trang Phòng Đào tạo của UIT |

## Tác giả

[nguyenlenhuthuan](https://github.com/nguyenlenhuthuan) – sinh viên ngành Mạng máy tính & Truyền thông dữ liệu, UIT.
