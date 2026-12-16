# Câu hỏi xoáy sâu của hội đồng (theo bản v49)

Soạn ngày 30/11/2026. File này **bổ sung** cho [HOI_DAP_HOI_DONG_v49.md](HOI_DAP_HOI_DONG_v49.md). File cũ trả lời các câu hỏi về "em đã làm gì". File này tập trung vào các câu **hỏi bám đuổi**: hội đồng hỏi tiếp 2 đến 3 lớp cho tới khi chạm vào phần kiến thức hoặc phương pháp mà mình có thể chưa nắm chắc.

Mỗi chuỗi câu hỏi có bốn phần:
- **Hỏi**: câu mở đầu.
- **Hỏi tiếp**: các câu bám đuổi.
- **Trả lời**: ý chính nên nói.
- **Bẫy**: chỗ dễ trả lời sai.

Mọi chi tiết cài đặt đã được đối chiếu với mã nguồn (`relation_extraction/bert_model.py`, `scripts/re_dataset/bert_re.py`, `train_811_gold.py`, `train_eval.py`, `normalization/icd10.py`, `rxnorm.py`, `ner/predictor.py`, `server/main.py`). Chỗ nào ghi **[XÁC NHẬN]** là chỗ mình không kiểm chứng được, bạn cần tự chốt.

Mức độ: 🔴 rất dễ bị hỏi và dễ lúng túng, 🟠 hay gặp với hội đồng CNTT, 🟢 kiến thức nền, nên trả lời trôi chảy.

---

## 0. Năm chỗ dễ "chết" nhất khi bị hỏi sâu

| # | Chỗ yếu | Vì sao nguy hiểm |
|---|---|---|
| 1 | **Thỏa thuận giữa nhãn LLM và nhãn chuyên gia bị thổi phồng** do chuyên gia sửa trên nền nhãn LLM | F1 0,865 và kappa 0,716 là **cận trên** chất lượng LLM, không phải đo độc lập. Nếu nói "LLM đạt 0,865 so với chuyên gia" như một phép đo độc lập là sai về phương pháp |
| 2 | **F1 0,867 của RE đo trên thực thể đã lọc sạch** (đúng kiểu, VALID), không phải trên đầu ra NER | Hội đồng sẽ hỏi "vậy chạy thật thì được bao nhiêu?". Câu trả lời đúng là chưa đo, và con số thật chắc chắn thấp hơn |
| 3 | **9 phép so sánh, không hiệu chỉnh đa so sánh** | Sau hiệu chỉnh Bonferroni, kết luận "vượt có ý nghĩa mốc luôn trả lời có quan hệ" **không còn đứng vững** (số liệu ở chuỗi B4) |
| 4 | **Precision 1,000 của ICD-10 dựa trên 87 dạng** và trên nhãn LLM | "Tuyệt đối không sai" là nói quá. Cận dưới 95% khoảng 0,966 (quy tắc ba) |
| 5 | **Kiến thức nền Transformer, loss, optimizer** | Hội đồng CNTT hay hỏi "em giải thích công thức này", "dòng này trong code làm gì". Cần nói được bằng lời của mình |

---

## A. Mô hình BERT và cách em dùng nó

**🔴 A1. Hỏi:** ViHealthBERT nhận đầu vào như thế nào? Em có tách từ tiếng Việt không?
- **Hỏi tiếp 1:** Tokenizer của nó là gì? Một từ "viêm" thành mấy token?
- **Hỏi tiếp 2:** Sao `max_position_embeddings` trong config là **258** chứ không phải 256 hay 512?
- **Trả lời:**
  - Em dùng bản `vihealthbert-base-syllable`, nhận văn bản mức **âm tiết** nên không cần tách từ (khác PhoBERT bản word cần VnCoreNLP).
  - Tokenizer là **BPE** (Byte-Pair Encoding, tệp `bpe.codes`), từ vựng **64.001** token. BPE ghép dần các cặp ký tự hay đi cùng nhau thành đơn vị con. Âm tiết phổ biến thường là một token, âm tiết hiếm bị tách thành nhiều subword.
  - 258 = 256 vị trí dùng được + 2. Kiến trúc RoBERTa đánh số vị trí bắt đầu từ `padding_idx + 1 = 2`, nên câu dài tối đa vẫn là **256 token**, kể cả `<s>` và `</s>`.
- **Bẫy:** đừng nói "giới hạn 512 như BERT". Đây cũng chính là lý do phải chia đoạn khi văn bản dài (ngưỡng 140 từ ứng với khoảng 198 subword).

**🔴 A2. Hỏi:** Giải thích công thức self-attention (công thức 2.4).
- **Hỏi tiếp 1:** Q, K, V lấy từ đâu? Multi-head để làm gì?
- **Hỏi tiếp 2:** Độ phức tạp theo độ dài câu là bao nhiêu? Liên quan gì tới việc em chia đoạn?
- **Trả lời:**
  - Attention(Q, K, V) = softmax(QKᵀ / √dₖ) · V.
  - Q, K, V là ba phép chiếu tuyến tính, có học, của cùng vector ẩn đầu vào.
  - QKᵀ đo mức liên quan giữa mọi cặp token. Chia √dₖ để phương sai của tích vô hướng không tăng theo số chiều, tránh softmax bão hòa làm gradient gần 0.
  - Multi-head (bản base có 12 head, mỗi head 64 chiều) cho phép mỗi head học một kiểu quan hệ khác nhau.
  - Độ phức tạp là **O(n²)** theo số token cả về bộ nhớ lẫn tính toán. Đó là lý do mô hình có giới hạn độ dài cố định và văn bản dài phải chia đoạn.
