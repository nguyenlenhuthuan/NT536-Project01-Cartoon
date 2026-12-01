# kich_ban/build.py – KỊCH BẢN TỔNG THỂ của video (dữ liệu ở mục 1) + dựng trang HTML để đọc và duyệt (mục 3).
#
# Chạy (từ thư mục dự án, đã bật venv):
#   python3 docs/kich_ban/build.py        → kich_ban/kich_ban_<VERSION>.html  (mở bằng trình duyệt)
#
# Mỗi câu thoại viết theo đúng kiểu bảng SCRIPT của scenes/intro.py: (mặt, tay, thứ hiện trên màn hình, lời thoại).
# Thời lượng: cảnh đã có voice (INTRO) lấy độ dài voice thật; cảnh chưa có voice ước theo TỐC ĐỘ ĐỌC ĐO ĐƯỢC từ voice INTRO
# (giây mỗi âm tiết) + 0.4s nghỉ cuối câu. Chưa có voice nào thì dùng công thức tạm của intro.py (0.27s mỗi âm tiết).
# Mục tiêu của người làm: cả video DƯỚI 10 PHÚT.
import html, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))      # docs/kich_ban → gốc dự án
sys.path.insert(0, os.path.join(ROOT, "scenes")); sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import intro                                  # lấy nguyên 7 câu INTRO đã dựng + hằng số thời gian (SYL, PAUSE)

VERSION = "v3"
TARGET = 600                                   # mục tiêu: cả video dưới 10 phút (giây)
T_SCENE, T_GROUP = 1.0, 2.0                    # giây chuyển cảnh: thẻ tên ngành bật lên / thẻ tên nhóm

# ===================== 1. KỊCH BẢN =====================
# Nhóm ngành: số → (tên nhóm, lớp màu trong trang HTML)
GROUPS = {
    0: ("Mở đầu & kết", "g0"),
    1: ("Hội viết phần mềm", "g1"),
    2: ("Hội dữ liệu & AI", "g2"),
    3: ("Hội hạ tầng & bảo mật", "g3"),
    4: ("Hội phần cứng", "g4"),
    5: ("Hội kinh doanh & sáng tạo", "g5"),
}
SITE = "https://tuyensinh.uit.edu.vn/nganh-dao-tao/"

