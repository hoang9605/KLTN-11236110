# Chuẩn bị hỏi đáp hội đồng (theo bản v49)

Soạn ngày 26/11/2026 từ bản v49 (109 trang). Hai file cũ `KICH_BAN_BAO_VE_15_PHUT.md` và `ON_TAP_PIPELINE_BAO_VE.md` viết trước khi làm lại RE theo phép chia 8:1:1 (25/11) và trước khi bỏ dữ liệu sinh, nên **phần RE trong hai file đó đã cũ**. Khi ôn phần RE thì dùng file này.

Mỗi câu có mức độ ưu tiên: 🔴 gần như chắc chắn bị hỏi hoặc dễ bị bắt bẻ, 🟠 khá hay bị hỏi, 🟢 hỏi kiến thức nền.
Gợi ý trả lời chỉ dùng số đã có trong báo cáo. Chỗ nào ghi **[BẠN CẦN XÁC NHẬN]** là chỗ báo cáo không ghi và mình không được bịa ra.

---

## 0. Sáu điểm dễ bị bắt bẻ nhất (ôn kỹ trước)

| # | Điểm yếu | Hội đồng sẽ hỏi | Ý chính để trả lời |
|---|---|---|---|
| 1 | Mô hình NER **kế thừa**, không tự huấn luyện (mục 3.4.3) | "Vậy phần NER em làm gì?" | Đóng góp nằm ở luồng xử lý (chia đoạn, quy tắc, hậu xử lý, ánh xạ 6 nhãn), hai baseline tự huấn luyện, thử nghiệm lược bỏ và phân tích lỗi. Trọng tâm khóa luận là RE và chuẩn hóa |
| 2 | Câu hỏi nghiên cứu 2 chỉ được trả lời **định tính**, chưa có RE end-to-end | "Sao không đo RE trên thực thể do NER sinh ra?" | Tập kiểm tra RE lấy câu từ cả 3 phần gốc nên có thể chứa câu NER đã học. Đo end-to-end trên tập này sẽ cho kết quả lạc quan giả. Việc này được xếp đầu trong hướng phát triển |
| 3 | Chuyên gia duyệt **trên nền nhãn LLM** (chỉ ghi 0 khi sai) | "Thế có phải chuyên gia chỉ bấm đồng ý không? Nhãn có bị LLM dẫn dắt không?" | Đã thừa nhận ở 4.7.3. Bằng chứng chuyên gia không duyệt cho có: nhãn LLM chỉ đạt F1 0,865, kappa 0,716 so với nhãn cuối, tức chuyên gia sửa khá nhiều nhãn |
| 4 | ViHealthBERT **không hơn có ý nghĩa** SVM TF-IDF (0,867 so với 0,847) | "Vậy dùng BERT làm gì cho nặng?" | Trả lời thẳng là chưa đủ bằng chứng. Chọn theo quy tắc đặt trước. SVM là lựa chọn thay thế hợp lý nếu cần nhẹ |
| 5 | Nhãn của **tập đánh giá chuẩn hóa do LLM gán**, chưa có người duyệt | "Precision 1,000 là so với nhãn của máy à?" | Đúng. Phải nói rõ con số này đo trên nhãn LLM. Nếu còn thời gian thì nên nhờ chuyên gia duyệt 440 dạng test (phiếu duyệt đã có) |
| 6 | Bảng 4.7 có cạnh sai rõ ràng: **"thính" treated_by "giả"** (đứng thứ 2, 10 lần) | "Cạnh này là gì? Đồ thị có được đánh giá không?" | Đây là lỗi cắt span của NER ("thính giả" bị tách đôi), không phải lỗi RE. Đồ thị chưa được chấm precision, chỉ phân tích định tính. Chính ví dụ này là bằng chứng cho câu hỏi nghiên cứu 2 |

---

## 1. Câu hỏi tổng quan, đóng góp

