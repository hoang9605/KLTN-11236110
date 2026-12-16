"""Dựng slide bảo vệ khóa luận (16:9) bằng python-pptx.
Bố cục: header có logo NEU, footer thông tin sinh viên, nửa trái hình, nửa phải nội dung.
Một font duy nhất: Times New Roman. Trích dẫn APA 7 trong câu dạng (Tác giả, năm).
Chạy:  python build_slides.py   (cần chạy make_slide_figures.py trước)"""
import re
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
FIG, LOGO = HERE / "figures", HERE / "logos"
OUT = HERE / "SLIDE_BAO_VE_NguyenHaiHoang_11236110.pptx"

FONT = "Times New Roman"
BLUE, RED, GOLD = RGBColor(0x00, 0x50, 0x88), RGBColor(0xC8, 0x20, 0x2F), RGBColor(0xF8, 0xC0, 0x0A)
INK, MUTED, WHITE = RGBColor(0x1A, 0x1A, 0x1A), RGBColor(0x4D, 0x4D, 0x4D), RGBColor(0xFF, 0xFF, 0xFF)
TINT = RGBColor(0xE5, 0xEE, 0xF5)

SW, SH = 13.333, 7.5
HEAD_H, FOOT_Y = 0.95, 7.05
TITLE_Y = 1.08
BODY_Y, BODY_H = 1.80, 5.10
LEFT_X, HALF_W = 0.45, 6.10
RIGHT_X, RIGHT_W = 6.95, 5.93
N_MAIN = 11  # số slide nội dung, không tính tài liệu tham khảo

STUDENT = "Nguyễn Hải Hoàng  |  MSSV 11236110  |  Lớp CNTT 65B  |  GVHD: TS Phạm Minh Hoàn"
TOPIC = "HỆ THỐNG TRÍCH XUẤT THỰC THỂ, QUAN HỆ VÀ CHUẨN HÓA THÔNG TIN Y TẾ TỪ VĂN BẢN TIẾNG VIỆT"


# ------------------------------------------------------------------ tiện ích chữ
def set_font(run, size, bold=False, italic=False, color=INK):
    f = run.font
    f.name, f.size, f.bold, f.italic = FONT, Pt(size), bold, italic
    f.color.rgb = color
    rpr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rpr, qn(tag))
        el.set("typeface", FONT)


def add_runs(par, text, size, color=INK, bold=False, italic=False, hi=BLUE):
    """**đậm màu nhấn**, *nghiêng*."""
    for part in re.split(r"(\*\*.+?\*\*|\*.+?\*)", text):
        if not part:
            continue
        r = par.add_run()
        if part.startswith("**"):
            r.text = part[2:-2]
            set_font(r, size, True, italic, hi)
        elif part.startswith("*"):
            r.text = part[1:-1]
            set_font(r, size, bold, True, color)
        else:
            r.text = part
            set_font(r, size, bold, italic, color)


def bullet(par, kind, size, level_indent=0.30):
    """kind: 'dot' -> bullet tròn; 'num' -> 1. 2. 3.; None -> không bullet."""
    pPr = par._p.get_or_add_pPr()
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum", "a:buFont", "a:buClr", "a:buSzPct"):
        for el in pPr.findall(qn(tag)):
            pPr.remove(el)
    if kind is None:
        pPr.set("marL", "0")
        pPr.set("indent", "0")
        etree.SubElement(pPr, qn("a:buNone"))
        return
    pPr.set("marL", str(int(Inches(level_indent))))
    pPr.set("indent", str(int(-Inches(level_indent))))
    clr = etree.SubElement(pPr, qn("a:buClr"))
    etree.SubElement(clr, qn("a:srgbClr")).set("val", "005088")
    if kind == "dot":
        etree.SubElement(pPr, qn("a:buSzPct")).set("val", "100000")
        etree.SubElement(pPr, qn("a:buFont")).set("typeface", FONT)
        etree.SubElement(pPr, qn("a:buChar")).set("char", "•")
    else:
        etree.SubElement(pPr, qn("a:buFont")).set("typeface", FONT)
        etree.SubElement(pPr, qn("a:buAutoNum")).set("type", "arabicPeriod")


def textbox(slide, x, y, w, h, anchor=MSO_ANCHOR.MIDDLE, margin=0.10):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    return tf