# Mỗi cảnh:
#   bg   = (tên nền, mô tả)            wear = mũ / phụ kiện nhân vật đeo trong cảnh
#   have = mảnh ĐÃ CÓ trong parts/     need = thứ phải vẽ thêm
#   jobs = (tên job, làm gì, nguồn): nguồn "T" = trang tuyển sinh của trường có ghi, "TT" = bổ sung từ thực tế đi làm
#   lines = (mặt, tay, hiện trên màn hình, lời thoại). Tay có dấu * = dáng chưa có trong POSES (mảnh tay thì đã có).
SCENES = [
    dict(id="ban-do", group=0, name="Bản đồ 12 ngành", src=None,
         bg=("bg_classroom", "Lớp học: tường trơn, một bảng trắng to lệch bên phải, sàn gỗ. Alex đứng bên trái như thầy giáo. "
                             "12 thẻ tên ngành bật ra trên bảng rồi tự gom thành 5 cụm màu, mỗi cụm một nhãn nhóm."),
         wear="Áo polo như INTRO, đeo kính tròn, tay cầm que chỉ.",
         have=["fx_sparkles", "fx_speedlines", "fx_puff"],
         need=["bg_classroom (lớp học có bảng trắng trống)", "acc_teacher (kính tròn, tay cầm que chỉ, que chỉ rời, ghế xoay)",
               "12 thẻ tên ngành + nhãn 5 hội (vẽ bằng code như thẻ 12 NGÀNH)"],
         jobs=[],
         lines=[
             ("grin", "pointer*", "12 thẻ ngành gom thành 5 cụm",
              "Mười hai ngành nghe thì nhiều, nhưng gom lại chỉ có năm hội thôi. Hội viết phần mềm, hội dữ liệu với AI, "
              "hội hạ tầng với bảo mật, hội phần cứng, và hội kinh doanh sáng tạo."),
             ("wink", "point_viewer", "3 gạch đầu dòng: Học gì · Ghế nào · Làm gì",
              "Luật chơi: mỗi ngành mình nói ba thứ. Học cái gì, ra trường ngồi ghế nào, và cái ghế đó mỗi ngày làm gì. "
              "Nhanh, gọn, không chèn quảng cáo điện thoại. Rồi, vô!"),
         ]),

    # ---------- NHÓM 1 ----------
    dict(id="ktpm", group=1, name="Kỹ thuật phần mềm", src=SITE + "nganh-ky-thuat-phan-mem",
         bg=("bg_office", "Văn phòng công ty phần mềm: bàn dài, màn hình đôi, bảng kanban dán giấy nhớ, cây cảnh sắp chết."),
         wear="Tai nghe chụp tai vắt cổ, tay cầm ly cà phê.",
         have=["it_headset", "it_coffee", "it_laptop", "it_bug", "it_phone"], need=["bg_office", "bảng kanban"],
         jobs=[("Developer (Frontend / Backend / Mobile)", "Viết ra cái app: phần bạn nhìn thấy, phần chạy ngầm phía sau, và bản trên điện thoại.", "T"),
               ("QA / Tester", "Tìm lỗi trước khi người dùng tìm ra: viết kịch bản test, thử, ghi lại bằng chứng.", "TT"),
               ("Game Developer", "Lập trình game. UIT có hẳn hướng Phát triển Game trong ngành này.", "T"),
               ("Tech Lead", "Dẫn dắt kỹ thuật cho cả nhóm: chốt cách làm, review code, gỡ chỗ kẹt.", "TT")],
         lines=[
             ("grin", "wave", "Thẻ tên ngành",
              "Mở màn là Kỹ thuật phần mềm, ngành đông dân nhất làng. Học đủ một vòng đời của cái app: phân tích, thiết kế, viết code, "
              "kiểm thử, rồi nuôi nó tới già."),
             ("neutral", "point_building", "Thẻ job: Developer + it_laptop",
              "Ra trường phổ biến nhất là Developer. Frontend lo cái bạn nhìn thấy, Backend lo cái bạn không thấy mà sập là biết liền, "
              "Mobile thì lo cái app trong điện thoại bạn."),
             ("think", "think", "Thẻ job: QA / Tester + it_bug",
              "Kế bên là QA, hay Tester: nghề được trả lương để bắt lỗi người khác. Nghe sướng, nhưng phải bắt có tâm, có bằng chứng, "
              "có kịch bản test đàng hoàng."),
             ("grin", "yeah", "Thẻ job: Game Developer + fx_sparkles",
              "UIT còn có hẳn hướng Phát triển Game. Tức là có người đi làm mà sếp hỏi chơi game chưa em, là hỏi thiệt."),
             ("wink", "hang", "Thẻ job: Tech Lead + it_coffee",
              "Lên vài năm thì thành Tech Lead: code ít lại, họp nhiều lên, và bắt đầu nói câu để anh review cái này."),
         ]),
    dict(id="httt", group=1, name="Hệ thống thông tin", src=SITE + "nganh-he-thong-thong-tin",
         bg=("bg_meeting", "Phòng họp: bảng trắng vẽ sơ đồ quy trình rối như mì, màn chiếu, bàn họp."),
         wear="Cà vạt + thẻ nhân viên đeo cổ.",
         have=["it_books", "it_laptop", "fx_question", "fx_speech_bubble"], need=["bg_meeting", "cà vạt + thẻ nhân viên", "tủ hồ sơ / trụ cơ sở dữ liệu"],
         jobs=[("Business Analyst (BA)", "Hỏi yêu cầu, vẽ quy trình, viết tài liệu để đội dev làm đúng cái khách cần.", "T"),
               ("Database Administrator (DBA)", "Giữ kho dữ liệu của công ty: tối ưu khi chậm, sao lưu, phục hồi khi có chuyện.", "T"),
               ("Tư vấn triển khai ERP", "Đưa phần mềm quản lý tổng thể về doanh nghiệp, chỉnh cho hợp, rồi dạy mọi người dùng.", "TT"),
               ("Quản lý dự án / CIO", "Lo tiến độ, con người, ngân sách của dự án; CIO là giám đốc công nghệ thông tin.", "T")],
         lines=[
             ("neutral", "spread", "2 bong bóng thoại cãi nhau + fx_question",
              "Hệ thống thông tin là ngành đứng giữa hai thế giới. Một bên là dân kinh doanh nói anh cần cái hệ thống nó thông minh thông minh. "
              "Bên kia là dân code hỏi lại: thông minh là sao anh?"),
             ("grin", "point_building", "Thẻ job: Business Analyst",
              "Người phiên dịch giữa hai bên gọi là Business Analyst, BA. Đi hỏi yêu cầu, vẽ quy trình, viết tài liệu, "
              "để dev làm đúng cái khách cần chứ không phải cái khách nói."),
             ("think", "think", "Thẻ job: DBA + trụ cơ sở dữ liệu",
              "Thứ hai là Database Administrator, người giữ kho dữ liệu của công ty. Dữ liệu chạy chậm thì tối ưu. "
              "Dữ liệu mất thì cầu trời là hôm qua đã sao lưu."),
             ("neutral", "point_building", "Thẻ job: Tư vấn triển khai ERP",
              "Thứ ba là tư vấn triển khai ERP: đem một phần mềm quản lý to đùng về cho doanh nghiệp, rồi dạy cả công ty xài. "
              "Kiên nhẫn là kỹ năng chính."),
             ("wink", "hang", "Thẻ job: Quản lý dự án / CIO + it_phone reo",
              "Đi đủ lâu thì lên quản lý dự án, hoặc CIO, giám đốc công nghệ thông tin. Lúc đó hệ thống sập không phải bạn sửa, "
              "nhưng bạn là người bị gọi."),
         ]),
    dict(id="cntt", group=1, name="Công nghệ thông tin", src=SITE + "nganh-cong-nghe-thong-tin",
         bg=("bg_office", "Dùng lại văn phòng, đổi góc máy; nửa sau thêm poster núi Phú Sĩ và đèn lồng cho đoạn Việt Nhật."),
         wear="Thắt lưng đồ nghề đa năng; đoạn Việt Nhật đổi sang băng đô Nhật.",
         have=["it_laptop", "it_phone", "it_server", "it_books", "fx_sweat"], need=["thắt lưng đồ nghề", "băng đô Nhật", "poster Phú Sĩ + đèn lồng"],
         jobs=[("Web / App Developer", "Làm web, app, nền tảng số cho doanh nghiệp.", "T"),
               ("Triển khai & vận hành hệ thống", "Cài đặt, tích hợp, giữ cho hệ thống thông tin của tổ chức chạy ổn.", "T"),
               ("Tư vấn giải pháp", "Nghe bài toán của khách, đề xuất nên dùng công nghệ gì, điều phối dự án.", "T"),
               ("Kỹ sư cầu nối (BrSE)", "Chương trình Việt Nhật: đứng giữa khách Nhật và đội dev Việt, dịch cả ngôn ngữ lẫn yêu cầu.", "TT")],
         lines=[
             ("grin", "spread", "Thẻ tên ngành + 5 icon: code, dữ liệu, mạng, khoá, AI",
              "Công nghệ thông tin, cái tên nghe chung chung nhất trường, và đúng là nó chung thiệt: lập trình, cơ sở dữ liệu, mạng, bảo mật, AI, "
              "mỗi thứ một ít."),
             ("neutral", "point_building", "3 thẻ job bật lần lượt",
              "Nhờ vậy ra trường rất linh hoạt: làm web, làm app, triển khai và vận hành hệ thống cho doanh nghiệp, hoặc làm tư vấn giải pháp, "
              "tức là người nghe khách than rồi chỉ ra nên xài cái gì."),
             ("surprised", "spread", "Đổi băng đô Nhật + poster Phú Sĩ; thẻ job: BrSE",
              "Điểm đặc biệt là chương trình Việt Nhật: học IT kèm tiếng Nhật. Ra trường làm kỹ sư cầu nối, đứng giữa khách Nhật và đội dev Việt."),
             ("nervous", "hang_shake", "fx_sweat",
              "Nghề này nghe rất sang, cho tới khi bạn phải dịch câu khách muốn đổi yêu cầu sao cho cả đội dev không khóc."),
         ]),

    # ---------- NHÓM 2 ----------
    dict(id="khmt", group=2, name="Khoa học máy tính", src=SITE + "nganh-khoa-hoc-may-tinh",
         bg=("bg_lab", "Phòng nghiên cứu: bảng đen kín công thức, kệ sách, cửa sổ nhìn ra sân trường."),
         wear="Kính gọng tròn, tay cầm phấn.",
         have=["it_books", "fx_bulb", "fx_thought_bubble", "it_gradcap"], need=["bg_lab", "kính gọng tròn", "viên phấn"],
         jobs=[("Research Engineer (R&D)", "Đọc nghiên cứu mới, thử nghiệm, biến ý tưởng thành thứ chạy được trong sản phẩm.", "T"),
               ("Kỹ sư giải pháp cho bài toán khó", "Làm phần lõi cần thuật toán: tìm kiếm, gợi ý, tối ưu, xử lý ảnh và ngôn ngữ.", "T"),
               ("Giảng viên / nghiên cứu viên", "Học tiếp sau đại học rồi nghiên cứu, giảng dạy ở trường và viện.", "T")],
         lines=[
             ("think", "think", "Thẻ tên ngành + fx_thought_bubble",
              "Khoa học máy tính là ngành hỏi tại sao nhiều nhất trường. Người ta xài thuật toán, còn ngành này ngồi nghĩ ra thuật toán."),
             ("neutral", "point_building", "Bảng đen: 4 nhánh rẽ",
              "Học nặng thuật toán với toán, rồi rẽ nhánh: trí tuệ nhân tạo, xử lý ngôn ngữ tự nhiên, thị giác máy tính."),
             ("grin", "point_building", "Thẻ job: Research Engineer + fx_bulb",
              "Ra trường, đường thứ nhất là vô phòng nghiên cứu phát triển của công ty, làm Research Engineer: biến bài báo khoa học thành thứ chạy được."),
             ("neutral", "spread", "Thẻ job: Kỹ sư giải pháp",
              "Đường thứ hai là làm kỹ sư cho mấy bài toán khó: tìm kiếm, gợi ý, tối ưu. Mấy chỗ mà code chạy được là chưa đủ, phải chạy nhanh."),
             ("wink", "hang", "Thẻ job: Giảng viên + it_gradcap",
              "Đường thứ ba là học lên thạc sĩ, tiến sĩ, rồi quay lại dạy tụi mình. Vòng tuần hoàn của tri thức."),
         ]),
    dict(id="ttnt", group=2, name="Trí tuệ nhân tạo", src=SITE + "nganh-tri-tue-nhan-tao",
         bg=("bg_lab", "Dùng lại phòng nghiên cứu, thay bảng đen bằng màn hình vẽ mạng nơ-ron; có một robot nhỏ đứng cạnh."),
         wear="Đứng cạnh robot nhỏ (robot bắt chước dáng tay của Alex).",
         have=["it_chip", "it_cloud_gear", "fx_sparkles", "fx_zzz", "fx_sweat"], need=["robot nhỏ", "màn hình mạng nơ-ron", "biểu đồ loss đi xuống"],
         jobs=[("AI / Machine Learning Engineer", "Gom và làm sạch dữ liệu, huấn luyện mô hình, đo xem nó đoán đúng tới đâu.", "T"),
               ("MLOps Engineer", "Đưa mô hình ra chạy thật, theo dõi, cập nhật khi nó bắt đầu đoán sai.", "T"),
               ("Kỹ sư NLP / Computer Vision", "Chuyên ngôn ngữ hoặc hình ảnh: chatbot, dịch máy, camera nhận diện.", "T")],
         lines=[
             ("surprised", "spread", "Thẻ tên ngành + robot bật ra",
              "Trí tuệ nhân tạo, ngành hot tới mức phụ huynh cũng biết tên. Học máy học, học sâu, xử lý ngôn ngữ, thị giác máy tính. "
              "Nói gọn là dạy máy làm việc của người."),
             ("grin", "point_building", "Thẻ job: AI / ML Engineer + biểu đồ loss",
              "Nghề chính là AI Engineer, hay Machine Learning Engineer: gom dữ liệu, huấn luyện mô hình, rồi ngồi nhìn biểu đồ sai số đi xuống "
              "như nhìn con mình lớn."),
             ("tired", "hang", "Thanh tiến độ: 80% dọn dữ liệu",
              "Thực tế thì phần lớn thời gian là dọn dữ liệu. Phần còn lại là than về chuyện dọn dữ liệu."),
             ("neutral", "point_building", "Thẻ job: MLOps + Kỹ sư NLP / Computer Vision",
              "Có thêm MLOps: người đưa mô hình ra chạy thật, canh cho nó không ngáo sau ba tháng. Và kỹ sư chuyên ngôn ngữ hoặc hình ảnh, "
              "mấy bạn đứng sau chatbot với camera nhận diện."),
             ("wink", "point_viewer", "Robot giơ bảng: tự làm bài đi",
              "Và không, học AI không phải để AI làm bài giùm. Ít nhất là thầy cô mong vậy."),
         ]),
    dict(id="khdl", group=2, name="Khoa học dữ liệu", src=SITE + "nganh-khoa-hoc-du-lieu",
         bg=("bg_dataroom", "Phòng thám tử: tường dán biểu đồ, ghim và chỉ đỏ nối các con số, đèn bàn."),
         wear="Mũ thám tử + kính lúp.",
         have=["it_money", "it_server", "fx_exclaim", "fx_bulb"], need=["bg_dataroom", "mũ thám tử", "kính lúp", "3 biểu đồ (cột, đường, tròn)"],
         jobs=[("Data Analyst", "Trả lời câu hỏi kinh doanh bằng số liệu: truy vấn, làm báo cáo, vẽ biểu đồ.", "T"),
               ("Data Engineer", "Xây đường ống gom dữ liệu từ nhiều nguồn về một chỗ, sạch và đúng giờ.", "T"),
               ("Data Scientist", "Dựng mô hình dự đoán: khách nào sắp rời đi, món nào sắp hết hàng.", "T")],
         lines=[
             ("think", "think", "Thẻ tên ngành + kính lúp soi biểu đồ",
              "Khoa học dữ liệu: nghề thám tử, chỉ khác là hiện trường nằm trong một file Excel bốn triệu dòng."),
             ("grin", "point_building", "Thẻ job: Data Analyst + fx_exclaim",
              "Data Analyst là người trả lời câu hỏi của sếp bằng số liệu. Tháng này doanh thu tụt vì đâu? Vẽ biểu đồ ra, chỉ đúng thủ phạm."),
             ("neutral", "spread", "Thẻ job: Data Engineer + đường ống nối it_server",
              "Data Engineer thì xây đường ống: gom dữ liệu từ khắp nơi về một chỗ, sạch sẽ, đúng giờ. Không có bạn này thì hai bạn kia hết việc."),
             ("grin", "point_building", "Thẻ job: Data Scientist + quả cầu pha lê",
              "Data Scientist là người đoán tương lai có cơ sở: khách nào sắp bỏ đi, món nào sắp cháy hàng. Đoán trật thì gọi là mô hình cần cải thiện."),
             ("wink", "hang", "Hàng icon: ngân hàng, giỏ hàng, cột sóng",
              "Ngân hàng, sàn thương mại điện tử, nhà mạng đều cần. Chỗ nào có dữ liệu, chỗ đó có ghế."),
         ]),

    # ---------- NHÓM 3 ----------
    dict(id="mmt", group=3, name="Mạng máy tính & Truyền thông dữ liệu", src=SITE + "nganh-mang-may-tinh-truyen-thong-du-lieu",
         bg=("bg_server", "Phòng máy chủ: hai dãy tủ rack đèn nhấp nháy, máng cáp trên trần, sàn nâng."),
         wear="Mũ bảo hộ kỹ thuật, cuộn cáp mạng vắt vai. Đây là ngành của Alex nên cho đứng tự tin nhất.",
         have=["it_router", "it_server", "it_cable", "it_cloud_gear", "it_headset", "it_lock"], need=["bg_server", "mũ bảo hộ", "cuộn cáp vắt vai"],
         jobs=[("Network Engineer", "Thiết kế, cấu hình, vận hành hệ thống mạng cho công ty, ngân hàng, nhà mạng.", "T"),
               ("System Admin / Kỹ sư hạ tầng", "Nuôi dàn máy chủ: cài đặt, cập nhật, sao lưu, theo dõi suốt ngày đêm.", "T"),
               ("DevOps / Cloud Engineer", "Đưa hệ thống lên đám mây và tự động hoá việc đưa phần mềm ra chạy.", "TT"),
               ("IT Helpdesk", "Tuyến đầu hỗ trợ người dùng: máy tính, mạng, tài khoản, máy in.", "TT"),
               ("Security Engineer", "Học thêm bảo mật rồi rẽ sang giữ an toàn cho hệ thống mạng.", "TT")],
         lines=[
             ("grin", "yeah", "Thẻ tên ngành + fx_sparkles",
              "Tới ngành ruột của mình rồi: Mạng máy tính và Truyền thông dữ liệu. Tụi mình là mấy đứa lo cho internet của bạn chạy, "
              "và bị réo tên mỗi khi nó không chạy."),
             ("neutral", "point_building", "Thẻ job: Network Engineer + it_router",
              "Network Engineer: thiết kế, cấu hình hệ thống mạng cho công ty, ngân hàng, nhà mạng. Router, switch, tường lửa, và rất nhiều sợi cáp."),
             ("neutral", "spread", "Thẻ job: System Admin + it_server",
              "System Admin với kỹ sư hạ tầng: nuôi dàn máy chủ. Cài đặt, cập nhật, sao lưu, canh cho nó sống khoẻ hai mươi bốn trên bảy."),
             ("grin", "point_building", "Thẻ job: DevOps / Cloud + it_cloud_gear",
              "DevOps, Cloud Engineer: đưa mọi thứ lên mây rồi tự động hoá hết. Dev viết code xong, bấm một nút là lên sóng. "
              "Bấm lộn nút thì cả công ty biết."),
             ("tired", "phone*", "Thẻ job: IT Helpdesk + it_headset",
              "IT Helpdesk: tuyến đầu. Câu thần chú của nghề là anh chị thử tắt đi mở lại chưa ạ. Và đáng sợ là nó hiệu quả thiệt."),
             ("wink", "point_viewer", "Thẻ job: Security + it_lock, mũi tên chỉ sang cảnh sau",
              "Học thêm bảo mật thì rẽ qua Security được luôn. Mà cái đó để ngành kế bên kể."),
         ]),
    dict(id="attt", group=3, name="An toàn thông tin", src=SITE + "nganh-an-toan-thong-tin",
         bg=("bg_soc", "Phòng giám sát an ninh mạng: tối, một tường màn hình, bản đồ thế giới có các đường tấn công."),
         wear="Mũ trắng (chơi chữ white hat) + kính đen.",
         have=["it_lock", "it_shield", "it_bug", "it_trophy", "fx_exclaim", "fx_anger"], need=["bg_soc", "mũ trắng", "kính đen", "lá cờ flag"],
         jobs=[("Pentester", "Tấn công thử hệ thống theo hợp đồng để tìm lỗ hổng, rồi viết báo cáo cho bên kia vá.", "TT"),
               ("SOC Analyst", "Trực phòng giám sát, đọc cảnh báo, điều tra khi có dấu hiệu bất thường.", "TT"),
               ("Ứng cứu sự cố / Điều tra số", "Khi đã bị tấn công: khoanh vùng, dọn dẹp, lần dấu vết kẻ xâm nhập.", "T"),
               ("Kỹ sư bảo mật hệ thống", "Thiết kế và dựng hệ thống mạng an toàn cho cơ quan, doanh nghiệp.", "T")],
         lines=[
             ("wink", "hang", "Thẻ tên ngành + mũ trắng rơi xuống đầu",
              "An toàn thông tin: ngành duy nhất mà đi hack là được trả lương. Miễn là có hợp đồng."),
             ("grin", "point_building", "Thẻ job: Pentester + it_bug",
              "Pentester: được công ty thuê để tấn công chính công ty đó. Tìm ra lỗ hổng trước khi kẻ xấu tìm ra, rồi viết báo cáo cho người ta vá."),
             ("neutral", "spread", "Thẻ job: SOC Analyst + tường màn hình, fx_exclaim",
              "SOC Analyst: ngồi phòng giám sát, canh cảnh báo suốt ngày đêm. Giống bảo vệ toà nhà, nhưng toà nhà là hệ thống mạng."),
             ("think", "think", "Thẻ job: Ứng cứu sự cố + dấu chân trên sàn",
              "Ứng cứu sự cố với điều tra số: lỡ bị hack rồi thì ai vô dọn, lần theo dấu vết, tìm xem kẻ gian vô bằng cửa nào."),
             ("grin", "yeah", "it_trophy + lá cờ flag",
              "Sinh viên ngành này hay đi thi CTF, giải đấu hack có luật. Kiểu thể thao điện tử, nhưng chiến lợi phẩm là một dòng chữ gọi là flag."),
             ("nervous", "hang_shake", "it_shield",
              "Nghề này, hệ thống yên bình thì không ai nhớ tới bạn. Có biến thì ai cũng nhớ."),
         ]),

    # ---------- NHÓM 4 ----------
    dict(id="ktmt", group=4, name="Kỹ thuật máy tính", src=SITE + "nganh-ky-thuat-may-tinh",
         bg=("bg_workshop", "Xưởng điện tử: bàn thợ, bo mạch, mỏ hàn bốc khói, xe robot nhỏ chạy ngang."),
         wear="Kính bảo hộ đẩy lên trán, tay cầm mỏ hàn.",
         have=["it_chip", "it_cable", "it_laptop", "fx_puff", "fx_boom"], need=["bg_workshop", "kính bảo hộ", "mỏ hàn", "xe robot", "máy giặt / xe hơi tí hon"],
         jobs=[("Embedded Engineer (phần mềm nhúng)", "Viết chương trình chạy trong thiết bị: đồ gia dụng, xe hơi, máy công nghiệp, thiết bị y tế.", "T"),
               ("IoT Engineer", "Gắn cảm biến, nối mạng cho đồ vật, đưa dữ liệu về hệ thống.", "T"),
               ("Kỹ sư thiết kế bo mạch / Robot", "Thiết kế mạch điện tử, phần cứng, hệ thống robot.", "T")],
         lines=[
             ("grin", "spread", "Thẻ tên ngành + xe robot chạy ngang",
              "Kỹ thuật máy tính: nơi phần mềm gặp phần cứng. Dân ngành này viết code xong là có cái gì đó nhúc nhích ngoài đời thật."),
             ("neutral", "point_building", "Thẻ job: Embedded Engineer + máy giặt, xe hơi",
              "Nghề đông nhất là kỹ sư phần mềm nhúng: viết chương trình chạy trong máy giặt, xe hơi, máy đo huyết áp. "
              "Mấy thứ không có màn hình để hiện thông báo lỗi."),
             ("grin", "point_building", "Thẻ job: IoT Engineer + sóng wifi",
              "Rồi kỹ sư IoT: gắn cảm biến, nối mạng cho đồ vật. Nhà thông minh, nông trại thông minh, cái gì cũng thông minh, trừ lúc mất wifi."),
             ("nervous", "hang_shake", "Thẻ job: Thiết kế bo mạch + fx_puff bốc khói",
              "Thích cứng hơn nữa thì thiết kế bo mạch, làm robot. Sai một dòng code thì sửa. Sai một đường mạch thì đặt in lại, rồi chờ hai tuần."),
             ("wink", "hang", "Alex giơ bo mạch lên",
              "Bù lại, lúc khoe sản phẩm, bạn cầm nó lên được. Dân phần mềm chỉ gửi được cái link."),
         ]),
    dict(id="tkvm", group=4, name="Thiết kế vi mạch", src=SITE + "nganh-thiet-ke-vi-mach",
         bg=("bg_cleanroom", "Phòng sạch: tường trắng, đèn vàng, một tấm wafer tròn lấp lánh trên bệ."),
         wear="Mũ trùm phòng sạch + khẩu trang kéo xuống cằm.",
         have=["it_chip", "it_bug", "fx_sparkles", "fx_sweat"], need=["bg_cleanroom", "mũ trùm phòng sạch", "tấm wafer", "bàn xếp hình linh kiện"],
         jobs=[("Kỹ sư thiết kế số (Digital Design)", "Mô tả mạch logic của con chip bằng ngôn ngữ mô tả phần cứng.", "T"),
               ("Kỹ sư kiểm chứng (Verification)", "Mô phỏng, thử đủ mọi tình huống để bắt lỗi trước khi sản xuất.", "T"),
               ("Kỹ sư Physical Design", "Sắp đặt và nối dây linh kiện trên miếng silicon sao cho vừa, nhanh, mát.", "T")],
         lines=[
             ("surprised", "spread", "Thẻ tên ngành + it_chip phóng to",
              "Thiết kế vi mạch, ngành mới và đang được nhắc tên rất nhiều. Làm ra con chip: thứ nhỏ bằng móng tay mà chứa hàng tỉ linh kiện."),
             ("grin", "point_building", "Thẻ job: Digital Design",
              "Kỹ sư thiết kế số viết ra mạch logic bằng code. Đúng rồi, phần cứng mà cũng viết bằng code. Chạy đâu cũng không thoát."),
             ("think", "think", "Thẻ job: Verification + it_bug",
              "Kỹ sư kiểm chứng: tìm lỗi trước khi đem chip đi sản xuất. Vì con chip lỗi mà đã ra lò thì không có bản cập nhật nào cứu nổi."),
             ("neutral", "point_building", "Thẻ job: Physical Design + bàn xếp hình",
              "Kỹ sư Physical Design: xếp hàng tỉ linh kiện đó lên một miếng silicon sao cho vừa chỗ, chạy nhanh, không nóng. Xếp hình cấp độ cuối."),
             ("nervous", "hang_shake", "Lịch đếm ngược: TAPE-OUT + fx_sweat",
              "Đặc sản của ngành là ngày tape-out: ngày chốt thiết kế gửi đi nhà máy. Trước ngày đó, cả đội không ai dám thở mạnh."),
         ]),

    # ---------- NHÓM 5 ----------
    dict(id="tmdt", group=5, name="Thương mại điện tử", src=SITE + "nganh-thuong-mai-dien-tu",
         bg=("bg_warehouse", "Kho hàng: kệ thùng carton, băng chuyền; một góc dựng điện thoại + đèn tròn để livestream."),
         wear="Nón lưỡi trai + tạp dề đóng hàng, tay ôm thùng carton.",
         have=["it_phone", "it_money", "it_laptop", "fx_heart", "fx_fire", "fx_zzz"], need=["bg_warehouse", "nón lưỡi trai + tạp dề", "thùng carton", "đèn tròn livestream"],
         jobs=[("Chuyên viên vận hành sàn", "Lo gian hàng, tồn kho, khuyến mãi, đơn hàng trên các sàn và website.", "TT"),
               ("Digital Marketing", "Chạy quảng cáo, làm SEO, đo hiệu quả từng chiến dịch.", "T"),
               ("Phân tích nghiệp vụ hệ thống bán hàng", "Thiết kế luồng mua hàng, thanh toán, giao nhận cho hệ thống online.", "T"),
               ("Tự kinh doanh online", "Mở shop của riêng mình. Trang tuyển sinh có ghi hẳn hướng này.", "T")],
         lines=[
             ("grin", "phone*", "Thẻ tên ngành + thông báo chốt đơn lúc 0 giờ",
              "Thương mại điện tử: ngành giải thích vì sao nửa đêm bạn vẫn chốt đơn."),
             ("neutral", "spread", "Chia đôi màn hình: Kinh doanh | Công nghệ",
              "Học một nửa kinh doanh, một nửa công nghệ: xây và vận hành hệ thống bán hàng online, phân tích khách hàng, marketing số."),
             ("tired", "hang", "Thẻ job: Vận hành sàn + lịch ngày đôi, fx_zzz",
              "Chuyên viên vận hành sàn: lo gian hàng, tồn kho, khuyến mãi, đơn hàng. Ngày đôi là ngày hội của bạn, và cũng là ngày bạn không ngủ."),
             ("think", "think", "Thẻ job: Digital Marketing + fx_fire",
              "Digital Marketing: chạy quảng cáo, làm SEO, đo từng cú click. Nghề mà câu em thấy cái này sẽ viral phải kèm theo số liệu."),
             ("grin", "point_building", "Thẻ job: Phân tích nghiệp vụ + đường đi của đơn hàng",
              "Phân tích nghiệp vụ: thiết kế cả luồng, từ lúc bạn bấm mua tới lúc shipper gọi em tới rồi nha."),
             ("wink", "hang", "Thẻ job: Tự kinh doanh + it_money",
              "Hoặc tự mở shop luôn. Cái này trường ghi hẳn trong mục cơ hội việc làm, mình không bịa."),
         ]),
    dict(id="ttdpt", group=5, name="Truyền thông đa phương tiện", src=SITE + "nganh-truyen-thong-da-phuong-tien",
         bg=("bg_studio", "Studio quay: phông xanh, hai đèn softbox, máy quay trên chân, bảng clap."),
         wear="Mũ beret, tay cầm bảng clap.",
         have=["it_phone", "it_laptop", "fx_notes", "fx_heart", "fx_sparkles"], need=["bg_studio", "mũ beret", "bảng clap", "máy quay", "bảng vẽ điện tử"],
         jobs=[("Thiết kế đa phương tiện", "Làm đồ hoạ, dựng video, làm hình ảnh cho game và sản phẩm số.", "T"),
               ("Chuyên viên nội dung số / mạng xã hội", "Lên chiến lược và sản xuất nội dung cho các kênh truyền thông.", "T"),
               ("Chuyên viên MarTech", "Dùng công cụ và dữ liệu để đo, hiểu khán giả và tối ưu chiến dịch.", "T")],
         lines=[
             ("surprised", "spread", "Thẻ tên ngành + bảng clap đập",
              "Và ngành em út: Truyền thông đa phương tiện. Trường công nghệ mà dạy làm truyền thông thì khác gì? "
              "Khác ở chỗ có code, có dữ liệu, có AI đi kèm."),
             ("grin", "point_building", "Thẻ job: Thiết kế đa phương tiện + bảng vẽ",
              "Hướng thiết kế: làm đồ hoạ, dựng video, làm hình cho game. Người biến một ý tưởng thành thứ người ta chịu dừng lại coi."),
             ("neutral", "phone*", "Thẻ job: Nội dung số + fx_heart bay lên",
              "Hướng nội dung số: lên chiến lược, sản xuất nội dung cho mạng xã hội. Đúng, có người được trả lương để lướt xu hướng, miễn là có báo cáo."),
             ("think", "think", "Thẻ job: MarTech + biểu đồ người xem tụt dần",
              "Hướng MarTech, công nghệ marketing: dùng công cụ với dữ liệu để biết ai đang coi, và coi tới giây thứ mấy thì bỏ."),
             ("wink", "point_viewer", "Lộ hậu trường: khung dây nhân vật + dòng code Python",
              "Nói đâu xa, mình học Mạng mà vẫn có môn Công nghệ Truyền thông đa phương tiện, và cái video này chính là bài tập môn đó, "
              "nhân vật cử động bằng code Python hẳn hoi. Thấy chưa, các ngành ở UIT ít nhiều đều dính nhau. "
              "Coi như vừa giới thiệu ngành, vừa nộp bài."),
         ]),

    # ---------- KẾT ----------
    dict(id="ket", group=0, name="Kết", src=None,
         bg=("bg_road (đã có)", "Quay lại sân trường của INTRO, trời ngả chiều: pha màu cam vào lớp trời."),
         wear="Áo polo như INTRO, không mũ.",
         have=["bg_road", "bld_tower", "cloud_1..3", "fx_sparkles", "fx_heart"], need=["không cần vẽ thêm"],
         jobs=[],
         lines=[
             ("neutral", "spread", "12 thẻ ngành bay về xếp thành hàng",
              "Rồi, mười hai ngành, mấy chục cái ghế. Nghe xong mà vẫn chưa biết chọn gì thì cũng bình thường. Hồi lớp mười hai mình cũng y chang vậy."),
             ("think", "think", "Một cái ghế xoay + đồng hồ 8 tiếng",
              "Mẹo nhỏ: đừng chọn theo tên ngành nghe kêu. Coi cái ghế nào làm bạn nghĩ ờ, ngồi đây tám tiếng một ngày chắc chịu được, "
              "rồi lần ngược lại ngành."),
             ("grin", "point_viewer", "Mũi tên nối chéo giữa các ngành",
              "Và nhớ là ngành chỉ là cửa vô. Dân Mạng đi làm lập trình, dân phần mềm rẽ qua dữ liệu, chuyện thường ngày ở huyện."),
             ("wink", "wave", "fx_sparkles + chữ UIT",
              "Mình là Alex. Hẹn gặp ở UIT, hoặc ở một cái ghế nào đó. Bái bai!"),
         ]),
]

