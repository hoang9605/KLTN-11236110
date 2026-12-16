# Kịch bản bảo vệ khóa luận (khoảng 10 phút, 11 slide)

Khớp với `SLIDE_BAO_VE_NguyenHaiHoang_11236110_v2.pptx` bản ngày 04/12/2026, số liệu theo báo cáo v49.
Slide 3 dùng Hình 2.1 của báo cáo (ví dụ ba bước). Câu demo đã chạy thử trên hệ thống thật ngày 04/12/2026.

Quy ước:
- Dòng bắt đầu bằng `>` là lời nói. Script `build_slides.py` chép các dòng này vào phần ghi chú người trình bày của từng slide.
- *(chữ nghiêng trong ngoặc)* là động tác, không đọc ra.
- **Chữ đậm** là chỗ cần nhấn giọng.

**Theo dặn dò của GVHD:** chỉ trình bày phần em làm được, nói ngắn, không giảng lý thuyết. Nội dung phụ chỉ nói một câu kiểu "chi tiết em đã trình bày trong báo cáo". Phần demo chỉ làm chức năng chính.

Tốc độ nói khoảng 150 âm tiết mỗi phút. Phần nói khoảng 1215 âm tiết, tức khoảng **8 phút 6 giây**, còn chừa **1 phút 50 giây cho demo trực tiếp**. Tổng cộng khoảng 10 phút 00 giây.

| Slide | Nội dung | Bắt đầu | Thời lượng |
|---|---|---|---|
| 1 | Trang bìa | 0:00 | 0:25 |
| 2 | Tính cấp thiết | 0:25 | 1:05 |
| 3 | **Pipeline hoàn chỉnh** | 1:30 | 2:15 |
| 4 | Bộ dữ liệu quan hệ | 3:45 | 0:35 |
| 5 | Quy trình gán nhãn | 4:20 | 0:35 |
| 6 | Kết quả NER | 4:55 | 0:40 |
| 7 | Kết quả gán mã | 5:35 | 0:25 |
| 8 | Kết quả RE | 6:00 | 0:35 |
| 9 | **Demo trực tiếp** | 6:35 | 1:50 |
| 10 | Kết luận: ba phát hiện, ứng dụng | 8:25 | 1:25 |
| 11 | Cảm ơn | 9:50 | 0:10 |

---

## Slide 1. Trang bìa

*(Đứng thẳng, nhìn chủ tịch hội đồng.)*

> Em kính chào các thầy cô trong hội đồng. Em là Nguyễn Hải Hoàng, lớp Công nghệ thông tin 65B.
> Hôm nay em xin trình bày khóa luận "Hệ thống trích xuất thực thể, quan hệ và chuẩn hóa thông tin y tế từ văn bản tiếng Việt", dưới sự hướng dẫn của TS Phạm Minh Hoàn.

## Slide 2. Tính cấp thiết

*(Chỉ lướt qua các thẻ, chỉ nhấn ba con số. Không đọc nguồn.)*

> Năm 2024, Việt Nam có **hơn 186 triệu** lượt khám, chữa bệnh bảo hiểm y tế, và từ tháng 9 năm 2025 mọi bệnh viện phải dùng bệnh án điện tử.
> Nhưng số hóa mới chỉ là **đổi giấy thành tệp**: diễn biến bệnh, kết luận khám, lời dặn của bác sĩ vẫn là chữ tự do, máy không thống kê hay tìm kiếm được. Ngay tại Việt Nam, **hơn một phần ba hồ sơ** có sai sót khi nhập mã ICD-10.
> Trong khi đó, tiếng Việt **chưa có bộ dữ liệu quan hệ lâm sàng nào** được công bố.
> **Chính vì vậy**, em lựa chọn xây dựng một hệ thống tự động đọc văn bản y tế tiếng Việt, nhận diện thực thể, gán mã chuẩn và nối chúng thành quan hệ, để những dữ liệu y tế đang nằm im trong bệnh án có thể được **khai thác một cách tự động và nhất quán**.

*(Trước câu "Trong khi đó", chỉ vào dải xanh có số 0. Trước câu "Chính vì vậy", dừng một giây, nhìn thẳng hội đồng rồi nói chậm.)*

## Slide 3. Pipeline hoàn chỉnh