- **Bẫy:** nhầm √dₖ với √d_model, hoặc nói chia √dₖ "để chuẩn hóa xác suất". Việc chuẩn hóa xác suất là của softmax.

**🔴 A3. Hỏi:** Mô hình NER của em có lớp CRF không?
- **Hỏi tiếp 1:** Không có CRF thì làm sao bảo đảm chuỗi BIO hợp lệ, ví dụ `O` rồi `I-DRUG`?
- **Hỏi tiếp 2:** Một từ bị tách thành nhiều subword thì lấy nhãn nào?
- **Trả lời:**
  - Không có CRF. Mô hình là `RobertaForTokenClassification`: một lớp tuyến tính trên vector ẩn của từng token, rồi softmax trên **37 nhãn** (2 × 18 loại + O). Mỗi token được dự đoán độc lập.
  - Khi giải mã (`ner/predictor.py`), một `I-X` đứng "mồ côi", tức sau `O` hoặc sau loại khác, được coi là **mở đầu một thực thể mới**. Đây là cách xử lý khoan dung giống `conlleval`, không bỏ thực thể.
  - Nhãn của từ lấy theo **subword đầu tiên**, vì lúc huấn luyện nhãn cũng gắn vào subword đầu. Độ tin cậy là trung bình độ tin cậy của các subword.
- **Bẫy:** nói "có CRF" vì báo cáo có nhắc BiLSTM-CRF và baseline CRF. CRF chỉ có trong **baseline**, không có trong mô hình chính.

**🔴 A4. Hỏi:** Ký hiệu đánh dấu thực thể `[HEAD_CONDITION]`… là token mới. Embedding của chúng lấy từ đâu?
- **Hỏi tiếp 1:** Chỉ có 1.632 cặp huấn luyện, các embedding mới này có học được không?
- **Hỏi tiếp 2:** Sao lấy vector tại ký hiệu mở đầu mà không lấy `<s>` (CLS)?
- **Trả lời:**
  - Gọi `resize_token_embeddings` sẽ thêm hàng mới vào ma trận embedding, khởi tạo ngẫu nhiên hoặc theo trung bình tùy phiên bản thư viện, rồi học cùng toàn bộ mô hình.
  - Mỗi cặp huấn luyện có **đúng hai ký hiệu mở đầu**. Có 6 loại đầu và 6 loại đuôi, nên mỗi ký hiệu xuất hiện hàng trăm lần mỗi epoch và nhận gradient liên tục. Hơn nữa, sau 12 lớp attention, vector tại vị trí ký hiệu chủ yếu mang ngữ cảnh của thực thể đứng sau nó, không chỉ là embedding ban đầu.
  - Biểu diễn cặp là **nối hai vector tại hai ký hiệu mở đầu** (768 + 768 = 1.536 chiều), qua dropout 0,1 rồi `Linear(1536, 2)`. Baldini Soares và cộng sự (2019) cho thấy cách này tốt hơn lấy `[CLS]`, vì `[CLS]` không biết cặp nào đang được hỏi khi một câu có nhiều cặp.
- **Bẫy:** hội đồng có thể hỏi "lớp phân loại có bao nhiêu tham số?". Đáp án: 1.536 × 2 + 2 = **3.074** tham số.

**🟠 A5. Hỏi:** Nếu câu dài và ký hiệu đánh dấu bị cắt mất do `max_length = 192` thì sao?
- **Trả lời trung thực:** Trong `encode()`, nếu không tìm thấy ký hiệu thì vị trí mặc định là **0**, tức token `<s>`. Khi đó mô hình vẫn chạy nhưng biểu diễn cặp bị sai mà không báo lỗi. Thực tế câu VietMed-NER dài trung bình 22 đến 24 từ, dài nhất khoảng 40 từ, nên không xảy ra trên dữ liệu này. Với văn bản dài, cặp nằm ở hai đoạn khác nhau thì luồng xử lý cũng không sinh cặp, vì RE chỉ xét trong một câu hoặc đoạn.
- **Cách sửa nếu bị hỏi tiếp:** bỏ cặp hoặc cắt cửa sổ quanh hai thực thể thay vì cắt từ đầu câu.

**🔴 A6. Hỏi:** Hàm loss của RE là gì? Trọng số lớp tính thế nào?
- **Hỏi tiếp 1:** Trọng số lớp dương bằng bao nhiêu? Nó tăng hay giảm vai trò của lớp dương?
- **Hỏi tiếp 2:** PyTorch lấy trung bình loss có trọng số như thế nào?
- **Trả lời:**
  - Loss là **cross-entropy có trọng số**: L = −w_y · log softmax(z)_y.
  - Trọng số là [1, n_âm / n_dương] = [1, 766 / 866] ≈ **[1; 0,885]**. Vì tập huấn luyện có nhiều cặp dương hơn, trọng số này thực ra **giảm nhẹ** vai trò lớp dương, đưa hai lớp về gần cân bằng.
  - Khi dùng `reduction='mean'` kèm trọng số, PyTorch chia cho **tổng trọng số** của batch chứ không chia cho số mẫu.
- **Bẫy:** đừng nói "trọng số để tăng lớp hiếm". Ở đây lớp dương không hiếm (866 so với 766). Công thức được đặt trước cho trường hợp tổng quát.