# ===================== 2. TÍNH THỜI LƯỢNG =====================
# Từ tiếng Anh / viết tắt đọc không theo kiểu "1 chữ = 1 âm tiết" → ghi số âm tiết khi đọc.
SYL_FIX = dict(intro.SYL_FIX, ai=2, qa=2, ba=2, erp=3, cio=3, soc=1, ctf=3, iot=3, seo=3, mlops=3, devops=2, app=1, web=1, code=1,
               game=1, online=2, mobile=2, frontend=2, backend=2, excel=2, wifi=2, router=2, switch=1, flag=1, click=1, viral=2,
               link=1, shop=1, chip=1, silicon=3, test=1, python=2, chatbot=2, camera=3, internet=3, marketing=3, robot=2, dev=1,
               review=2, file=1, video=3, shipper=2, martech=2, database=3, machine=2, scientist=3, cloud=1, lead=1, tech=1)
SYL_FIX["tape-out"] = 2


def syllables(text):
    """Đếm âm tiết khi đọc: tiếng Việt mỗi chữ 1 âm tiết; chữ tiếng Anh thì đếm số cụm nguyên âm (ước lượng)."""
    n = 0
    for word in text.split():
        w = word.strip(".,!?:;'\"…()").lower()
        if not w or not any(c.isalnum() for c in w):
            continue
        if w in SYL_FIX:
            n += SYL_FIX[w]
        elif w.isascii() and len(w) >= 6:           # chữ không dấu, dài → coi là tiếng Anh
            groups, prev = 0, False
            for c in w:
                v = c in "aeiouy"
                groups += v and not prev; prev = v
            n += max(1, groups)
        else:
            n += 1
    return n