**🔴 Q1. Đóng góp chính của em là gì? Cái gì là của em, cái gì kế thừa?**
- Của em: (1) bộ dữ liệu quan hệ cho lời nói y tế tiếng Việt, chia 8:1:1, có 1.632 / 143 / 212 cặp, chuyên gia duyệt; (2) quy trình gán nhãn bằng LLM gồm hướng dẫn hai bước, lớp kiểm tra từ điển, bước phản biện, chi phí khoảng 11 USD; (3) bảng so sánh 9 phương pháp RE có khoảng tin cậy và kiểm định chênh lệch; (4) bộ chuẩn hóa ICD-10 có ràng buộc an toàn và RxNorm; (5) luồng xử lý hoàn chỉnh cùng hệ thống demo.
- Kế thừa: dữ liệu VietMed-NER, mô hình NER đã tinh chỉnh, mô hình nền ViHealthBERT/PhoBERT/XLM-R, danh mục ICD-10 của Bộ Y tế, API RxNav.
- **[BẠN CẦN XÁC NHẬN]** mô hình NER lấy từ đâu (bản công bố của tác giả VietMed-NER hay của ai), vì báo cáo chỉ ghi "kế thừa". Hội đồng rất có thể hỏi câu này.

**🟠 Q2. Tại sao chọn đề tài này? Tính mới ở đâu?**
Tiếng Việt chưa có bộ dữ liệu quan hệ lâm sàng công khai. PhoNER_COVID19, ViMQ, ViMedNER chỉ có nhãn thực thể hoặc ý định (mục 1.5, 2.8). Cách nói thường ngày ("huyết áp cao") cũng khác xa tên ICD-10 hành chính.

**🟠 Q3. Tại sao dùng dữ liệu lời nói chép lại mà không dùng bệnh án thật?**
Bệnh án thật cần cấp phép và không có bản công khai. VietMed-NER là bộ công khai duy nhất có sẵn nhãn thực thể y tế đủ lớn. Đổi lại kết quả phản ánh điều kiện khó hơn (câu cắt ngang, lỗi phiên âm, không dấu câu). Chưa kiểm chứng trên bệnh án viết, và điều này đã được ghi trong phần Hạn chế.

**🟠 Q4. Ứng dụng thực tế? Có dùng để chẩn đoán được không?**
Không. Đây là công cụ hỗ trợ: gợi ý thực thể và mã để người nhập liệu xác nhận, tiền xử lý cho tìm kiếm và thống kê (mục 4.7.4). Nguyên tắc "thà không gán còn hơn gán sai" và danh sách top-k được thiết kế cho kịch bản có người xác nhận.

---

## 2. Dữ liệu quan hệ (trọng tâm, sẽ bị hỏi nhiều nhất)

**🔴 Q5. Chuyên gia là ai? Trình độ gì? Bao nhiêu người?**
Báo cáo chỉ ghi "người có chuyên môn y khoa" và "hai chuyên gia khác nhau" duyệt tập huấn luyện và tập kiểm tra.
**[BẠN CẦN XÁC NHẬN]** họ tên, chuyên môn (bác sĩ, sinh viên y năm mấy, điều dưỡng...), cách mời, thời gian duyệt. Theo ghi chép trước: tập train do Nguyễn Hương Giang duyệt, tập test do Huyền Minh duyệt, **người duyệt tập dev chưa ghi tên**. Nên chốt câu trả lời này trước buổi bảo vệ.

**🔴 Q6. Sao không để chuyên gia gán độc lập từ đầu?**
Vì thời gian và chi phí: tập huấn luyện có 3.575 cặp ứng viên. Phiếu duyệt chỉ cần ghi 0 khi sai nên nhanh hơn nhiều. Cái giá là nhãn có thể bị nhãn gợi ý dẫn dắt (anchoring), điều đã được thừa nhận ở 4.7.3. Cách khắc phục là cho người thứ hai gán độc lập tập kiểm tra để đo kappa giữa hai người, đây là hướng phát triển số 1.

**🔴 Q7. Kappa 0,716 có nghĩa là gì? Cao hay thấp?**
Đó là độ đồng thuận giữa nhãn LLM và nhãn chuyên gia trên tập kiểm tra, không phải giữa hai người. Theo thang Landis & Koch, 0,61 đến 0,80 là "khá tốt" (substantial). Rule-based chỉ đạt 0,166. Dùng kappa thay tỉ lệ đồng ý thô vì nhãn lệch lớp, gán bừa cũng đồng ý ở tỉ lệ cao (mục 3.1).

**🔴 Q8. Tập kiểm định không có cặp diagnosed_by và has_dosage nào (Bảng 3.4), trong khi mục 3.3.3.3 nói phân tầng "bảo đảm mỗi tập đều có quan hệ hiếm"?**
Đây là chỗ dễ bị bắt. Phân tầng làm trên **cặp ứng viên trước khi lọc**. Sau bước kiểm tra thực thể (INVALID) và sau khi chuyên gia duyệt, các cặp hiếm ở dev bị loại hoặc thành NO_RELATION. Nên nói thẳng như vậy. Nếu còn sửa được báo cáo thì đổi chữ "bảo đảm" thành "tăng khả năng".