*(Slide quan trọng nhất. Khung để nhớ: **ba bước ứng với ba câu hỏi** "trong câu có gì", "đó là khái niệm chuẩn nào", "chúng liên quan với nhau ra sao". Tay chỉ theo hình từ trên xuống. Mỗi bước: nói kết quả trên câu ví dụ, rồi nói một điểm em thiết kế.)*

> Pipeline của hệ thống gồm ba bước, mỗi bước trả lời một câu hỏi. Em minh họa bằng câu "Bệnh nhân đau dạ dày, kê Paracetamol 500mg".
> *(chỉ hàng từ và nhãn BIO)* Bước một, **nhận diện thực thể**, trả lời câu hỏi "trong câu có gì". Văn bản được tách từ, chia đoạn cho vừa giới hạn của mô hình, rồi ViHealthBERT gán nhãn BIO cho từng từ. Giải mã ra bốn thực thể: đau là bệnh, dạ dày là bộ phận cơ thể, Paracetamol là thuốc, 500mg là liều. Phần em xây dựng là quy tắc nhận diện liều, bước hậu xử lý và việc **giữ vị trí ký tự** của từng thực thể, để mọi kết quả về sau đều trỏ ngược được về văn bản gốc.
> *(chỉ hai ô mã)* Bước hai, **chuẩn hóa mã**, trả lời câu hỏi "đó là khái niệm chuẩn nào". Đau được gán mã ICD-10 R52.9 theo danh mục của Bộ Y tế, Paracetamol được gán mã RxNorm 161. Em thiết kế bước này theo nguyên tắc **chỉ gán mã khi đủ tin cậy**, vì trong y tế một mã sai gây hại nhiều hơn một mã để trống.
> *(chỉ ba bộ ba)* Bước ba, **trích xuất quan hệ**, trả lời câu hỏi "chúng liên quan với nhau ra sao". Hệ thống ghép các cặp thực thể đúng kiểu, đánh dấu hai thực thể trong câu, rồi mô hình quyết định có quan hệ hay không. Kết quả là ba bộ ba: đau ở dạ dày, đau được điều trị bằng Paracetamol, Paracetamol dùng liều 500mg.
> Bước hai và bước ba chạy **song song** trên cùng đầu ra của NER. Kết quả gộp thành một bản ghi có cấu trúc, và bản ghi của nhiều văn bản được gộp thành đồ thị tri thức.
> *(chuyển slide)* Trong ba bước này, **bước ba là bước tiếng Việt chưa có dữ liệu**, nên em phải tự xây dựng bộ dữ liệu quan hệ. Đó là phần tiếp theo.

**Năm câu hội đồng dễ hỏi ngay tại slide này** (trả lời một đến hai câu, rồi dừng):

| Câu hỏi | Trả lời ngắn |
|---|---|
| Vì sao phải chia đoạn? | Mô hình chỉ nhận tối đa 256 token. Chia đoạn không quá 140 từ là vừa, và vẫn giữ vị trí ký tự để ghép lại. |
| Vì sao chỉ CONDITION và DRUG được gán mã? | Đó là hai loại có danh mục chuẩn rõ ràng: ICD-10 cho bệnh, RxNorm cho thuốc. Bộ phận cơ thể, xét nghiệm, thủ thuật để hướng phát triển. |
| Không đủ tin cậy thì sao? | Hệ thống không tự gán, mà trả 10 ứng viên để người dùng chọn. Nhờ vậy mọi mã đưa ra đều đúng trên tập đánh giá. |
| Mô hình RE quyết định thế nào? | Mỗi kiểu cặp chỉ có một quan hệ hợp lệ, nên mô hình chỉ cần quyết định có hay không. Em lấy trung bình ba mô hình, ngưỡng 0,5. |
| Vì sao hai nhánh song song? | Gán mã và RE đều chỉ cần đầu ra của NER. Tách ra thì lỗi tra mã không làm dừng việc tìm quan hệ, và từng phần thay được độc lập. |

## Slide 4. Bộ dữ liệu quan hệ

*(Chỉ hộp VietMed-NER, ba hộp con, rồi biểu đồ cột.)*

> Để huấn luyện nhánh quan hệ, em tự xây dựng dữ liệu từ VietMed-NER, bộ lời nói y tế có nhãn thực thể nhưng **chưa có nhãn quan hệ**.
> Em chia lại **9.264 câu** theo tỉ lệ 8:1:1, gán nhãn **mọi câu có cặp ứng viên** chứ không chọn mẫu, và kiểm tra thực thể đúng kiểu trước khi gán quan hệ.
> Kết quả là 1.632 cặp huấn luyện, 143 cặp kiểm định và 212 cặp kiểm tra, trong đó located_at chiếm đa số.