# Tốc độ đọc (giây mỗi âm tiết): đo từ các câu INTRO đã có voice = tổng độ dài voice / tổng số âm tiết.
# Chưa có voice nào → dùng số tạm của intro.py.
_voiced = [r for r in intro.build_timeline()[0] if r["clip"]]
SYL = round(sum(r["clip"].dur for r in _voiced) / sum(syllables(r["text"]) for r in _voiced), 3) if _voiced else intro.SYL


def line_dur(text):
    return round(syllables(text) * SYL + intro.PAUSE, 2)


def timeline():
    """Trả về danh sách cảnh kèm thời lượng và mốc bắt đầu: [(cảnh, [dur từng câu], dài, bắt đầu)], tổng."""
    rows, t = [], 0.0
    intro_rows, intro_total = intro.build_timeline()
    intro_scene = dict(id="intro", group=0, name="INTRO", src=None,
                       bg=("bg_road (đã có)", "Sân trường UIT: đồng cỏ, con đường dẫn vào toà nhà, 2 cây hai bên, mây bay."),
                       wear="Áo polo đen viền đỏ (trang phục gốc).", have=["bg_road", "bld_tower", "tree2_young", "tree2_round_small", "cloud_1..3",
                       "fx_bulb", "fx_qmark_excl", "fx_sparkles"], need=["không cần vẽ thêm"], jobs=[],
                       lines=[(r["head"] if isinstance(r["head"], str) else " → ".join(n for n, _ in r["head"]),
                               r["arm"] if isinstance(r["arm"], str) else " → ".join(n for n, _ in r["arm"]),
                               {None: "", "card": "Thẻ 12 NGÀNH · NHIỀU CHƯƠNG TRÌNH"}.get(r["prop"] if not isinstance(r["prop"], (list, tuple)) else None,
                                                                                         "fx / thẻ theo bảng SCRIPT của intro.py"),
                               r["text"]) for r in intro_rows])
    rows.append((intro_scene, [r["dur"] for r in intro_rows], intro_total, t)); t += intro_total
    prev_group = 0
    for sc in SCENES:
        durs = [line_dur(text) for *_, text in sc["lines"]]
        extra = T_SCENE + (T_GROUP if sc["group"] not in (0, prev_group) else 0)
        prev_group = sc["group"]
        total = round(sum(durs) + extra, 2)
        rows.append((sc, durs, total, t)); t += total
    return rows, t