def rect(slide, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = color
    s.line.fill.background()
    s.shadow.inherit = False
    return s


def picture_fit(slide, path, x, y, w, h, align="center"):
    """Chèn ảnh vừa khung (x, y, w, h), giữ tỉ lệ, căn giữa."""
    iw, ih = Image.open(path).size
    s = min(w / iw, h / ih)
    pw, ph = iw * s, ih * s
    px = x + (w - pw) / 2 if align == "center" else x
    return slide.shapes.add_picture(str(path), Inches(px), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))


# ------------------------------------------------------------------ khung slide
def chrome(slide, section, page):
    rect(slide, 0, 0, SW, HEAD_H, WHITE)
    picture_fit(slide, LOGO / "NEU_logo.png", 0.35, 0.10, 0.76, 0.76)
    tf = textbox(slide, 1.18, 0.10, 6.5, 0.76, margin=0.04)
    p = tf.paragraphs[0]
    add_runs(p, "TRƯỜNG ĐẠI HỌC KINH TẾ QUỐC DÂN", 15, BLUE, bold=True)
    p2 = tf.add_paragraph()
    add_runs(p2, "TRƯỜNG CÔNG NGHỆ", 12, MUTED, bold=True)
    if section:
        tf = textbox(slide, 7.6, 0.10, 5.38, 0.76, margin=0.04)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.RIGHT
        add_runs(p, section, 13, BLUE, bold=True)
    rect(slide, 0, HEAD_H, SW, 0.045, BLUE)
    rect(slide, 0, HEAD_H, 1.9, 0.045, RED)
    # footer
    rect(slide, 0, FOOT_Y, SW, SH - FOOT_Y, BLUE)
    rect(slide, 0, FOOT_Y, SW, 0.035, GOLD)
    tf = textbox(slide, 0.40, FOOT_Y + 0.035, 10.5, SH - FOOT_Y - 0.035, margin=0.04)
    add_runs(tf.paragraphs[0], STUDENT, 12, WHITE)
    if page:
        tf = textbox(slide, 11.4, FOOT_Y + 0.035, 1.55, SH - FOOT_Y - 0.035, margin=0.04)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.RIGHT
        add_runs(p, page, 12, WHITE, bold=True)


def title(slide, text):
    tf = textbox(slide, LEFT_X, TITLE_Y, SW - 2 * LEFT_X, 0.62, margin=0.04)
    add_runs(tf.paragraphs[0], text, 26, BLUE, bold=True)


def body(slide, blocks):
    """blocks: list các (loại, nội dung). loại: lead | dot | num | sub."""
    tf = textbox(slide, RIGHT_X, BODY_Y, RIGHT_W, BODY_H, margin=0.12)
    first = True
    for kind, txt in blocks:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        if kind == "lead":
            bullet(p, None, 21)
            add_runs(p, txt, 21, BLUE, bold=True, hi=BLUE)
            p.space_after = Pt(10)
        elif kind == "sub":
            bullet(p, None, 18)
            add_runs(p, txt, 18, BLUE, bold=True)
            p.space_before = Pt(8)
            p.space_after = Pt(4)
        else:
            bullet(p, "dot" if kind == "dot" else "num", 18)
            add_runs(p, txt, 18, INK)
            p.space_after = Pt(7)
        p.line_spacing = 1.08


def content_slide(prs, section, page, ttl, fig, blocks):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, section, f"{page} / {N_MAIN}")
    title(s, ttl)
    if fig:
        picture_fit(s, FIG / fig, LEFT_X, BODY_Y, HALF_W, BODY_H)
    body(s, blocks)
    return s


# ------------------------------------------------------------------ nội dung
SEC = {1: "01  ĐẶT VẤN ĐỀ", 2: "02  HỆ THỐNG VÀ DỮ LIỆU", 3: "03  KẾT QUẢ", 4: "04  KẾT LUẬN"}