## Slide 5. Quy trình gán nhãn

*(Chỉ lần lượt năm bước.)*

> Để gán nhãn nhanh mà vẫn tin cậy, em xây dựng quy trình năm bước: chương trình sinh cặp, mô hình ngôn ngữ lớn **chỉ chọn nhãn**, sáu phép kiểm tra bằng từ điển chọn cặp đáng nghi, một mô hình mạnh hơn phản biện lại, và cuối cùng người có chuyên môn y khoa duyệt.
> Trên tập kiểm tra, nhãn tự động đạt **F1 0,865** so với nhãn cuối của chuyên gia, và cả quy trình chỉ dùng khoảng **6,2 triệu token**.

**Nếu hội đồng hỏi về con số 6,2 triệu token**
- **Gồm những gì:** tổng token đầu vào và đầu ra của mọi lượt gọi API khi gán nhãn ba tập. Cụ thể: 6.219.208 token, trong đó 5,40 triệu token đầu vào và 0,82 triệu token đầu ra.
  - Bước gán nhãn bằng gpt-5.4-mini: khoảng 5,10 triệu token.
  - Bước phản biện bằng gpt-5.4: khoảng 1,12 triệu token, qua 764 lượt gọi.
- **Quy ra tiền:** khoảng 11 USD (11,24 USD), đúng như báo cáo ghi.
- **Nguồn số liệu:** log `usage` của từng lần chạy trong `re_v3/data/run_log.jsonl`, và file phản hồi thô `re_v3/data/synthetic/llm_cache.jsonl`. Bước phản biện chỉ ghi số tiền trong log, nên token của bước này được đếm từ file phản hồi thô.
- **Vì sao ít token:** chỉ gọi thêm lượt khi câu có dấu hiệu bất định (trung bình 1,18 lượt mỗi câu), và bước phản biện chỉ xem lại các cặp đáng nghi.

## Slide 6. Kết quả NER

*(Chỉ dòng Micro-F1 cuối biểu đồ.)*

> Với NER, phần em xây dựng là luồng xử lý quanh mô hình và hai baseline để đối chứng.
> Trên 3.497 câu kiểm tra, luồng NER đạt precision **0,564**, recall **0,694** và micro-F1 **0,622** khi khớp chặt. Recall cao hơn precision, tức hệ thống bắt được phần lớn thực thể, còn lỗi chủ yếu là nhận thừa.
> Để so công bằng với hai baseline vốn không có quy tắc, em bỏ quy tắc ra: ViHealthBERT vẫn đạt **0,621**, vượt rõ từ điển và CRF nhờ **recall** cao hơn. Hệ thống chạy với tốc độ khoảng **100 mili giây** mỗi câu trên CPU.

## Slide 7. Kết quả gán mã

*(Chỉ cột xanh, rồi đường Top-k.)*

> Với ICD-10, fuzzy matching thông thường sai nhiều hơn đúng, precision chỉ 0,187. Chế độ chặt của em đạt độ chính xác 0,354, gấp khoảng năm lần khớp chính xác, và **mọi mã đưa ra đều đúng** so với tập đánh giá.
> Khi dùng làm công cụ gợi ý, mã đúng nằm trong mười ứng viên đầu ở **69,1%** trường hợp. RxNorm đạt 0,638.

## Slide 8. Kết quả trích xuất quan hệ

*(Chỉ hình thoi xanh trên cùng, rồi chấm đỏ Rule-based dưới cùng.)*

> Đây là kết quả chính. ViHealthBERT học từ bộ dữ liệu của em đạt F1 **0,867**, với precision 0,873 và recall 0,860 khá cân bằng, trong khi rule-based chỉ đạt **0,370**, và khoảng tin cậy của chênh lệch không chứa 0. Vậy mô hình học từ dữ liệu **tốt hơn rõ rệt** quy tắc viết tay.
> Với cỡ dữ liệu hiện tại, mô hình chưa tách được khỏi SVM hay PhoBERT, nhưng đạt F1 ngang quy trình gán nhãn bằng LLM mà chạy trên máy cá nhân, không tốn phí.

## Slide 9. Hệ thống demo MedKG

*(Nếu demo trực tiếp, làm theo mục "Kịch bản demo" bên dưới. Nếu chỉ dùng slide, nói như sau.)*