**🔴 Q9. Bước kiểm tra thực thể VALID/INVALID do LLM làm, có ai kiểm tra không?**
Không, chuyên gia chỉ duyệt nhãn quan hệ (mục 3.3.3.4, 4.7.3). Trên tập kiểm tra có 213/588 lượt đề cập bị INVALID. Một số cặp có thể đã bị loại nhầm, và điều này đã được ghi trong 4.7.3.

**🟠 Q10. Tại sao làm lại dữ liệu quan hệ? Bản cũ sai ở đâu?**
Bản cũ có 556 cặp, chỉ 64 cặp dương. Khoảng 43% cặp âm chứa thực thể sai kiểu (ví dụ động từ "kiểm soát" bị gán là thuốc), nên mô hình học cách nhận ra thực thể sai thay vì học quan hệ (mục 3.3.3.1).

**🟠 Q11. Prompt được tinh chỉnh trên đâu? Có rò rỉ sang tập kiểm tra không?**
Trên mẫu thử 353 cặp **thuộc tập huấn luyện**, qua 4 vòng (Bảng 3.5, F1 tăng từ 0,686 lên 0,819). Dev và test không được dùng khi sửa prompt, và bước phản biện vẫn làm F1 tăng trên cả hai tập này (Bảng 3.6).

**🟠 Q12. Self-consistency thích ứng là gì? Tại sao temperature 0 rồi 0,7?**
Lượt đầu chạy temperature 0 để ổn định. Chỉ câu có dấu hiệu bất định mới gọi thêm 2 lượt với temperature 0,7 để có đa dạng, sau đó lấy nhãn đa số [35]. Trung bình 1,18 lượt mỗi câu thay vì 3, tiết kiệm chi phí.

**🟠 Q13. Bước phản biện hoạt động thế nào? Sao lại tập trung vào cặp âm?**
Trên mẫu thử precision đã khoảng 0,9 nhưng recall thấp, tức lỗi chủ yếu là bỏ sót. Chương trình chọn cặp nghi ngờ mà không gọi mô hình (các lượt bất đồng, hoặc NO_RELATION nhưng có 1 trong 4 dấu hiệu), sau đó gửi cho gpt-5.4 mạnh hơn. Nhãn cũ được nêu trung lập là "của một người gán khác" để giảm xu hướng đồng ý. Trên tập huấn luyện bước này xem lại 644 cặp và đổi 120 cặp.

**🟠 Q14. Lớp kiểm tra bằng từ điển có tác dụng không?**
Nói thật là hầu như không phân biệt được nhãn sai (tỉ lệ sai 3,9% khi có cờ ICD-10, 4,0% khi không). Tín hiệu tốt nhất là sự bất đồng giữa các lượt gọi (5,9% so với 3,3%). Vì vậy lớp này chỉ dùng để chọn cặp cho bước phản biện và xếp thứ tự duyệt, không dùng để tự động loại nhãn (mục 3.3.3.6). Thừa nhận kết quả âm này là điểm cộng về tính trung thực.

**🟠 Q15. 103 cặp tập huấn luyện vẫn giữ nhãn LLM, có ảnh hưởng không?**
Đó là 6,3% tập huấn luyện, thuộc tầng sạch. Mẫu 20% tầng sạch đã duyệt cho độ chính xác cao (tập huấn luyện đạt 0,961 sau phản biện), nên ảnh hưởng nhỏ. Tập kiểm định và tập kiểm tra được duyệt 100%.

**🟢 Q16. Gửi dữ liệu y tế cho OpenAI có vi phạm quyền riêng tư không?**
VietMed-NER là dữ liệu công khai, đã là bản chép lời, không có thông tin định danh bệnh nhân. Hệ thống khi chạy thật **không gọi LLM**, mà dùng mô hình chạy cục bộ. Ra ngoài chỉ có lệnh tra tên thuốc tới RxNav.
**[BẠN CẦN XÁC NHẬN]** giấy phép của VietMed-NER cho phép dùng lại và phát hành dữ liệu phái sinh.

**🟢 Q17. Chi phí 11 USD tính thế nào?**
Tổng tiền gọi API cho cả ba tập, trong đó tập huấn luyện tốn 8,30 USD. Mọi request và response được lưu nên chạy lại không tốn thêm (mục 3.3.3.7).

---

## 3. Mô hình RE và kết quả