**🟠 A7. Hỏi:** AdamW khác Adam ở đâu? Warmup để làm gì? Còn `clip_grad_norm` và fp16?
- **Trả lời:**
  - **AdamW** tách weight decay ra khỏi gradient: trọng số bị co trực tiếp theo θ ← θ − η·λ·θ, thay vì cộng λθ vào gradient rồi bị chia cho căn bậc hai của moment bậc hai như Adam. Nhờ vậy regularization đúng nghĩa hơn.
  - **Warmup 10%** cho learning rate tăng tuyến tính từ 0 trong 10% số bước đầu, sau đó giảm tuyến tính về 0. Lúc đầu lớp phân loại còn ngẫu nhiên nên gradient lớn và nhiễu. Bước nhỏ ban đầu tránh phá hỏng trọng số tiền huấn luyện.
  - **Clip norm 1,0** giới hạn độ lớn của vector gradient, chống bùng nổ gradient.
  - **fp16 kèm `GradScaler`**: nhân loss với một hệ số lớn trước khi lan truyền ngược để gradient nhỏ không bị làm tròn về 0 (underflow) ở định dạng 16 bit, sau đó chia lại trước khi cập nhật.
- **Bẫy:** nói "warmup để tăng tốc hội tụ". Mục đích chính là ổn định giai đoạn đầu.

**🟠 A8. Hỏi:** Sao huấn luyện cố định 10 epoch, không dùng early stopping trên dev?
- **Trả lời:** Siêu tham số được đặt trước để dev và test không ảnh hưởng tới việc huấn luyện. Dev chỉ có 143 cặp, nên chọn epoch trên đó sẽ chọn theo nhiễu. Đây là giá trị chưa tinh chỉnh, nằm trong khoảng 2 đến 10 epoch thường dùng khi fine-tune BERT trên dữ liệu nhỏ.
- **Hỏi tiếp:** "Có quá khớp không?" **[XÁC NHẬN]**: báo cáo có đường loss theo epoch cho RE không? Nếu không có thì nói thẳng là chưa vẽ đường học, và đây là việc nên bổ sung.

**🟠 A9. Hỏi:** Ba seed lấy trung bình xác suất. Sao không bỏ phiếu đa số? Đặt seed rồi kết quả có tái lập 100% không?
- **Trả lời:**
  - Trung bình xác suất giữ được thông tin mô hình chắc chắn tới mức nào. Bỏ phiếu thì mất thông tin đó. Với ba mô hình và ngưỡng 0,5, hai cách thường cho kết quả gần nhau.
  - Ensemble giảm **phương sai** do khởi tạo lớp phân loại và thứ tự dữ liệu, điều quan trọng khi dữ liệu nhỏ.
  - Đặt seed cho `random`, `numpy`, `torch` và CUDA chưa bảo đảm tái lập tuyệt đối trên GPU, vì một số phép tính dùng thuật toán không tất định. Mô hình đã lưu thì cho kết quả suy luận cố định.
- **Bẫy:** khẳng định "chạy lại ra y hệt". Chỉ nói "tái lập được trong sai số nhỏ, còn mô hình đã lưu thì cho kết quả cố định".

**🟢 A10. Hỏi:** BERT, RoBERTa và PhoBERT khác nhau thế nào? Vì sao PhoBERT có thể bị thiệt trong thực nghiệm của em?
- **Trả lời:**
  - RoBERTa giữ kiến trúc BERT nhưng bỏ nhiệm vụ đoán câu tiếp theo (NSP), che token động, dùng nhiều dữ liệu hơn và batch lớn hơn.
  - PhoBERT là RoBERTa cho tiếng Việt, tiền huấn luyện trên văn bản đã **tách từ** (ví dụ "bệnh_nhân").
  - ViHealthBERT tiền huấn luyện tiếp trên văn bản y tế.
  - Khóa luận đưa vào văn bản mức âm tiết cho mọi mô hình, nên PhoBERT nhận đầu vào khác lúc tiền huấn luyện.

---

## B. Thống kê và đánh giá (hội đồng hay đào sâu nhất)

**🔴 B1. Hỏi:** Micro-F1 "trên các nhãn dương" tính cụ thể thế nào?
- **Hỏi tiếp:** Mô hình có thể đoán sai **loại** quan hệ không, hay chỉ có thể sai có hoặc không?
- **Trả lời:**
  - Cộng dồn TP, FP, FN của 5 quan hệ, **không tính NO_RELATION**, rồi tính P = TP/(TP+FP), R = TP/(TP+FN), F1 = 2PR/(P+R).
  - Vì mỗi kiểu cặp chỉ có đúng một quan hệ hợp lệ, mô hình **không thể nhầm loại quan hệ**, chỉ có thể sai ở chỗ có hay không. Bài toán thực chất là phân loại nhị phân trên từng kiểu cặp.
  - Trên tập kiểm tra, ViHealthBERT có TP = 117, FP = 17, FN = 19, nên P = 0,873, R = 0,860, F1 = 0,867.
- **Bẫy:** nói micro-F1 "là trung bình F1 các quan hệ". Đó là macro.