> Toàn bộ pipeline được đóng gói thành hệ thống MedKG, chạy trong một container Docker trên CPU.
> Với câu "bé bị viêm phổi, bác sĩ chỉ định chụp x quang phổi và kê amoxicillin 500mg", hệ thống nhận ra bốn thực thể, gán mã **J18** cho viêm phổi và mã RxNorm cho amoxicillin, và tìm ra ba quan hệ: chẩn đoán bằng, điều trị bằng và liều dùng.
> Trên tập kiểm tra, hệ thống dựng được đồ thị tri thức gồm **1.315 nút** và **469 cạnh**.

## Slide 10. Kết luận và hướng phát triển

*(Chỉ lần lượt ba ô CH1, CH2, CH3. Mỗi câu hỏi: đọc nhanh câu hỏi, rồi **nói phát hiện**, không trả lời "có" hay "không" suông.)*

> Ba câu hỏi nghiên cứu đưa tới ba phát hiện.
> Thứ nhất, mô hình học từ dữ liệu vượt xa quy tắc, 0,867 so với 0,370. Nhưng điều đáng chú ý là SVM trên TF-IDF cũng đạt 0,847. Nghĩa là **lợi thế đến từ dữ liệu có nhãn, chưa phải từ mô hình lớn**, và đó chính là lý do bộ dữ liệu là đóng góp chính của khóa luận.
> Thứ hai, **chất lượng thực thể là nút thắt của RE**. Ở tập kiểm tra, 36% lượt đề cập không hợp lệ, và 82 trên 177 câu mất hết cặp sau khi kiểm tra thực thể. Vì vậy em đặt bước kiểm tra thực thể trước khi gán quan hệ.
> Thứ ba, **ràng buộc an toàn đáng giá hơn quy tắc viết tay**. Quy tắc NER chỉ thêm 0,0014, trong khi ràng buộc ở bước gán mã đưa precision từ 0,187 lên 1,000.
> Về ứng dụng, hệ thống có thể tích hợp vào phần mềm bệnh án điện tử để **gợi ý mã bệnh và mã thuốc** cho người nhập liệu, và dùng đồ thị tri thức để **tìm kiếm, thống kê hồ sơ** theo bệnh và theo thuốc. Bước tiếp theo là thử nghiệm trên bệnh án thật, có chuyên gia thứ hai đánh giá độc lập.

**Nếu hội đồng hỏi về ứng dụng thực tế**
- **Tích hợp vào bệnh án điện tử thế nào?** Hệ thống đã có API (FastAPI). Phần mềm bệnh án gửi đoạn văn bản và nhận lại thực thể, mã và quan hệ dạng JSON. Người nhập liệu xác nhận hoặc chọn mã trong danh sách gợi ý. Đây là **công cụ hỗ trợ, không thay thế quyết định lâm sàng**.
- **Vì sao chỉ là gợi ý mà không tự gán?** Khi dùng làm công cụ gợi ý, mã đúng nằm trong 10 ứng viên đầu ở 69,1% trường hợp. Còn khi tự gán, hệ thống chỉ gán lúc đủ chắc chắn để không sai mã.
- **Dữ liệu bệnh nhân có bị gửi ra ngoài không?** Không. Khi chạy, NER, RE và gán mã ICD-10 đều chạy cục bộ trên CPU. Chỉ có việc tra tên thuốc chưa có trong bộ đệm là gọi tới RxNav, và lệnh tra chỉ gửi tên thuốc.
- **Bệnh án thật khác dữ liệu hiện tại thế nào?** Hiện hệ thống được đánh giá trên lời nói y tế đã chép lại. Bệnh án viết có câu hoàn chỉnh và nhiều cụm liều đầy đủ hơn, nên quy tắc liều sẽ phát huy tác dụng. Nhưng cần đánh giá lại trước khi dùng thật.

## Slide 11. Cảm ơn

> Em xin chân thành cảm ơn các thầy cô đã lắng nghe. Em rất mong nhận được câu hỏi và góp ý của hội đồng.

---

## Kịch bản demo trực tiếp (khoảng 1 phút 50 giây)

Chỉ làm **chức năng chính**. Hệ thống không có đăng nhập. **Bỏ qua** trang Lịch sử và trang Hệ thống.