REFS = [
    "Assi, A., Karabadji, N. E., Elati, M., & Dhifli, W. (2026). Reasoning vs. critic-based verification for biomedical relation extraction with large language models. In *Proceedings of the 3rd Workshop on Prompt Engineering* (CEUR Workshop Proceedings, Vol. 4258, pp. 1–8).",
    "Bộ Y tế. (2020). *Quyết định số 4469/QĐ-BYT ban hành Bảng phân loại quốc tế mã hóa bệnh tật, nguyên nhân tử vong ICD-10 và Hướng dẫn mã hóa bệnh tật theo ICD-10*.",
    "Bộ Y tế. (2025). *Thông tư số 13/2025/TT-BYT hướng dẫn triển khai hồ sơ bệnh án điện tử*.",
    "Holmgren, A. J., Sinsky, C. A., Rotenstein, L., & Apathy, N. C. (2024). National comparison of ambulatory physician electronic health record use across specialties. *Journal of General Internal Medicine, 39*(14), 2868–2870. https://doi.org/10.1007/s11606-024-08930-4",
    "Le-Duc, K., Thulke, D., Tran, H.-P., Vo-Dang, L., Nguyen, K.-N., Hy, T.-S., & Schlüter, R. (2025). Medical spoken named entity recognition. In *Proceedings of the 2025 Conference of the North American Chapter of the Association for Computational Linguistics: Industry Track* (pp. 724–783). https://doi.org/10.18653/v1/2025.naacl-industry.59",
    "Luật sư Việt Nam. (2025, January 13). *Quỹ BHYT chi trả 142.985 tỉ đồng khám chữa bệnh cho hơn 186 triệu lượt người*. https://lsvn.vn/quy-bhyt-chi-tra-142-985-ti-dong-kham-chua-benh-cho-hon-186-trieu-luot-nguoi-a152702.html",
    "Minh, N., Tran, V. H., Hoang, V., Ta, H. D., Bui, T. H., & Truong, S. Q. H. (2022). ViHealthBERT: Pre-trained language models for Vietnamese in health text mining. In *Proceedings of the 13th Language Resources and Evaluation Conference* (pp. 328–337).",
    "Nguyen, D. Q., & Nguyen, A. T. (2020). PhoBERT: Pre-trained language models for Vietnamese. In *Findings of the Association for Computational Linguistics: EMNLP 2020* (pp. 1037–1042).",
    "Nguyễn Hoàng Lan, & Lê Văn Trị. (2020). Thực trạng sai sót trong nhập mã bệnh ICD-10 tại bệnh viện đa khoa tỉnh Quảng Ngãi. *Tạp chí Y Dược học, 10*(3), 27–33. https://doi.org/10.34071/jmp.2020.3.4",
    "VietTimes. (2026, January 2). *Ngành y tế bước vào cuộc lột xác dữ liệu*. https://viettimes.vn/nganh-y-te-buoc-vao-cuoc-lot-xac-du-lieu-post193248.html",
    "Wang, X., Wei, J., Schuurmans, D., Le, Q., Chi, E., Narang, S., Chowdhery, A., & Zhou, D. (2023). Self-consistency improves chain of thought reasoning in language models. In *Proceedings of the 11th International Conference on Learning Representations*.",
    "Zhao, Y., & Goto, S. (2025). *Can frontier LLMs replace annotators in biomedical text mining? Analyzing challenges and exploring solutions* (arXiv:2503.03261). arXiv. https://doi.org/10.48550/arXiv.2503.03261",
]


# Lời nói (ghi chú người trình bày) cho phần mở đầu, khoảng 2 phút cho 3 slide.
NOTE_1 = ("[~20 giây] Em kính chào các thầy cô trong hội đồng. Em là Nguyễn Hải Hoàng, lớp Công nghệ thông tin 65B. "
          "Hôm nay em xin trình bày khóa luận \"Hệ thống trích xuất thực thể, quan hệ và chuẩn hóa thông tin y tế "
          "từ văn bản tiếng Việt\", dưới sự hướng dẫn của TS Phạm Minh Hoàn.")
NOTE_2 = ("[~50 giây, chỉ lần lượt vào từng thẻ số] Năm 2024, Việt Nam có hơn 186 triệu lượt khám, chữa bệnh bảo hiểm y tế. "
          "Đến cuối năm 2025, 1.188 trên hơn 1.650 cơ sở đã có bệnh án điện tử, và theo Thông tư 13, "
          "mọi bệnh viện phải triển khai chậm nhất từ 30/9/2025. "
          "Nhưng số hóa mới chỉ đổi giấy thành tệp: diễn biến bệnh, kết luận khám, lời dặn của bác sĩ vẫn là chữ tự do, "
          "máy không thống kê hay tìm kiếm theo khái niệm được. "
          "Gánh nặng vì vậy rơi vào con người. Một khảo sát năm 2024 trên hơn hai trăm nghìn bác sĩ Hoa Kỳ cho thấy "
          "cứ 8 giờ khám bệnh, bác sĩ mất gần 6 giờ trên hồ sơ điện tử. Ngay tại Việt Nam, khảo sát 800 hồ sơ ở Bệnh viện "
          "Đa khoa tỉnh Quảng Ngãi cho thấy hơn một phần ba hồ sơ, 35,5%, có sai sót khi nhập mã ICD-10. "
          "[dừng một nhịp, chỉ vào dải xanh] Trong khi đó, theo khảo sát của em, tiếng Việt chưa có bộ dữ liệu quan hệ "
          "lâm sàng nào được công bố. Đó là khoảng trống mà khóa luận nhắm tới.")