# ===================== 3. DỰNG TRANG HTML =====================
E = html.escape
mmss = lambda s: f"{int(s // 60)}:{int(s % 60):02d}"

CSS = """
/* Bố cục: một cột đọc, mỗi cảnh là một khối gồm ghi chú dựng hình rồi tới bảng lời thoại. */
:root { --bg:#F2F6FA; --surface:#FFFFFF; --ink:#1E2D50; --muted:#5A6A8A; --line:#D3DDEA; --accent:#D8402F; --soft:#E8F0F8;
  --g0:#5A6A8A; --g1:#2468C4; --g2:#7A45B8; --g3:#0E7F86; --g4:#B25A12; --g5:#C2337A;
  --font:"Be Vietnam Pro", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; --mono:ui-monospace, "SF Mono", Menlo, Consolas, monospace; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --bg:#0F182C; --surface:#172443; --ink:#E7EDF9; --muted:#9FB0D2; --line:#2C3C66;
  --accent:#FF8272; --soft:#1E2E55; --g0:#9FB0D2; --g1:#7FB2FF; --g2:#C39BFF; --g3:#5FD3D9; --g4:#F2A65A; --g5:#FF8FC0; color-scheme: dark } }
:root[data-theme="dark"] { --bg:#0F182C; --surface:#172443; --ink:#E7EDF9; --muted:#9FB0D2; --line:#2C3C66;
  --accent:#FF8272; --soft:#1E2E55; --g0:#9FB0D2; --g1:#7FB2FF; --g2:#C39BFF; --g3:#5FD3D9; --g4:#F2A65A; --g5:#FF8FC0; color-scheme: dark }
body { background: var(--bg); color: var(--ink); font: 16px/1.6 var(--font); }
.wrap { max-width: 980px; margin: 0 auto; padding-block: 28px 64px; padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); display: flex; flex-direction: column; gap: 28px; }
h1 { font-size: 2rem; line-height: 1.2; font-weight: 800; margin: 0; text-wrap: balance; }
h2 { font-size: 1.35rem; line-height: 1.25; font-weight: 800; margin: 0; text-wrap: balance; }
h3 { font-size: .8rem; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: var(--muted); margin: 0 0 6px; }
p { margin: 0; max-width: 68ch; }
a { color: var(--g1); }
a:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.lead { color: var(--muted); }
.stats { display: flex; flex-wrap: wrap; gap: 10px 28px; }
.stat b { display: block; font-size: 1.6rem; font-weight: 800; color: var(--accent); font-variant-numeric: tabular-nums; line-height: 1.2; }
.stat span { font-size: .85rem; color: var(--muted); }
section { display: flex; flex-direction: column; gap: 14px; }
.panel { background: var(--surface); border: 1px solid var(--line); border-radius: 10px; padding: 18px 20px; display: flex; flex-direction: column; gap: 12px; }
ol, ul { margin: 0; padding-left: 1.2em; display: flex; flex-direction: column; gap: 6px; max-width: 72ch; }
.scroll { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; font-size: .93rem; }
th { text-align: left; font-size: .75rem; letter-spacing: .05em; text-transform: uppercase; color: var(--muted); font-weight: 700; padding: 6px 10px; border-bottom: 2px solid var(--line); white-space: nowrap; }
td { padding: 9px 10px; border-bottom: 1px solid var(--line); vertical-align: top; }
td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
.toc td:first-child { white-space: nowrap; }
.lines { min-width: 640px; }
.lines td.say { font-size: 1rem; min-width: 300px; }
.chip { display: inline-block; font: 500 .78rem/1.5 var(--mono); background: var(--soft); border-radius: 4px; padding: 0 6px; margin: 0 4px 3px 0; white-space: nowrap; }
.tag { display: inline-block; font-size: .75rem; font-weight: 700; letter-spacing: .04em; border-radius: 999px; padding: 2px 10px; border: 1.5px solid currentColor; }
.g0 { color: var(--g0) } .g1 { color: var(--g1) } .g2 { color: var(--g2) } .g3 { color: var(--g3) } .g4 { color: var(--g4) } .g5 { color: var(--g5) }
.scene { scroll-margin-top: 12px; }
.scene header { display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 12px; }
.scene header .time { margin-left: auto; font: 600 .9rem var(--mono); color: var(--muted); font-variant-numeric: tabular-nums; }
.meta { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px 22px; }
.meta > div { min-width: 0; }
.meta p { font-size: .93rem; }
.jobs { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 10px; }
.job { border-left: 3px solid currentColor; padding: 2px 0 2px 12px; min-width: 0; }
.job b { color: var(--ink); display: block; }
.job span { color: var(--ink); font-size: .9rem; }
.job i { font-style: normal; font: 600 .7rem var(--mono); color: var(--muted); }
.note { font-size: .9rem; color: var(--muted); }
"""