**🔴 B2. Hỏi:** Khoảng tin cậy bootstrap tính thế nào? Mô tả từng bước.
- **Hỏi tiếp 1:** Lấy mẫu lại theo cặp hay theo câu? Vì sao?
- **Hỏi tiếp 2:** 1.000 lần lặp có đủ không? Là khoảng phân vị hay BCa?
- **Hỏi tiếp 3:** Tập kiểm tra có bao nhiêu câu?
- **Trả lời:**
  - Tập kiểm tra có **95 câu, 212 cặp, 136 cặp dương**.
  - Mỗi lần lặp, rút **có hoàn lại** 95 câu (nhóm theo văn bản đã chuẩn hóa), lấy mọi cặp của các câu đó rồi tính F1. Lặp 1.000 lần (seed 13), sắp xếp kết quả, lấy giá trị ở vị trí 2,5% và 97,5%. Đây là **khoảng phân vị**, không phải BCa.
  - Lấy theo câu vì các cặp trong cùng câu **không độc lập** (cùng ngữ cảnh, cùng thực thể). Lấy theo cặp sẽ cho khoảng hẹp giả tạo. Đây là cluster bootstrap.
  - Mình đã chạy lại với 10.000 lần lặp và được kết quả gần như trùng (ví dụ chênh lệch so với rule-based là [0,406; 0,584], so với [0,401; 0,578] trong báo cáo), nên 1.000 lần là đủ cho hai chữ số thập phân.
- **Bẫy:** không biết bootstrap "không cần giả định phân phối". Đây là lý do chọn nó cho F1, một đại lượng không có công thức phương sai đơn giản.

**🔴 B3. Hỏi:** Khoảng tin cậy của ViHealthBERT [0,805; 0,918] và của SVM [0,781; 0,898] chồng lên nhau. Vậy sao em còn tính "bootstrap ghép cặp"?
- **Trả lời:**
  - Hai khoảng chồng nhau **không đủ** để kết luận không khác biệt, và hai khoảng tách nhau là một tiêu chí quá khắt khe.
  - Ghép cặp nghĩa là dùng **cùng một mẫu rút** cho cả hai phương pháp rồi lấy hiệu. Câu nào khó thì khó cho cả hai, nên phần biến thiên chung bị triệt tiêu và khoảng tin cậy của hiệu hẹp hơn nhiều so với hai khoảng riêng.
  - Kết luận dựa vào việc khoảng của **hiệu** có chứa 0 hay không. Điều này tương đương kiểm định hai phía ở mức 5%.

**🔴 B4. Hỏi:** Em so ViHealthBERT với 9 phương pháp. Có hiệu chỉnh đa so sánh không?
- **Trả lời trung thực:** Báo cáo không hiệu chỉnh. Mình đã tính thêm (10.000 lần lặp, Bonferroni cho 9 phép so sánh, tức khoảng 99,44%):

  | So với | Khoảng 95% | Khoảng sau Bonferroni | Còn có ý nghĩa? |
  |---|---|---|---|
  | Rule-based | [0,406; 0,584] | [0,366; 0,617] | Có |
  | Nối thực thể gần nhất | [0,186; 0,330] | [0,156; 0,358] | Có |
  | Logistic Regression, đặc trưng | [0,069; 0,192] | [0,048; 0,215] | Có |
  | **Luôn trả lời có quan hệ** | [0,019; 0,149] | **[−0,013; 0,175]** | **Không** |
  | SVM, LR TF-IDF, PhoBERT, XLM-R, nhãn LLM | chứa 0 | chứa 0 | Không (như báo cáo) |

- **Cách nói:** Kết luận chính của câu hỏi nghiên cứu 1 (vượt rule-based) vẫn vững sau hiệu chỉnh. Riêng việc vượt mốc "luôn trả lời có quan hệ" chỉ có ý nghĩa ở mức từng phép so sánh riêng lẻ.
- **Bẫy:** không biết Bonferroni là gì. Bonferroni chia mức ý nghĩa 0,05 cho số phép so sánh, để xác suất có ít nhất một kết luận sai trong cả họ so sánh không vượt 5%. Với 9 phép so sánh độc lập không hiệu chỉnh, xác suất đó là 1 − 0,95⁹ ≈ 37%.

**🔴 B5. Hỏi:** Kappa 0,716 tính thế nào? Từ số đó suy ra mức đồng ý ngẫu nhiên là bao nhiêu?
- **Trả lời:**
  - κ = (p_o − p_e) / (1 − p_e). Trong đó p_o là tỉ lệ đồng ý quan sát được, p_e là tỉ lệ đồng ý kỳ vọng nếu hai bên gán ngẫu nhiên theo phân bố nhãn của từng bên.
  - Trên tập kiểm tra, p_o = 0,835 (độ chính xác ở Bảng 3.6) và κ = 0,716, suy ra p_e ≈ (0,835 − 0,716) / (1 − 0,716) ≈ **0,42**.
- **Hỏi tiếp:** "Nghịch lý kappa" là gì?
  - Khi một lớp chiếm áp đảo, p_e rất cao, nên kappa có thể thấp dù tỉ lệ đồng ý cao. Thang Landis và Koch chỉ là quy ước, không phải chuẩn thống kê.