NOTE_3 = ("[~50 giây] Cụ thể, với một câu bệnh án như thế này, hệ thống cần làm ba việc: nhận diện thực thể, "
          "gán mã ICD-10 cho bệnh và RxNorm cho thuốc, rồi nối các thực thể bằng quan hệ, ví dụ ổ loét nằm ở hang vị, "
          "được chẩn đoán bằng nội soi và điều trị bằng omeprazol. Hình này là đầu ra mong muốn của bài toán. "
          "Với tiếng Việt có ba khó khăn: chưa có dữ liệu quan hệ, tên bệnh ICD-10 khác cách nói thường ngày, "
          "và RxNorm thiếu nhiều thuốc ở Việt Nam. Từ đó khóa luận trả lời ba câu hỏi nghiên cứu như bên phải.")


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def build():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(SW), Inches(SH)

    # 1. Trang bìa: logo NEU ở góc trái (theo quy cách slide của NEU)
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "", f"1 / {N_MAIN}")
    tf = textbox(s, 1.0, 1.45, SW - 2.0, 0.5)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_runs(p, "KHÓA LUẬN TỐT NGHIỆP", 20, MUTED, bold=True)
    tf = textbox(s, 0.8, 1.95, SW - 1.6, 1.75)
    for i, line in enumerate(["HỆ THỐNG TRÍCH XUẤT THỰC THỂ, QUAN HỆ",
                              "VÀ CHUẨN HÓA THÔNG TIN Y TẾ",
                              "TỪ VĂN BẢN TIẾNG VIỆT"]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        p.line_spacing = 1.1
        add_runs(p, line, 30, BLUE, bold=True)
    rect(s, SW / 2 - 1.2, 3.78, 2.4, 0.05, RED)
    info = [("Sinh viên thực hiện", "Nguyễn Hải Hoàng"), ("Mã sinh viên", "11236110"),
            ("Lớp", "CNTT 65B"), ("Giảng viên hướng dẫn", "TS Phạm Minh Hoàn")]
    tf = textbox(s, 3.9, 4.05, 5.6, 2.2, anchor=MSO_ANCHOR.TOP)
    for i, (k, v) in enumerate(info):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        bullet(p, None, 20)
        p.space_after = Pt(6)
        pPr = p._p.get_or_add_pPr()
        tabs = etree.SubElement(pPr, qn("a:tabLst"))
        etree.SubElement(tabs, qn("a:tab")).set("pos", str(int(Inches(2.75))))
        add_runs(p, f"{k}:\t", 20, MUTED)
        add_runs(p, v, 20, INK, bold=True)
    tf = textbox(s, 1.0, 6.35, SW - 2.0, 0.5)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_runs(p, "Hà Nội, 2026", 16, MUTED, italic=True)

    notes(s, NOTE_1)
    # 2. Mở đầu bằng số liệu
    s = content_slide(prs, SEC[1], 2, "Dữ liệu y tế: nhiều nhưng chưa dùng được", "s2_so_lieu.png", [
        ("lead", "Số hóa nhanh, nhưng thông tin vẫn là chữ"),
        ("dot", "Bệnh viện phải triển khai bệnh án điện tử chậm nhất ngày **30/9/2025** (Bộ Y tế, 2025)"),
        ("dot", "Diễn biến bệnh, kết luận khám, lời dặn vẫn là **văn bản tự do**, máy không thống kê, tìm kiếm được"),
        ("dot", "Đề tài: **trích xuất tự động** thực thể, mã chuẩn và quan hệ giữa chúng"),
    ])
    notes(s, NOTE_2)
    # 3. Pipeline hoàn chỉnh, minh họa bằng đầu ra thật của hệ thống
    content_slide(prs, SEC[2], 3, "Pipeline hoàn chỉnh của hệ thống", "s3_hinh21.png", [
        ("lead", "Ba bước từ câu tự do đến bản ghi"),
        ("num", "**NER**: ViHealthBERT (Minh et al., 2022) gán nhãn BIO cho từng từ, giải mã thành 6 loại thực thể kèm vị trí ký tự"),
        ("num", "**Chuẩn hóa**: bệnh sang ICD-10 (Bộ Y tế, 2020), thuốc sang RxNorm"),
        ("num", "**RE**: ghép cặp đúng kiểu, đánh dấu thực thể, phân loại 5 quan hệ"),
        ("dot", "Bản ghi của nhiều văn bản được gộp thành **đồ thị tri thức**"),
    ])
    # 4. Dữ liệu
    content_slide(prs, SEC[2], 4, "Bộ dữ liệu quan hệ", "s4_du_lieu.png", [
        ("lead", "Dữ liệu quan hệ 8:1:1 do chuyên gia duyệt"),
        ("dot", "Nguồn: VietMed-NER, lời nói y tế đã chép thành văn bản, 18 loại thực thể (Le-Duc et al., 2025)"),
        ("dot", "Chia lại **9.264 câu** có phân tầng để mọi tập đều có quan hệ hiếm"),
        ("dot", "Gán nhãn **mọi câu có cặp ứng viên**, không chọn mẫu, giữ phân bố tự nhiên"),
        ("dot", "Hướng dẫn hai bước: kiểm tra thực thể **VALID/INVALID** rồi mới gán quan hệ"),
    ])
    # 5. Quy trình gán nhãn
    content_slide(prs, SEC[2], 5, "Quy trình gán nhãn quan hệ", "s5_gan_nhan.png", [
        ("lead", "LLM gán nhãn trước, chuyên gia duyệt sau"),
        ("dot", "LLM chỉ chọn nhãn cho cặp do chương trình sinh (Zhao & Goto, 2025)"),
        ("dot", "Self-consistency thích ứng, trung bình **1,18** lượt gọi mỗi câu (Wang et al., 2023)"),
        ("dot", "Mô hình mạnh hơn phản biện các cặp đáng nghi (Assi et al., 2026)"),
        ("dot", "Tập kiểm tra: F1 **0,865**, kappa **0,716** so với chuyên gia"),
    ])
    # 6. NER
    content_slide(prs, SEC[3], 6, "Kết quả nhận diện thực thể", "s7_ner.png", [
        ("lead", "Luồng NER vượt rõ hai baseline"),
        ("dot", "Phần em xây dựng: chia đoạn, quy tắc liều, hậu xử lý, ánh xạ 6 loại và hai baseline đối chứng"),
        ("dot", "Toàn luồng, khớp chặt: P **0,564**, R **0,694**, micro-F1 **0,622**; khớp nới lỏng 0,754"),
        ("dot", "So công bằng, chưa áp quy tắc: ViHealthBERT **0,621**, vượt từ điển 0,576 và CRF 0,567 nhờ recall cao hơn"),
        ("dot", "Tốc độ **103 ms** mỗi câu trên CPU"),
    ])
    # 7. Gán mã
    content_slide(prs, SEC[3], 7, "Kết quả gán mã chuẩn", "s8_chuan_hoa.png", [
        ("lead", "Ưu tiên không gán sai hơn gán nhiều"),
        ("dot", "ICD-10 chế độ chặt: độ chính xác **0,354**, gấp khoảng 5 lần khớp chính xác"),
        ("dot", "Precision khi trả lời **1,000**, từ chối đúng **98,5%** dạng không có mã"),
        ("dot", "Mã đúng nằm trong 10 ứng viên đầu ở **69,1%** trường hợp, hợp với kịch bản gợi ý mã"),
        ("dot", "RxNorm: độ chính xác **0,638**, khó nhất là thảo dược và thực phẩm chức năng"),
    ])
    # 8. RE
    content_slide(prs, SEC[3], 8, "Kết quả trích xuất quan hệ", "s9_re.png", [
        ("lead", "Học từ dữ liệu vượt rõ rule-based"),
        ("dot", "ViHealthBERT: P **0,873**, R **0,860**, micro-F1 **0,867**, CI95 [0,805; 0,918]"),
        ("dot", "Hơn rule-based **0,370**, chênh lệch CI95 [0,401; 0,578] không chứa 0"),
        ("dot", "Chưa tách được khỏi SVM TF-IDF 0,847 và PhoBERT 0,848 (Nguyen & Nguyen, 2020)"),
        ("dot", "Ngang nhãn LLM **0,865** nhưng chỉ cần mô hình cỡ base chạy trên máy cá nhân"),
    ])
    # 9. Demo
    s = content_slide(prs, SEC[3], 9, "Hệ thống demo MedKG", None, [
        ("lead", "Từ mô hình tới hệ thống chạy được"),
        ("dot", "Nhập văn bản tự do, trả về thực thể, mã chuẩn và quan hệ"),
        ("dot", "Đồ thị tri thức từ tập test: **1.315** nút, **469** cạnh, mỗi cạnh giữ câu nguồn"),
        ("dot", "Đóng gói trong **một container** Docker, chạy được trên CPU"),
        ("dot", "**115/115** ca kiểm thử tự động đạt"),
    ])
    shot = picture_fit(s, FIG / "s10_giao_dien.png", LEFT_X, BODY_Y, HALF_W, 3.55)
    shot.line.color.rgb = RGBColor(0xA0, 0xA0, 0xA0)
    shot.line.width = Pt(0.75)
    # logo công nghệ lấy nguyên bản từ nguồn chính thức, xếp hai hàng, mỗi logo vừa một ô bằng nhau
    rows = [["Python-logo-notext.png", "PyTorch_logo_black.png", "HuggingFace_logo.png", "FastAPI_logo.png"],
            ["React-icon.png", "SQLite370.png", "Docker_(container_engine)_logo.png"]]
    cw, ch = HALF_W / 4, 0.48
    for r, row in enumerate(rows):
        x0 = LEFT_X + (HALF_W - cw * len(row)) / 2
        for i, f in enumerate(row):
            picture_fit(s, LOGO / f, x0 + i * cw + 0.12, BODY_Y + 3.78 + r * 0.66, cw - 0.24, ch)
    # 10. Kết luận
    content_slide(prs, SEC[4], 10, "Kết luận và hướng phát triển", "s11_cau_hoi.png", [
        ("sub", "Đóng góp chính"),
        ("num", "Bộ dữ liệu quan hệ tiếng Việt do chuyên gia duyệt"),
        ("num", "Quy trình gán nhãn bằng LLM có kiểm chứng"),
        ("num", "Benchmark RE có CI95 và hệ thống MedKG"),
        ("sub", "Hướng phát triển và ứng dụng"),
        ("dot", "Tích hợp vào phần mềm bệnh án điện tử, **gợi ý mã ICD-10 và mã thuốc** khi nhập liệu"),
        ("dot", "Tìm kiếm, thống kê hồ sơ **theo bệnh và theo thuốc** từ đồ thị tri thức"),
        ("dot", "Thử nghiệm trên **bệnh án thật**, có chuyên gia thứ hai đánh giá độc lập"),
    ])
    # 11. Cảm ơn
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, SEC[4], f"{N_MAIN} / {N_MAIN}")
    picture_fit(s, LOGO / "NEU_logo.png", SW / 2 - 1.1, 1.55, 2.2, 2.2)
    tf = textbox(s, 1.0, 4.00, SW - 2.0, 0.9)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_runs(p, "Em xin chân thành cảm ơn!", 36, BLUE, bold=True)
    tf = textbox(s, 1.0, 4.95, SW - 2.0, 0.6)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_runs(p, "Kính mời Hội đồng đặt câu hỏi", 22, MUTED, italic=True)

    # Tài liệu tham khảo (không tính vào số slide)
    chunks = [REFS[i:i + 6] for i in range(0, len(REFS), 6)]
    for part, chunk in enumerate(chunks, 1):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        chrome(s, "TÀI LIỆU THAM KHẢO", "")
        title(s, f"Tài liệu tham khảo ({part}/{len(chunks)})")
        tf = textbox(s, LEFT_X, BODY_Y, SW - 2 * LEFT_X, BODY_H, anchor=MSO_ANCHOR.TOP, margin=0.10)
        for i, ref in enumerate(chunk):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            bullet(p, None, 15)
            pPr = p._p.get_or_add_pPr()
            pPr.set("marL", str(int(Inches(0.5))))
            pPr.set("indent", str(int(-Inches(0.5))))  # thụt dòng treo theo APA
            add_runs(p, ref, 15, INK)
            p.space_after = Pt(8)
            p.line_spacing = 1.05

    # Ghi chú người trình bày: lấy các dòng "> " của từng mục "## Slide N." trong kịch bản
    script = (HERE / "KICH_BAN_BAO_VE_10_PHUT.md").read_text(encoding="utf-8")
    parts = re.split(r"^## Slide (\d+)\.", script, flags=re.M)
    for i in range(1, len(parts), 2):
        section = parts[i + 1].split("\n## ")[0]  # dừng ở mục kế tiếp (vd. kịch bản demo)
        said = [ln[2:].replace("**", "") for ln in section.splitlines() if ln.startswith("> ")]
        notes(prs.slides[int(parts[i]) - 1], "\n".join(said))
    prs.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    build()