**🔴 Q18. ViHealthBERT trên dev (0,800) còn thấp hơn mốc "luôn trả lời có quan hệ" (0,803)?**
Tập dev nhỏ (96 cặp dương), trong đó 83 cặp là located_at và tỉ lệ dương cao, nên mốc luôn dương được lợi. Trên dev mô hình chỉ đoán đúng 11/28 cặp located_at âm. Trên test, mô hình vượt có ý nghĩa mốc này (khoảng chênh lệch từ 0,020 đến 0,148). Kết luận chính dựa vào test (mục 4.3.1).

**🔴 Q19. Đã chọn trên dev, sao dev lại không phân biệt được phương pháp? Quy tắc chọn chỉ xét BERT là sao?**
Quy tắc đặt trước là chọn cấu hình BERT có F1 dev cao nhất trong ba bộ mã hóa, vì mục tiêu là chọn mô hình triển khai trong họ BERT. Các baseline được báo cáo đầy đủ trên test để so sánh. Nên thừa nhận: nếu chọn trên toàn bộ phương pháp thì SVM TF-IDF có F1 dev cao nhất (0,817).

**🔴 Q20. Micro-F1 bị located_at chi phối. Sao không dùng macro-F1?**
Micro-F1 phản ánh chất lượng trên toàn bộ quan hệ hệ thống gặp. Macro trên các quan hệ chỉ có 3 đến 6 cặp dương sẽ dao động rất mạnh, vì một cặp đúng hay sai đã đổi F1 rất nhiều. Vì vậy báo cáo bổ sung F1 theo từng quan hệ (Bảng 4.5) để quan hệ hiếm không bị che khuất, kèm cảnh báo chỉ có giá trị tham khảo.

**🔴 Q21. Mô hình có chỉ đoán dương hết cho located_at không (71% cặp là dương)?**
Không. Trên test, ViHealthBERT đoán dương 109/162 cặp (ít hơn 115 cặp dương thật) và đúng 39/47 cặp âm, tốt hơn SVM (31). Lỗi chủ yếu là bỏ sót (mục 4.3.2).

**🟠 Q22. Bootstrap ghép cặp theo câu là gì? Sao theo câu mà không theo cặp?**
Lấy mẫu lại có hoàn lại 1.000 lần theo câu. Với mỗi mẫu, tính F1 của cả hai phương pháp trên **cùng** mẫu rồi lấy hiệu, sau đó lấy phân vị 2,5% và 97,5%. Lấy theo câu vì các cặp trong cùng một câu không độc lập. Chênh lệch chỉ được coi là có ý nghĩa khi khoảng tin cậy không chứa 0.

**🟠 Q23. Tại sao bài toán RE là phân loại nhị phân?**
Mỗi kiểu cặp thực thể chỉ ứng với đúng một quan hệ trong lược đồ (ví dụ CONDITION và BODY_PART chỉ có located_at), nên chỉ cần quyết định có hoặc không (mục 2.3.1).

**🟠 Q24. Kiến trúc RE cụ thể? Sao lấy vector tại ký hiệu mở đầu?**
Chèn ký hiệu đánh dấu có loại thực thể ([HEAD_CONDITION]...[/HEAD]), thêm vào từ vựng như token đặc biệt, nối hai vector ẩn tại hai ký hiệu mở đầu, qua dropout và lớp tuyến tính 2 lớp. Lấy tại ký hiệu mở đầu theo kết quả của Matching the Blanks [11] và PURE [12].

**🟠 Q25. Siêu tham số lấy từ đâu? Sao không tinh chỉnh?**
10 vòng, lr 3·10⁻⁵, batch 16, warmup 10%, weight decay 0,01, max 192 token. Các giá trị lấy theo công thức huấn luyện của giai đoạn trước và nằm trong khoảng khuyến nghị của BERT. Không tinh chỉnh vì dev chỉ có 143 cặp, tinh chỉnh trên đó dễ khớp quá mức. Nên nói rõ đây là giá trị chưa được tinh chỉnh.

**🟠 Q26. Trọng số lớp = cặp âm / cặp dương, cụ thể bằng bao nhiêu?**
Tập huấn luyện có 766 cặp âm và 866 cặp dương, nên trọng số khoảng 0,88, tức gần cân bằng và không kéo mô hình về phía lớp dương (mục 4.3.2).