**🔴 B6. Hỏi:** Em so nhãn LLM với nhãn chuyên gia, mà chuyên gia lại sửa trên chính nhãn LLM. Phép so sánh này có ý nghĩa gì?
- **Trả lời:**
  - Đây là điểm yếu phương pháp quan trọng nhất. Nhãn chuyên gia có **hiệu ứng mỏ neo**: chuyên gia dễ giữ nhãn LLM trong những trường hợp lưng chừng. Vì vậy F1 0,865 và kappa 0,716 là **cận trên** chất lượng thật của LLM.
  - Điều này cũng áp dụng cho dòng "nhãn LLM" trong Bảng 4.4. ViHealthBERT "ngang LLM" được chấm trên nhãn có thể thiên về LLM, nên nếu có thiên lệch thì nó **có lợi cho LLM**.
  - Cách khắc phục: một người thứ hai gán **độc lập, không thấy nhãn LLM** trên tập kiểm tra, rồi đo kappa giữa hai người và giữa từng người với LLM. Đây là hướng phát triển số 1.
- **Bẫy:** nói "chuyên gia duyệt nên nhãn hoàn toàn khách quan".

**🔴 B7. Hỏi:** F1 0,867 có phải là chất lượng RE khi hệ thống chạy thật không?
- **Trả lời:**
  - Không. Con số này đo trên **thực thể chuẩn đã qua kiểm tra VALID**: đúng span, đúng loại, không phải thực thể rác. Khi chạy thật, RE nhận thực thể từ NER với F1 khớp chặt khoảng 0,62, kèm các thực thể sai kiểu mà danh sách chặn chưa lọc hết.
  - Vì cặp đúng cần **cả hai** thực thể đúng, nếu coi lỗi độc lập thì chất lượng toàn hệ thống có thể giảm theo cấp số nhân. Ước lượng thô: 0,62² × 0,87 ≈ 0,33 với khớp chặt. Đây là ước lượng minh họa, **không phải số đo**.
  - Vì vậy câu hỏi nghiên cứu 2 chỉ được trả lời định tính, và đo RE toàn hệ thống là hướng phát triển số 1.
- **Bẫy:** đưa ước lượng 0,33 ra như một kết quả. Chỉ dùng nó nếu bị ép hỏi "khoảng bao nhiêu", và nói rõ là ước lượng.

**🟠 B8. Hỏi:** Sao không báo cáo PR-AUC hay ROC-AUC, khi mô hình có xác suất?
- **Trả lời:** F1 tại ngưỡng 0,5 phản ánh đúng quyết định hệ thống đưa ra. AUC đánh giá thứ hạng trên mọi ngưỡng, hữu ích khi muốn chọn ngưỡng. Có thể bổ sung PR-AUC vì nó hợp hơn ROC-AUC khi lớp lệch. Dữ liệu (xác suất từng cặp) đã có trong `bert_vihealthbert.json`.

**🟠 B9. Hỏi:** Dev chỉ có 143 cặp. Sai số của F1 trên dev khoảng bao nhiêu? Chọn mô hình trên dev như vậy có tin được không?
- **Trả lời:** Với khoảng 96 cặp dương, độ rộng khoảng tin cậy 95% của F1 vào khoảng ±0,06 đến ±0,07 (trên test, với 136 cặp dương, đã là khoảng ±0,057). Mức này lớn hơn chênh lệch giữa ba bộ mã hóa (0,800 / 0,772 / 0,761). Vì vậy việc chọn ViHealthBERT trên dev **không mạnh về thống kê**. Lý do giữ lựa chọn là quy tắc đặt trước, và trên test ba mô hình cũng không khác biệt có ý nghĩa.

---

## C. Dữ liệu và quy trình gán nhãn

**🔴 C1. Hỏi:** Tập kiểm tra quan hệ chỉ gồm cặp mà LLM đánh **cả hai** thực thể VALID. Vậy tập kiểm tra có bị chọn lọc theo LLM không?
- **Trả lời:**
  - Có. Phân bố của tập kiểm tra phụ thuộc vào quyết định VALID/INVALID của LLM, bước mà chuyên gia không duyệt. Trên tập kiểm tra, 213/588 lượt đề cập bị đánh INVALID, và 82/177 câu có cặp ứng viên bị loại hẳn.
  - Hệ quả là kết quả RE đo trên những cặp "sạch" theo nhận định của LLM. Nếu LLM loại nhầm các cặp khó, F1 sẽ bị đẩy lên.
  - Cách khắc phục: cho chuyên gia duyệt luôn bước kiểm tra thực thể, hoặc ít nhất duyệt một mẫu các thực thể INVALID để đo tỉ lệ loại nhầm.

**🟠 C2. Hỏi:** Phân tầng khi chia 8:1:1 làm thế nào cụ thể? Một câu có nhiều quan hệ thì thuộc tầng nào?
- **Trả lời:** Mỗi câu được gán vào tầng của **quan hệ hiếm nhất** mà nó có cặp ứng viên, theo thứ tự diagnosed_by, has_dosage, treated_by, treated_by_procedure, located_at. Câu không có cặp ứng viên thuộc một tầng riêng. Sau đó mỗi tầng được chia 8:1:1 với seed cố định. Chia ở **mức câu**, sau khi bỏ câu trùng, nên một câu không thể nằm ở hai tập.
- **Hỏi tiếp:** "Hai câu gần giống nhau thì sao?" Báo cáo có kiểm tra trùng chuỗi 8 từ (mục 4.1.5). **[XÁC NHẬN]** bước kiểm tra này đã chạy trên phép chia 8:1:1 hay chỉ trên phép chia gốc.