def scene_html(sc, durs, total, start):
    gname, gcls = GROUPS[sc["group"]]
    jobs = "".join(f'<div class="job {gcls}"><b>{E(t)}</b><span>{E(d)}</span> <i>{"trang tuyển sinh" if s == "T" else "thực tế"}</i></div>'
                   for t, d, s in sc["jobs"])
    rows = "".join(
        f'<tr><td class="num">{i}</td><td><span class="chip">{E(head)}</span><span class="chip">{E(arm)}</span></td>'
        f'<td>{E(show)}</td><td class="say">{E(text)}</td><td class="num">{d:.1f}</td></tr>'
        for i, ((head, arm, show, text), d) in enumerate(zip(sc["lines"], durs), 1))
    chips = lambda items: "".join(f'<span class="chip">{E(x)}</span>' for x in items)
    src = f'<p class="note">Nguồn nghề nghiệp: <a href="{E(sc["src"])}">{E(sc["src"].replace("https://", ""))}</a></p>' if sc["src"] else ""
    return f'''
<section class="scene panel" id="{sc["id"]}">
  <header><span class="tag {gcls}">{E(gname)}</span><h2>{E(sc["name"])}</h2>
    <span class="time">{mmss(start)} → {mmss(start + total)} · {total:.0f}s</span></header>
  <div class="meta">
    <div><h3>Bối cảnh</h3><p><span class="chip">{E(sc["bg"][0])}</span><br>{E(sc["bg"][1])}</p></div>
    <div><h3>Nhân vật</h3><p>{E(sc["wear"])}</p></div>
    <div><h3>Mảnh đã có</h3><p>{chips(sc["have"])}</p></div>
    <div><h3>Cần vẽ thêm</h3><p>{chips(sc["need"])}</p></div>
  </div>
  {f'<div><h3>Thẻ job hiện trên màn hình</h3><div class="jobs">{jobs}</div></div>' if jobs else ""}
  <div class="scroll"><table class="lines">
    <thead><tr><th class="num">#</th><th>Mặt / tay</th><th>Trên màn hình</th><th>Lời thoại</th><th class="num">Giây</th></tr></thead>
    <tbody>{rows}</tbody></table></div>
  {src}
</section>'''