**🟠 Q27. Ba seed lấy trung bình xác suất, ngưỡng 0,5, sao không chọn ngưỡng tối ưu?**
Dữ liệu nhỏ nên dao động do khởi tạo lớn, lấy trung bình 3 seed (42, 43, 44) để giảm dao động. Ngưỡng 0,5 nghĩa là "có quan hệ" khả năng cao hơn "không có". Không tối ưu ngưỡng trên dev vì dev quá nhỏ.

**🟠 Q28. ViHealthBERT (y tế) không hơn PhoBERT hay XLM-R. Vậy tiền huấn luyện trên văn bản y tế vô ích à?**
Ở cỡ dữ liệu này thì chưa tạo khác biệt có ý nghĩa. Cũng cần lưu ý PhoBERT được tiền huấn luyện trên văn bản đã tách từ, còn khóa luận đưa vào văn bản mức âm tiết, nên PhoBERT có thể bị thiệt (mục 4.3.3). ViHealthBERT có recall và F1 cao nhất, đồng thời rẻ hơn XLM-R (20 phút so với 35 phút mỗi seed).

**🟠 Q29. Mô hình học từ nhãn LLM lại đạt F1 ngang chính nhãn LLM (0,867 so với 0,865). Có vòng lặp không?**
Mô hình học từ nhãn **chuyên gia** của tập huấn luyện (1.529/1.632 cặp), rồi được chấm trên nhãn chuyên gia của tập test. Ý nghĩa thực tế là một mô hình cỡ base chạy cục bộ đạt chất lượng ngang quy trình LLM mà không tốn tiền API, không gửi dữ liệu ra ngoài. Lưu ý cả hai đều được chấm trên nhãn đã bị nhãn LLM gợi ý, nên mức "ngang" này có thể hơi có lợi cho LLM.

**🟠 Q30. So với n2c2 2018 (F1 0,963) thì kết quả của em thấp?**
Không so sánh trực tiếp được vì ba lý do (mục 2.3.3): n2c2 có 36.384 quan hệ huấn luyện so với 866 cặp dương ở đây; 6/8 quan hệ của n2c2 là thuộc tính đứng cạnh tên thuốc; n2c2 là bệnh án tiếng Anh viết theo khuôn mẫu, còn đây là lời nói chép lại.

**🟠 Q31. Rule-based precision 0,865 mà recall chỉ 0,235, sao không cải tiến quy tắc?**
Rule-based được viết từ hướng dẫn gán nhãn và cố ý không tinh chỉnh trên dữ liệu, để làm baseline công bằng. Phần lớn quan hệ trong lời nói không có từ gợi ý như "ở", "điều trị bằng".

**🟢 Q32. Phân tích lỗi RE?**
17 dương giả và 19 bỏ sót. Bỏ sót located_at khi vị trí phải suy ra từ kiến thức y khoa ("khiếm thính" với "tai"). Dương giả treated_by_procedure khi thủ thuật là nguyên nhân hoặc biện pháp tránh thai ("cấy que", "đặt vòng"). Dương giả has_dosage là nồng độ thành phần, không phải liều ("chín phần ngàn") (mục 4.6.3).

---

## 4. NER

**🔴 Q33. Mô hình NER đạt 0,880 trên validation nhưng chỉ 0,657 trên test, có rò rỉ hay quá khớp không?**
Hai baseline chỉ học trên train cũng giảm tương tự (từ điển 0,911 xuống 0,664, CRF 0,890 xuống 0,637). Validation của VietMed-NER rất gần train: 7,5% câu validation có chung cụm 8 từ với train, trong khi ở test chỉ 0,3%. Vì vậy chênh lệch do phân bố dữ liệu chứ không phải rò rỉ (mục 4.1.5).

**🔴 Q34. Các quy tắc chỉ tăng 0,0014 F1, giữ lại làm gì? Có ý nghĩa thống kê không?**
Không có ý nghĩa thống kê, và báo cáo cũng không nói là có. Lý do giữ: quy tắc liều được thiết kế cho đơn thuốc và bệnh án viết, còn lời nói hiếm có cụm "500mg 2 viên/ngày". Quy tắc bỏ từ hành động giúp DRUG tăng 0,0136. Quy tắc gộp từ mức độ bị phạt vì lệch quy ước nhãn của bộ dữ liệu chứ không sai về ngữ nghĩa. Đây chính là câu trả lời trung thực cho câu hỏi nghiên cứu 3.