**🟠 C3. Hỏi:** Prompt được tinh chỉnh 4 vòng trên cùng một mẫu thử 353 cặp. F1 0,819 trên mẫu đó có đáng tin không?
- **Trả lời:** Không nên tin như một con số khách quan, vì đó là dữ liệu dùng để chỉnh prompt (tương tự lỗi huấn luyện). Bằng chứng khách quan là dev (0,846) và test (0,865), hai tập không dùng khi chỉnh prompt. Cả hai đều tăng khi thêm bước phản biện.

**🟠 C4. Hỏi:** Temperature là gì về mặt toán? Temperature 0 với API OpenAI có tất định không?
- **Trả lời:**
  - Xác suất token là softmax(z / T). T → 0 thì gần như luôn chọn token có xác suất lớn nhất (greedy). T lớn thì phân bố phẳng hơn, đầu ra đa dạng hơn.
  - Với API, temperature 0 **không bảo đảm tất định tuyệt đối** do phần cứng và cách gộp batch phía máy chủ. Vì vậy khóa luận **lưu lại mọi phản hồi** để tái lập.

**🟠 C5. Hỏi:** Self-consistency gốc (Wang và cộng sự, 2023) dùng cho chuỗi suy luận. Em dùng cho gán nhãn có đúng tinh thần không?
- **Trả lời:** Ý tưởng gốc là lấy nhiều đường suy luận rồi chọn đáp án nhiều nhất. Khóa luận áp dụng ý tưởng **lấy đa số qua nhiều lần lấy mẫu** cho nhãn phân loại, và chỉ gọi thêm khi câu có dấu hiệu bất định. Nên nói là "dựa trên ý tưởng của", không nói là "áp dụng nguyên phương pháp".

**🟠 C6. Hỏi:** Bước phản biện chỉ đổi nhãn khi LLM "tự đánh giá độ tin cậy cao". Độ tin cậy LLM tự khai có đáng tin không?
- **Trả lời:** Độ tin cậy LLM tự khai thường **hiệu chỉnh kém** (calibration). Vì vậy kết quả của bước này được kiểm chứng bằng nhãn chuyên gia: F1 tăng trên dev và test, chủ yếu nhờ recall, còn precision gần như giữ nguyên. Đó là bằng chứng thực nghiệm, không dựa vào độ tin cậy tự khai.

**🟠 C7. Hỏi:** Mô hình gpt-5.4 sau này bị ngừng hỗ trợ thì quy trình còn tái lập được không?
- **Trả lời:** Nhãn đã sinh tái lập được nhờ lưu toàn bộ yêu cầu và phản hồi. Chạy lại quy trình trên dữ liệu **mới** thì cần mô hình thay thế, và chất lượng phải đo lại với chuyên gia. Đây là hạn chế chung của mọi quy trình dựa vào API đóng.

**🟢 C8. Hỏi:** Giấy phép VietMed-NER có cho phát hành dữ liệu phái sinh không? Em có định công bố bộ dữ liệu quan hệ không?
- **[XÁC NHẬN]** giấy phép của VietMed-NER và dự định công bố (repo có thư mục `data/hf_release/` chưa commit).

---

## D. NER

**🔴 D1. Hỏi:** "Khớp nới lỏng" định nghĩa chính xác thế nào? Một dự đoán giao với hai thực thể chuẩn thì tính ra sao?
- **Trả lời:** Một dự đoán được tính đúng nếu **cùng loại** và **span giao nhau** với một thực thể chuẩn.
- **[XÁC NHẬN]** cách ghép một-một: một dự đoán có được tính đúng cho nhiều thực thể chuẩn không? Nếu cho phép thì TP có thể bị đếm dư. Mở hàm chấm điểm NER trong `eval/` để chắc chắn trước khi trả lời.

**🟠 D2. Hỏi:** Sao không thêm lớp CRF lên BERT để bảo đảm chuỗi nhãn hợp lệ?
- **Trả lời:** Mô hình NER được **kế thừa** nguyên trạng, không có CRF. Với BERT, lợi ích của CRF thường nhỏ vì attention đã nắm ngữ cảnh hai phía. Lỗi chính của hệ thống là ranh giới span và nhãn gốc không nhất quán, không phải chuỗi BIO sai. Có thể thử như một hướng mở rộng.

**🟠 D3. Hỏi:** Ánh xạ 18 sang 6 loại làm trước hay sau khi chấm điểm? Nếu mô hình đoán FOODDRINK cho "sữa" thì sao?
- **Trả lời:** Ánh xạ làm **sau khi dự đoán**. Thực thể thuộc loại bị loại (như FOODDRINK) bị bỏ, không tính là dự đoán. Chấm 6 loại thì so với nhãn chuẩn cũng đã ánh xạ theo cùng bảng. DRUG có precision thấp (0,57) chính vì mô hình gán DRUG cho thực phẩm, mỹ phẩm, trong khi nhãn chuẩn xếp chúng vào loại đã bị loại.

**🟠 D4. Hỏi:** Chia đoạn văn bản dài có chồng lấn không? Thực thể nằm ngay chỗ cắt thì sao?
- **Trả lời:** Chia ưu tiên tại ranh giới câu (dấu câu), rồi mới tới ngưỡng số từ.
- **[XÁC NHẬN]** trong `ner/preprocessor.py` có cửa sổ chồng lấn không. Nếu không có thì nói thẳng là thực thể bị cắt ngang ranh giới có thể bị tách đôi. Trên VietMed-NER không xảy ra vì câu dài nhất chỉ khoảng 40 từ.

---

## E. Chuẩn hóa mã