**Chuẩn bị trước buổi bảo vệ**
- Bật hệ thống trước ít nhất **5 phút**, vì mô hình cần 20 đến 40 giây để nạp. Mở sẵn trình duyệt ở trang Phân tích, chờ góc phải hiện "Mô hình sẵn sàng".
- Lệnh chạy (PowerShell, ở thư mục dự án): `$env:MODEL_DIR = "./Code/Model"` rồi `docker compose up -d --build`, sau đó mở `http://localhost:8080` (xem `TRIEN_KHAI.md`).
- **Chạy thử câu demo một lần trước khi hội đồng vào.** Lần gọi đầu tiên chậm hơn (khoảng 1 giây), các lần sau khoảng nửa giây.
- Chụp sẵn màn hình dự phòng. Nếu demo lỗi thì chuyển ngay sang slide 9, không sửa lỗi trước hội đồng.
- Phóng to trình duyệt lên khoảng 125% để hội đồng đọc được.

**Câu demo** (đã chạy thử ngày 04/12/2026: 4 thực thể, 2 mã, 3 quan hệ, tất cả đều đúng):
*bé bị viêm phổi, bác sĩ chỉ định chụp x quang phổi và kê amoxicillin 500mg*

**Thao tác và lời nói**
1. **Trang Phân tích.** Dán câu demo, bấm **Phân tích**.
   > Em nhập một câu tự do, hệ thống xử lý trên CPU trong khoảng nửa giây.
2. **Khung văn bản đã gán nhãn.** Chỉ các thực thể được tô màu.
   > Hệ thống nhận ra bốn thực thể: bệnh viêm phổi, xét nghiệm chụp x quang phổi, thuốc amoxicillin và liều 500mg.
3. **Khung Quan hệ.** Chỉ ba dòng quan hệ.
   > Viêm phổi được chẩn đoán bằng chụp x quang phổi, được điều trị bằng amoxicillin, và amoxicillin có liều 500mg.
4. **Bảng Thực thể và chuẩn hóa.** Chỉ hai mã.
   > Viêm phổi được gán mã ICD-10 J18, amoxicillin được gán mã RxNorm 723.
5. **Trang Đồ thị tri thức.** Chỉ một nút có nhiều cạnh, bấm vào một cạnh để hiện câu nguồn.
   > Kết quả của nhiều văn bản được gộp thành đồ thị tri thức, mỗi cạnh giữ câu nguồn để kiểm tra lại.

**Không làm:**
- không mở trang Lịch sử và trang Hệ thống;
- không bấm các câu ví dụ có sẵn ở cột trái;
- không thử câu lạ chưa chạy trước;
- không giải thích mã nguồn hay Docker.

**[XÁC NHẬN]** trước buổi bảo vệ: chạy thử toàn bộ năm bước trên máy sẽ dùng để trình chiếu, nhất là thao tác bấm vào cạnh ở trang Đồ thị tri thức.

---

## Câu hỏi hội đồng hay hỏi về slide pipeline

Mỗi câu có ý trả lời ngắn, đã đối chiếu với mã nguồn. Muốn đào sâu hơn thì xem `HOI_DAP_XOAY_SAU_v49.md`.

**Bước 1. Tiền xử lý**
1. **Vì sao chia đoạn ở 140 từ?** Trường hợp nặng nhất là khoảng 1,42 subword mỗi từ, nên 140 từ tương ứng khoảng 198 subword, dưới mức an toàn 200 và giới hạn 256 token của mô hình. Các ngưỡng 15, 35 và 120 là giá trị kinh nghiệm, chưa tinh chỉnh. Câu VietMed-NER dài nhất chỉ khoảng 40 từ, nên trên dữ liệu này hầu như không phải chia.
2. **Tách âm tiết hay tách từ?** Tách âm tiết, vì dùng bản ViHealthBERT mức âm tiết (syllable). PhoBERT mới cần tách từ.
3. **Giữ vị trí ký tự để làm gì?** Để thực thể trỏ đúng vị trí trên văn bản gốc, giao diện tô màu được, và RE chèn ký hiệu đánh dấu đúng chỗ.

**Bước 2. NER**