**🟠 Q35. Sao khớp chặt 0,622 nhưng khớp nới lỏng 0,754?**
Nhiều lỗi chỉ là lệch ranh giới span (số dự đoán đúng tăng từ 3.575 lên 4.329), còn loại thực thể vẫn đúng. Một phần do nhãn gốc không nhất quán ("polyp" có câu gán ORGAN, có câu gán bệnh).

**🟠 Q36. Sao DOSAGE và PROCEDURE thấp nhất?**
DOSAGE ánh xạ từ UNITCALIBRATOR, vốn gồm cả số đo, mức độ và tỉ lệ, nên rộng hơn khái niệm liều. PROCEDURE gộp SURGERY (F1 0,37) và MEDDEVICETECHNIQUE (0,25), hai loại ít mẫu. Ranh giới thủ thuật trong văn nói cũng mơ hồ.

**🟠 Q37. Sao chia đoạn ở 140 từ? 15, 35, 120 lấy đâu ra?**
140 tính từ dữ liệu: trường hợp nặng nhất 1,42 subword/từ, nên 140 từ tương ứng khoảng 198 subword, dưới mức an toàn 200 và giới hạn 256. 35 lấy theo độ dài câu (99% câu ≤ 34 từ). 15 và 120 là **giá trị kinh nghiệm, chưa tinh chỉnh**, phải nói thẳng như vậy. Trên VietMed-NER câu dài nhất chỉ 40 từ nên các ngưỡng này chủ yếu có tác dụng với văn bản dài.

**🟢 Q38. Sao lấy nhãn theo subword đầu tiên? Sao bỏ dự đoán tại <s> và </s>?**
Khi huấn luyện, nhãn gắn vào subword đầu tiên, nên khi suy luận cũng lấy theo đó cho khớp. Hai token đặc biệt không có nhãn lúc huấn luyện nên dự đoán tại đó có thể ngẫu nhiên.

**🟢 Q39. Sao bỏ hẳn các loại phi y khoa?**
Chúng không tham gia quan hệ nào, không có danh mục mã. Mô hình còn hay tự tin gán "bệnh nhân" là OCCUPATION.

---

## 5. Chuẩn hóa mã

**🔴 Q40. Độ chính xác ICD-10 chỉ 0,354, có quá thấp không?**
Chế độ chặt ưu tiên không gán sai: precision khi trả lời đạt 1,000, từ chối đúng 98,5% dạng NIL. Fuzzy matching không ràng buộc chỉ có precision 0,187, sai nhiều hơn đúng. Nếu dùng làm công cụ gợi ý thì mã đúng nằm trong top-10 ở 69,1% trường hợp (76,8% ở mức nhóm 3 ký tự). Trong y tế, một mã sai gây hại hơn một mã để trống.

**🔴 Q41. Dev 0,796 nhưng test 0,354, chênh quá lớn?**
Có hai nguyên nhân cộng dồn: từ điển tên gọi khác được rút từ train và dev, và validation rất gần train. Vì vậy con số cần trích dẫn là test. Cải tiến vẫn có tác dụng thật trên test: ICD-10 tăng từ 0,187 lên 0,354, RxNorm từ 0,404 lên 0,638.

**🟠 Q42. 48/137 tên gọi khác cũng xuất hiện trong test, có phải rò rỉ không?**
Không phải lấy từ test. Đây là những dạng có sẵn trong cả train/dev lẫn test, giống việc người dùng thật hay lặp lại cách nói phổ biến. Tuy vậy, con số test có phần lạc quan ở những dạng đó. Nên thừa nhận nếu bị hỏi.

**🟠 Q43. token_set_ratio có vấn đề gì? Sao thêm 6 ràng buộc?**
Khi tập từ của chuỗi ngắn nằm trọn trong chuỗi dài thì điểm luôn bằng 100, ví dụ "nhồi máu" khớp "nhồi máu lách". Mỗi ràng buộc chặn một nhóm lỗi đã gặp (Bảng 3.11). Riêng hai ràng buộc từ đầu cụm và tập con ngắn đã chặn toàn bộ 13 mã sai.

**🟠 Q44. Ngưỡng 85, 0,60, 0,40, 80, 90 căn cứ vào đâu?**
85 đặt cao để ưu tiên độ tin cậy. 0,60, 0,40 và 80 được đặt cố định trước khi đánh giá, dựa trên chính các cặp lỗi cần chặn: "viêm" với "viêm phổi thùy" có tỉ lệ độ dài 0,29; "đau bụng" với "đau lưng" có Jaccard 0,33; 80 tương ứng sai 1 ký tự ở một từ 5 ký tự. RxNorm dùng 90 vì dịch vụ gần đúng luôn trả về ứng viên. Nhưng 85 **chưa được tinh chỉnh** (theo GHI_CHU_CAC_CON_SO.md).