**🔴 E1. Hỏi:** Precision ICD-10 bằng 1,000, tức là hệ thống không bao giờ sai?
- **Trả lời:**
  - Không nên hiểu như vậy. Trên tập test, hệ thống trả lời **87 dạng**, tức 0,354 × 246 dạng có mã, và cả 87 đều đúng **so với nhãn LLM**.
  - Theo **quy tắc ba**, khi 0/n sai thì cận trên 95% của tỉ lệ sai khoảng 3/n = 3/87 ≈ 3,4%. Vậy precision thật có cận dưới khoảng **0,966**.
  - Từ chối đúng 65/66 dạng NIL (98,5%).
  - RxNorm chỉ có **47 dạng có mã**, đúng 30 (0,638, khoảng tin cậy 0,50 đến 0,78). Mẫu này nhỏ, khoảng tin cậy rộng.
- **Bẫy:** quên rằng nhãn của tập đánh giá chuẩn hóa do LLM gán.

**🟠 E2. Hỏi:** `token_set_ratio` hoạt động thế nào? Sao "nhồi máu" khớp 100 với "nhồi máu lách"?
- **Trả lời:**
  - Hàm tách hai chuỗi thành tập từ, rồi so sánh ba chuỗi: phần giao, phần giao + phần còn lại của A, phần giao + phần còn lại của B. Kết quả là điểm cao nhất trong các cặp so sánh đó.
  - Khi tập từ của A nằm trọn trong B, chuỗi "phần giao" trùng với A, nên điểm bằng 100.
  - `fuzz.ratio` là độ tương đồng chuẩn hóa từ khoảng cách Indel (chỉ chèn và xóa): 100 × (1 − d / (|A| + |B|)).
  - Vì vậy hệ thống thêm các ràng buộc: tỉ lệ độ dài ≥ 0,60, Jaccard ≥ 0,40, từ đầu của tên chuẩn phải xuất hiện trong câu hỏi, và mọi từ nội dung phải có mặt (so khớp ≥ 80).
- **Bẫy:** nói `ratio` là Levenshtein thuần. RapidFuzz dùng Indel, không có phép thay thế.

**🟠 E3. Hỏi:** Độ chính xác 0,354 tính trên mẫu số nào? Có tính dạng NIL không?
- **Trả lời:** Mẫu số là **246 dạng có mã** (accuracy = coverage = 0,354 vì mọi câu trả lời đều đúng). Dạng NIL được đo riêng bằng tỉ lệ từ chối đúng. Theo đề cập (nhân với tần suất) là một con số khác. Phải nói rõ đang dùng đơn vị nào.

**🟠 E4. Hỏi:** RxNorm có những loại khái niệm nào? Mã 7646 là loại gì?
- **Trả lời:** RxNorm có các loại như IN (hoạt chất), SCD (thuốc lâm sàng: hoạt chất + hàm lượng + dạng bào chế), SBD (thuốc biệt dược)… Hệ thống chuẩn hóa về **mức hoạt chất**, ví dụ omeprazole có RxCUI 7646, vì lời nói hiếm khi đủ hàm lượng và dạng bào chế. Tra qua RxNav: khớp chính xác trước, sau đó `approximateTerm` chỉ nhận ứng viên đầu khi `fuzz.ratio` ≥ 90.
- **[XÁC NHẬN]** hệ thống có lọc theo loại khái niệm (TTY = IN) không, hay nhận mọi RxCUI trả về.

**🟢 E5. Hỏi:** Sao không dùng LLM để gán mã lúc chạy thật?
- **Trả lời:** Chi phí và độ trễ theo từng lần gọi, phải gửi dữ liệu y tế ra ngoài, LLM có thể **bịa mã** không tồn tại, và khó giải thích quyết định. Cách tra danh mục có ràng buộc luôn trả về mã có thật kèm lý do khớp.

---

## F. Hệ thống phần mềm

**🟠 F1. Hỏi:** Endpoint `/api/analyze` viết bằng `def` hay `async def`? Nhiều người gọi cùng lúc thì chuyện gì xảy ra?
- **Trả lời:**
  - Viết bằng `def` thường (`server/main.py`), nên FastAPI chạy nó trong **threadpool** và không chặn vòng lặp sự kiện.
  - Bên trong, một **khóa** (`threading.Lock`) bảo đảm mỗi lúc chỉ một văn bản được suy luận, vì luồng xử lý không an toàn khi chạy song song và mô hình chỉ nạp một bản. Các yêu cầu khác phải chờ.
  - PyTorch nhả GIL khi tính toán, và số luồng CPU được đặt bằng `torch.set_num_threads`.
  - Mở rộng: nhiều worker (mỗi worker một bản mô hình), hàng đợi tác vụ, hoặc gom batch nhiều văn bản.
- **Bẫy:** nói "FastAPI bất đồng bộ nên xử lý song song được". Suy luận ở đây là tuần tự.

**🟠 F2. Hỏi:** Hệ thống tốn bao nhiêu RAM? Ba seed nghĩa là chạy mô hình ba lần?
- **Trả lời:**
  - Đúng, mỗi cặp phải qua **3 lượt** forward, nên chi phí RE gấp 3 lần.
  - Trọng số lưu ở fp16 (khoảng 270 MB mỗi seed, tổng khoảng 810 MB) nhưng được nạp lên **fp32** khi chạy (`v.float()`), nên phần RE chiếm khoảng 1,6 GB RAM, chưa tính NER (khoảng 0,5 GB).
  - Cách giảm: chưng cất (distill) ba seed thành một mô hình, lượng tử hóa INT8, hoặc xuất ONNX.