def page():
    rows, total = timeline()
    n_lines = sum(len(sc["lines"]) for sc, *_ in rows)
    n_jobs = sum(len(sc["jobs"]) for sc, *_ in rows)
    n_major = sum(1 for sc, *_ in rows if sc["jobs"])
    toc = "".join(
        f'<tr><td class="num">{mmss(start)}</td><td><a href="#{sc["id"]}">{E(sc["name"])}</a></td>'
        f'<td><span class="tag {GROUPS[sc["group"]][1]}">{E(GROUPS[sc["group"]][0])}</span></td>'
        f'<td class="num">{len(sc["lines"])}</td><td class="num">{len(sc["jobs"]) or ""}</td><td class="num">{t:.0f}s</td></tr>'
        for sc, durs, t, start in rows)
    bgs = sorted({sc["bg"][0] for sc, *_ in rows if "đã có" not in sc["bg"][0]})
    wears = "".join(f"<li><b>{E(sc['name'])}:</b> {E(sc['wear'])}</li>" for sc, *_ in rows if sc["jobs"])
    scenes = "".join(scene_html(*r) for r in rows)
    return f'''<title>Kịch bản video ngành UIT</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap">
<style>{CSS}</style>
<div class="wrap">
<header style="display:flex;flex-direction:column;gap:14px">
  <h1>Học ngành nào ở UIT thì ra trường ngồi ghế nào?</h1>
  <p class="lead">Kịch bản tổng thể bản {VERSION} để duyệt (đã sửa 4 câu INTRO và câu kết theo góp ý). Alex dẫn người xem đi qua {n_major} ngành, mỗi ngành một bối cảnh và một món phụ kiện riêng,
  kể ra từng vị trí việc làm và việc đó mỗi ngày làm gì.</p>
  <div class="stats">
    <div class="stat"><b>{mmss(total)}</b><span>tổng thời lượng ước tính</span></div>
    <div class="stat"><b>{len(rows)}</b><span>cảnh</span></div>
    <div class="stat"><b>{n_lines}</b><span>câu thoại</span></div>
    <div class="stat"><b>{n_jobs}</b><span>vị trí việc làm</span></div>
    <div class="stat"><b>{len(bgs)}</b><span>nền mới cần vẽ</span></div>
  </div>
  <p class="note">{'INTRO đã có voice nên dùng thời lượng thật. Các cảnh còn lại ước theo tốc độ đọc đo được từ voice INTRO' if _voiced else 'Thời lượng tính theo công thức tạm của intro.py'}
  (số âm tiết × {SYL}s + {intro.PAUSE}s nghỉ mỗi câu), cộng {T_SCENE:.0f}s chuyển cảnh mỗi ngành và {T_GROUP:.0f}s cho thẻ tên mỗi nhóm.
  Khi có voice thật của từng cảnh thì số sẽ đổi.</p>
</header>

<section class="panel">
  <h2>Cần bạn quyết</h2>
  <ol>
    <li><b>Độ dài.</b> Mục tiêu là dưới {TARGET // 60} phút. Bản này ước khoảng {mmss(total)}, {'còn dư khoảng ' + str(round(TARGET - total)) + ' giây' if total < TARGET else 'ĐANG VƯỢT ' + str(round(total - TARGET)) + ' giây'}.
    Nếu voice thật của các cảnh sau ra dài hơn dự tính, cách cắt ít đau nhất là bỏ câu đùa cuối của vài ngành dài nhất trước, rồi mới tới bớt job.</li>
    <li><b>Trang phục.</b> Kịch bản chỉ đổi mũ, phụ kiện và đồ cầm tay, không đổi áo. Lý do nằm ở mục Ghi chú dựng hình bên dưới.</li>
    <li><b>Câu lộ hậu trường ở ngành Truyền thông đa phương tiện.</b> Alex nói thẳng video này là bài tập môn học. Giữ thì vui, bỏ thì video dùng lại được ở chỗ khác.</li>
    <li><b>Tên công ty thật.</b> Lời thoại chỉ nhắc loại doanh nghiệp (ngân hàng, nhà mạng, sàn thương mại điện tử), không nêu tên công ty nào. Muốn thêm tên thì bạn chọn.</li>
  </ol>
</section>

<section>
  <h2>Dàn ý và mốc thời gian</h2>
  <div class="scroll panel"><table class="toc">
    <thead><tr><th class="num">Bắt đầu</th><th>Cảnh</th><th>Nhóm</th><th class="num">Câu</th><th class="num">Job</th><th class="num">Dài</th></tr></thead>
    <tbody>{toc}</tbody></table></div>
  <p class="note">Mỗi nhóm mở bằng một thẻ tên nhóm 2 giây. Trong mỗi ngành: thẻ tên ngành bật lên, Alex giới thiệu ngành học gì, rồi từng thẻ job hiện ra theo lời thoại.</p>
</section>

{scenes}

<section class="panel">
  <h2>Ghi chú dựng hình</h2>
  <ul>
    <li><b>Vì sao không đổi áo.</b> Các mảnh tay của nhân vật có sẵn phần tay áo polo đen viền đỏ. Đổi áo thì phải vẽ lại cả thân lẫn toàn bộ bộ tay.
    Mũ, kính, đồ đeo cổ và đồ cầm tay chỉ là một lớp hình đặt thêm lên rig hiện có.</li>
    <li><b>Dáng tay mới.</b> Dáng có dấu * chưa có trong bảng POSES: phone* dùng mảnh tay cầm điện thoại đã cắt sẵn, pointer* dùng mảnh tay cầm que chỉ sẽ vẽ thêm. Các dáng còn lại dùng nguyên của INTRO.</li>
    <li><b>Chuyển cảnh.</b> Cuối mỗi cảnh Alex nhún rồi nhảy vọt lên khỏi khung; đầu cảnh sau Alex rơi xuống, đáp đất có bụi và khung hình rung nhẹ,
    lúc đó đã đổi phụ kiện. Làm bằng code với fx_speedlines và fx_puff có sẵn, trong CapCut chỉ cần cắt thẳng hai clip.</li>
    <li><b>Thẻ job.</b> Vẽ bằng code giống thẻ "12 NGÀNH", font Be Vietnam Pro: tên job to, một dòng mô tả nhỏ bên dưới.</li>
    <li><b>Nền.</b> Cần {len(bgs)} nền mới: {E(", ".join(bgs))}. Nền bg_office và bg_lab mỗi cái dùng cho hai ngành.
    Muốn tiết kiệm hơn có thể gộp bg_dataroom vào bg_lab, bg_soc vào bg_server, bg_cleanroom vào bg_workshop, còn {len(bgs) - 3} nền.</li>
    <li><b>Cách vẽ nền.</b> Giống bg_road: ChatGPT vẽ kín khung 16:9, cùng nét viền đậm, chừa trống một phần ba bên trái cho nhân vật và góc trên cho thẻ job.</li>
  </ul>
  <h3>Phụ kiện theo ngành</h3>
  <ul>{wears}</ul>
</section>

<section class="panel">
  <h2>Nguồn và độ tin cậy</h2>
  <ul>
    <li><b>Số ngành và số chương trình.</b> Lời thoại và thẻ trên màn hình chỉ nói "mười hai ngành, nhiều chương trình khác nhau", không nêu con số chương trình.
    Để tham khảo: bảng điểm chuẩn 2026 của trường có 19 mã xét tuyển có điểm chuẩn (12 chương trình chuẩn, 5 chương trình dạy bằng tiếng Anh, 1 tiên tiến, 1 Việt Nhật),
    ngoài ra còn 1 mã cho sinh viên quốc tế và 3 chương trình liên kết quốc tế tuyển riêng, nên con số tuỳ cách đếm.
    Nguồn: <a href="https://tuyensinh.uit.edu.vn/diem-chuan-cua-truong-dai-hoc-cong-nghe-thong-tin-dhqg-hcm-qua-cac-nam">bảng điểm chuẩn qua các năm</a>.</li>
    <li>Danh sách ngành, hướng đào tạo và mục cơ hội việc làm lấy từ trang tuyển sinh của trường, tra ngày 23/11/2026:
    <a href="https://tuyensinh.uit.edu.vn/nganh-dao-tao">tuyensinh.uit.edu.vn/nganh-dao-tao</a>. Link từng ngành nằm cuối mỗi cảnh.</li>
    <li>Thẻ job ghi <span class="chip">trang tuyển sinh</span> là vị trí trường có nêu (mình đổi sang tên gọi quen dùng trong ngành).
    Thẻ ghi <span class="chip">thực tế</span> là vị trí mình bổ sung theo thị trường việc làm, trong đó DevOps, IT Helpdesk, Security của ngành Mạng là theo gợi ý của bạn.</li>
    <li>Phần mô tả "làm gì" và các câu đùa là mình viết, không phải lời của trường.</li>
    <li>Trang tuyển sinh không ghi năm mở ngành Truyền thông đa phương tiện, nên chữ "ngành em út" là suy từ đường dẫn chương trình đào tạo (khoá 2025). Nên kiểm tra lại.</li>
  </ul>
</section>
</div>'''


if __name__ == "__main__":
    body = page()
    out = os.path.join(HERE, f"kich_ban_{VERSION}.html")
    with open(out, "w", encoding="utf-8") as f:      # bản mở trực tiếp bằng trình duyệt: thêm khung trang + khai báo UTF-8
        f.write('<!doctype html>\n<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
                '</head><body style="margin:0">\n' + body + "\n</body></html>\n")
    if len(sys.argv) > 1:                             # tuỳ chọn: ghi thêm bản chỉ có phần thân trang ra đường dẫn cho trước
        with open(sys.argv[1], "w", encoding="utf-8") as f:
            f.write(body)
    rows, total = timeline()
    for sc, durs, t, start in rows:
        print(f"{mmss(start):>5}  {t:5.1f}s  {len(sc['lines'])} câu  {sc['name']}")
    print(f"Tổng: {mmss(total)} ({total:.0f}s) – {sum(len(sc['lines']) for sc, *_ in rows)} câu, {sum(len(sc['jobs']) for sc, *_ in rows)} job")
    print("OK", out)