4. **Mô hình NER do ai huấn luyện?** Mô hình được kế thừa. **[XÁC NHẬN]** nguồn cụ thể trước buổi bảo vệ. Phần em làm là chia đoạn, quy tắc liều, hậu xử lý, ánh xạ 18 loại sang 6 loại, hai baseline và phân tích lỗi.
5. **Hậu xử lý gồm những gì?** Quy tắc nhận diện cụm liều, bỏ các từ hành động bị gán nhầm là thuốc, gộp từ chỉ mức độ vào CONDITION, lọc theo lược đồ và giải quyết chồng lấn. Tổng cộng chỉ thêm 0,0014 F1 trên dữ liệu lời nói.
6. **Có lớp CRF không? Nhãn I- đứng một mình thì xử lý sao?** Không có CRF. Nhãn `I-` mồ côi được coi là mở đầu một thực thể mới.

**Bước 3. Gán mã**

7. **Chế độ chặt hoạt động thế nào?** Thử lần lượt: khớp chính xác với tên danh mục, rồi từ điển tên gọi khác, rồi fuzzy matching `token_set_ratio` ≥ 85 kèm các ràng buộc (tỉ lệ độ dài ≥ 0,60, Jaccard ≥ 0,40, từ đầu và các từ nội dung của tên chuẩn phải có trong cụm). Không qua được bước nào thì không tự gán, chỉ trả 10 ứng viên để người dùng chọn. Cách này giữ precision cao, phù hợp miền y tế.

8. **RxNorm tra thế nào?** Dùng từ điển Việt sang Anh (31 mục), rồi khớp chính xác qua RxNav. Nếu không khớp thì dùng `approximateTerm`, nhưng chỉ nhận ứng viên đầu khi độ giống ≥ 90. Kết quả tra được lưu bộ đệm nên chạy lại không cần mạng.

**Bước 4. RE**

9. **Sinh cặp thế nào? Có xét chiều không?** Cặp được sinh theo lược đồ kiểu: CONDITION nối với BODY_PART, DRUG, PROCEDURE, TEST, và DRUG nối với DOSAGE. Mỗi cặp chỉ có một quan hệ hợp lệ, nên đây là phân loại có hoặc không. Các thực thể chung chung bị chặn bằng danh sách cố định trước khi sinh cặp. Chỉ xét trong một câu hoặc một đoạn.
10. **Vì sao dùng ba seed, ngưỡng 0,5?** Dữ liệu nhỏ nên kết quả dao động theo khởi tạo, lấy trung bình xác suất ba mô hình giúp giảm dao động. Ngưỡng 0,5 không được tinh chỉnh, vì tập kiểm định chỉ có 143 cặp.

**Toàn hệ thống**

11. **Hai nhánh độc lập thì được gì, mất gì?** Được: lỗi tra mã không chặn RE, nên thuốc chưa có mã vẫn được nối với bệnh. Mất: RE không dùng thông tin mã, nên không tận dụng được việc hai cách nói khác nhau có cùng mã.
12. **Lỗi NER lan sang RE thế nào?** RE nhận thực thể từ NER. Nếu span sai thì cạnh cũng sai, ví dụ "thính giả" bị tách thành "thính" và "giả". Vì vậy F1 0,867 của RE đo trên thực thể chuẩn là **cận trên**, chưa phải chất lượng toàn hệ thống.
13. **Nửa giây gồm những gì?** Gồm NER, gán mã (có thể gọi RxNav nếu thuốc chưa có trong bộ đệm) và RE với ba mô hình, chạy trên CPU. Riêng NER mất khoảng 103 ms mỗi câu.
14. **Đồ thị gộp nút thế nào?** Khóa của nút là mã chuẩn nếu có, nếu không thì là loại thực thể kèm chữ đã chuẩn hóa. Mặt trái: mọi cách nói "đau" đều về R52.9 nên nút này thành nút trung tâm nối với rất nhiều bộ phận.

---

## Mẹo khi trình bày

1. **Tự tin, nói câu ngắn.** Thuộc câu đầu của mỗi slide, không đọc chữ trên slide.
2. **Không giảng lý thuyết.** Không giải thích BERT, attention hay bootstrap là gì. Hội đồng hỏi thì mới trả lời.
3. **Nội dung phụ chỉ nói một câu:** "Chi tiết em đã trình bày trong báo cáo". Áp dụng cho chi tiết NER, các vòng chỉnh prompt, lớp kiểm tra từ điển, kiểm thử và Docker.
4. **Slide 3 và phần demo là trọng tâm.** Nói theo đúng thứ tự trên hình, không tự nêu ví dụ lỗi. Nếu hội đồng hỏi về lỗi thì trả lời theo phần câu hỏi bên dưới.
5. **Nếu chậm giờ,** bỏ phần nói của slide 6 và slide 7, chỉ đọc con số chính.