**🟠 Q45. RxNorm là danh mục Mỹ, thuốc Việt Nam thì sao? Không có mạng thì sao?**
Đúng là hạn chế: thảo dược và thực phẩm chức năng không có mã. Có từ điển Việt sang Anh 31 mục (canxi thành calcium). Kết quả tra được lưu vào bộ đệm cục bộ nên chạy lại không cần mạng, chỉ thuốc mới chưa có trong bộ đệm mới cần Internet.

**🟢 Q46. Tại sao không dùng mô hình embedding (SapBERT...) cho chuẩn hóa?**
Dữ liệu nhỏ, không có cặp huấn luyện tiếng Việt và mã, và cần giải thích được quyết định. Đây là hướng phát triển đã nêu trong Kết luận (embedding đa ngôn ngữ có ngữ cảnh câu).

---

## 6. Đồ thị tri thức

**🔴 Q47. Đồ thị có được đánh giá độ chính xác không? 907/1.315 nút không có cạnh?**
Chưa chấm precision cạnh, chỉ thống kê và phân tích định tính (Bảng 4.7). 907 nút cô lập vì phần lớn câu chỉ nhắc một thực thể hoặc không có cặp đúng kiểu. Đồ thị nên hiểu là đầu ra tự động để khám phá dữ liệu, với mỗi cạnh giữ câu nguồn để kiểm tra lại.

**🟠 Q48. So với đồ thị "mô hình RE giai đoạn trước" (Hình 4.7) là mô hình nào?**
Là mô hình RE huấn luyện trên bộ dữ liệu quan hệ cũ trước khi làm lại, bộ đó có nhiều mẫu has_dosage hơn. Chuẩn bị nói ngắn gọn rằng dữ liệu cũ đã bị thay vì lý do ở mục 3.3.3.1, để không sa vào chi tiết các phiên bản.

**🟢 Q49. Khóa của nút là gì? Sao gộp được "tiểu đường" và "đái tháo đường"?**
Khi có mã thì khóa là mã chuẩn (ICD-10:E14), khi không có thì là loại kèm chữ đã chuẩn hóa. Hai cách nói cùng mã sẽ thành một nút (Bảng 3.14).

---

## 7. Hệ thống, phần mềm (hội đồng CNTT hay hỏi)

**🟠 Q50. Sao dùng FastAPI và SQLite? Nhiều người dùng cùng lúc thì sao?**
FastAPI cùng ngôn ngữ Python với luồng xử lý và tự sinh tài liệu API. SQLite là một tệp, không cần máy chủ cơ sở dữ liệu. Đây là bản demo nên xử lý tuần tự bằng khóa (mô hình chỉ nạp một bản trong bộ nhớ). Muốn mở rộng thì chạy nhiều worker hoặc hàng đợi, đổi sang PostgreSQL và thêm đăng nhập (mục 3.5.4 đã nêu 3 giới hạn).

**🟠 Q51. Thời gian xử lý: 103 ms/câu ở 4.1.4, nhưng 0,4 đến 2,7 giây ở 3.4.11 và 1,7 đến 2,9 giây ở 3.5.2?**
Ba số đo khác nhau: 103 ms chỉ gồm NER và đã tắt chuẩn hóa; demo gồm cả NER, chuẩn hóa (có thể gọi RxNav) và RE 3 seed; còn bản Docker chạy trên CPU trong container. **Nên thống nhất hoặc chú thích rõ trong báo cáo** (xem mục 9).

**🟠 Q52. Kiểm thử 115 ca bao phủ những gì? Có đo coverage không?**
Gồm NER (tách từ, dấu câu, ánh xạ nhãn, liều, văn bản dài), chuẩn hóa (ca dễ nhầm, offline, 2 chế độ), RE (vị trí, chiều, không rò rỉ, lọc thực thể), chỉ số, đồ thị, giao diện. Báo cáo không có số coverage dòng lệnh. Kiểm thử xác nhận đúng thiết kế, không đo chất lượng dự đoán.

**🟢 Q53. Thiết kế mở rộng thêm danh mục (LOINC) thế nào?**
Giao diện chung cho bộ chuẩn hóa (Strategy). Thêm danh mục chỉ cần một cách cài đặt mới. Bộ điều phối định tuyến theo loại thực thể, nạp lười và bắt ngoại lệ.