- **[XÁC NHẬN]** RAM thực tế đo bằng `docker stats` nếu muốn nói con số cụ thể.

**🟢 F3. Hỏi:** Docker multi-stage build là gì? Vì sao dùng volume?
- **Trả lời:** Giai đoạn đầu dùng image Node để build giao diện. Giai đoạn sau chỉ chép thư mục `dist` sang image Python, nên image cuối không chứa Node và `node_modules`. Volume giữ tệp SQLite bên ngoài vòng đời container, nên tạo lại container không mất dữ liệu.

**🟢 F4. Hỏi:** Bảo mật: em có kiểm tra đầu vào không? Có chống SQL injection hay XSS không?
- **Trả lời:**
  - Giao diện giới hạn 2.000 ký tự. **[XÁC NHẬN]** phía server có giới hạn độ dài trong `AnalyzeRequest` không.
  - Truy vấn đi qua SQLAlchemy ORM với tham số hóa, nên tránh được SQL injection.
  - React tự escape nội dung khi render, nên hạn chế XSS.
  - Bản demo chưa có xác thực. Đây là giới hạn đã nêu.

---

## G. Đồ thị tri thức

**🟠 G1. Hỏi:** Nút "Đau, không đặc hiệu" (R52.9) nối với đại tràng, ruột… Có phải các nút chung chung làm đồ thị nhiễu không?
- **Trả lời:** Đúng. Mọi cách nói "đau" được gộp về một mã chung R52.9, nên nút này thành **hub** nối tới nhiều bộ phận. Cách khắc phục: gộp bệnh với vị trí thành khái niệm cụ thể hơn (đau + bụng thành R10.4), hoặc không gộp các mã "không đặc hiệu" thành một nút.

**🟢 G2. Hỏi:** Sao không dùng Neo4j hay RDF?
- **Trả lời:** Quy mô khoảng 1.300 nút và 470 cạnh nên dựng đồ thị trong bộ nhớ là đủ và đơn giản. Neo4j hợp khi cần truy vấn đường đi phức tạp trên đồ thị lớn. RDF hợp khi cần liên kết với ontology chuẩn như UMLS.

---

## H. Câu hỏi về quá trình làm và tính trung thực

**🔴 H1. Hỏi:** Em có dùng công cụ AI để viết code hoặc báo cáo không? Phần nào em tự làm?
- **Gợi ý:** Trả lời **thật**, theo đúng mức em đã dùng, và nhấn vào những quyết định do em đưa ra: thiết kế hướng dẫn gán nhãn, bố trí thí nghiệm, chọn baseline, quy tắc chọn mô hình đặt trước, phân tích lỗi. Hội đồng sẽ kiểm tra bằng cách hỏi chi tiết các chuỗi A và B ở trên. Vì vậy cách phòng thủ tốt nhất là **nói được bằng lời của mình** từng công thức và từng dòng code then chốt.
- **Danh sách tự kiểm tra:** giải thích được, không cần nhìn tài liệu:
  1. `train_predict()`
  2. `PairClassifier.forward()`
  3. `bootstrap()`
  4. Năm ràng buộc an toàn trong `icd10.py`
  5. Luồng xử lý một yêu cầu `/api/analyze`

**🟠 H2. Hỏi:** Em đã làm lại dữ liệu RE mấy lần? Vì sao báo cáo cuối không còn dữ liệu sinh?
- **Trả lời gọn:** Bộ dữ liệu cũ bị thay vì 43% cặp âm chứa thực thể sai kiểu (mục 3.3.3.1). Dữ liệu sinh đã thử nhưng **không cải thiện có ý nghĩa** trên tập kiểm tra (vihealthbert_synth 0,850 so với 0,867), nên bị bỏ để kết luận gọn. Đừng sa vào kể lịch sử các phiên bản.

---

## I. Năm câu hỏi "định nghĩa một câu" hay bị hỏi bất ngờ

| Khái niệm | Một câu |
|---|---|
| Fine-tune | Huấn luyện tiếp toàn bộ mô hình đã tiền huấn luyện trên dữ liệu có nhãn của bài toán đích |
| Overfitting | Mô hình khớp nhiễu của tập huấn luyện nên tốt trên train nhưng kém trên dữ liệu mới |
| Dropout | Tạm tắt ngẫu nhiên một tỉ lệ nơ-ron khi huấn luyện để mô hình không phụ thuộc vào một vài đặc trưng |
| Softmax | Biến vector điểm thành phân bố xác suất: exp(zᵢ) / Σ exp(zⱼ) |
| Gradient clipping | Co vector gradient về độ dài tối đa cho trước để tránh bước cập nhật quá lớn |

---

## Gợi ý ôn

1. Ôn **chuỗi B** trước (thống kê). Đây là phần hội đồng dễ đào sâu nhất và dễ trả lời sai nhất.
2. Tập nói to câu trả lời cho **B6, B7, C1**. Ba câu này cùng một ý: kết quả RE là cận trên, đo trong điều kiện sạch. Nói chủ động, đừng để hội đồng phải "bắt" ra.
3. Các chỗ **[XÁC NHẬN]**: mở code hoặc dữ liệu kiểm tra trước buổi bảo vệ, đặc biệt là D1 (cách chấm khớp nới lỏng) và C2 (kiểm tra trùng 8 từ trên phép chia 8:1:1).