**🟢 Q54. Sao trọng số mô hình không đóng vào image Docker?**
Để image nhỏ, đổi mô hình chỉ cần khởi động lại. Mô hình RE 3 seed khoảng 810 MB.

---

## 8. Câu hỏi kiến thức nền (trả lời ngắn, chính xác)

- **🟢 BIO, vì sao 37 nhãn?** 2K+1 với K = 18 loại.
- **🟢 Self-attention, vì sao chia √dₖ?** Giữ tích vô hướng không quá lớn khi số chiều tăng, tránh softmax bão hòa làm gradient nhỏ.
- **🟢 BERT khác RoBERTa?** RoBERTa bỏ next sentence prediction, dùng nhiều dữ liệu hơn, huấn luyện lâu hơn, dùng che token động.
- **🟢 CRF hơn softmax từng token ở đâu?** CRF học xác suất chuyển giữa hai nhãn liền kề nên hiếm sinh chuỗi BIO sai.
- **🟢 Cross-entropy, AdamW, weight decay, warmup, dropout:** nắm định nghĩa một câu cho mỗi khái niệm.
- **🟢 Micro và macro F1:** micro cộng dồn TP/FP/FN rồi mới tính, nên loại nhiều mẫu có trọng số lớn; macro lấy trung bình F1 các loại.
- **🟢 Precision và recall trong y tế ưu tiên cái nào?** Với gán mã thì ưu tiên precision (mã sai gây hại). Với tìm quan hệ thì recall cũng quan trọng, vì bỏ sót làm mất thông tin.
- **🟢 TF-IDF làm trơn (công thức 2.5, 2.6), n-gram ký tự 2 đến 5:** bền với lỗi chính tả, thiếu dấu, từ ghép.
- **🟢 Bootstrap không cần giả định phân phối;** kappa trừ phần đồng ý do ngẫu nhiên.
- **🟢 Cấu trúc ICD-10:** chữ cái đầu chỉ chương, 3 ký tự là nhóm (I10), 4 ký tự là phân nhóm (M54.5).
- **🟢 Self-consistency [35], Snorkel/giám sát yếu [37], giám sát xa [38]:** biết mỗi cái một câu.

---

## 9. Nên sửa trong báo cáo trước buổi bảo vệ (nếu còn kịp)

1. **Thời gian xử lý mâu thuẫn** giữa mục 3.4.11 (nạp 26 giây, mỗi câu 0,4 đến 2,7 giây), mục 3.5.2 (nạp 20 đến 40 giây, mỗi câu 1,7 đến 2,9 giây) và Kết luận (0,4 đến 2,7 giây). Nên thống nhất hoặc ghi rõ điều kiện đo.
2. **Mục 3.3.3.3, chữ "bảo đảm mỗi tập đều có các quan hệ hiếm"** mâu thuẫn với Bảng 3.4 (dev có 0 diagnosed_by, 0 has_dosage). Nên sửa thành "tăng khả năng mỗi tập có quan hệ hiếm ở mức cặp ứng viên".
3. **Mục 3.4.3** nên ghi nguồn của mô hình NER kế thừa (ai huấn luyện, công bố ở đâu).
4. **Tập đánh giá chuẩn hóa chưa có người duyệt.** Nếu chuyên gia duyệt kịp 440 dạng test thì precision 1,000 sẽ vững hơn hẳn. Nếu không kịp thì lúc thuyết trình phải nói rõ con số này đo trên nhãn LLM.

---

## 10. Mẹo trả lời

- Câu nào báo cáo đã thừa nhận hạn chế thì **trả lời thẳng "đúng ạ", dẫn mục, rồi nêu hướng khắc phục**. Đừng chống chế, vì hội đồng đánh giá cao sự trung thực về phương pháp.
- Luôn kèm **con số và khoảng tin cậy**: "0,867, khoảng tin cậy từ 0,805 đến 0,918".
- Phân biệt rõ ba nguồn nhãn: **nhãn gốc VietMed-NER** (NER), **nhãn chuyên gia** (RE), **nhãn LLM** (chuẩn hóa). Hội đồng rất hay hỏi "con số này đo trên nhãn của ai".
- Thuộc 5 con số: NER 0,622 / 0,754; RE 0,867 so với rule-based 0,370 so với SVM 0,847; nhãn LLM 0,865, kappa 0,716; ICD-10 0,354 với precision 1,000, top-10 là 69,1%; RxNorm 0,638.
