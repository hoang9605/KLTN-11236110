"""Hình cho slide bảo vệ, theo quy ước của figures4papers (scientific-figure-making):
bỏ trục trên/phải, chú thích không khung, ghi số trực tiếp trên hình, viền đen mảnh,
màu theo vai trò (xanh = phương pháp đề xuất, đỏ = baseline/đối chứng, xám = nền, vàng = một điểm nhấn).
Bảng màu đổi sang tông NEU lấy từ logo. Font Times New Roman cho thống nhất với slide.
Mỗi hình có kích thước đúng nửa trái của slide nên cỡ chữ trên hình là cỡ chữ thật khi chiếu.
Số liệu đọc từ tệp kết quả gốc của khóa luận (bản báo cáo v49)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(exist_ok=True)

NEU = {"blue": "#005088", "red": "#C8202F", "gold": "#F8C00A", "gray": "#A0A0A0"}
INK, MUTED, LIGHT = "#1A1A1A", "#4D4D4D", "#CFCECE"
TINT_BLUE, TINT_RED, TINT_GOLD = "#E5EEF5", "#F8E3E5", "#FEF5D9"
TEAL, VIOLET = "#42949E", "#9A4D8E"
TYPE_COLOR = {"CONDITION": NEU["red"], "DRUG": NEU["blue"], "BODY_PART": "#B8860B",
              "TEST": TEAL, "PROCEDURE": VIOLET, "DOSAGE": MUTED}
W, H = 6.1, 5.25  # inch, nửa trái vùng nội dung

plt.rcParams.update({
    "font.family": "Times New Roman", "font.size": 14,
    "axes.spines.right": False, "axes.spines.top": False,
    "axes.linewidth": 1.2, "legend.frameon": False,
    "xtick.major.width": 1.2, "ytick.major.width": 1.2,
    "svg.fonttype": "none", "pdf.fonttype": 42,
})


def J(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8"))


def vn(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=300, facecolor="white")
    plt.close(fig)


def canvas():
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, fc="white", ec=INK, lw=1.2, ls="-", r=0.06):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fc, ec=ec, lw=lw, ls=ls))


def arrow(ax, p, q, color=MUTED, lw=1.4, rad=0.0, style="-|>", ms=12):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=ms, color=color, lw=lw,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))


def text_width(fig, ax, s, size, weight="normal"):
    t = ax.text(0, 0, s, fontsize=size, fontweight=weight)
    fig.canvas.draw()
    bb = t.get_window_extent()
    t.remove()
    return bb.width / fig.dpi


def chip(fig, ax, x, y, label, etype, size=13):
    """Thực thể dạng thẻ: chữ thực thể + tên loại nhỏ, viền theo màu loại. Trả về x kế tiếp."""
    c = TYPE_COLOR[etype]
    tw = text_width(fig, ax, label, size)
    lw_ = text_width(fig, ax, etype, 8.5, "bold")
    w = tw + lw_ + 0.26
    box(ax, x, y - 0.17, w, 0.36, fc="white", ec=c, lw=1.4, r=0.05)
    ax.text(x + 0.09, y + 0.01, label, fontsize=size, va="center", color=INK)
    ax.text(x + tw + 0.16, y + 0.01, etype, fontsize=8.5, va="center", color=c, fontweight="bold")
    return x + w + 0.08


# ---------------------------------------------------------------- s2: ba bước trên câu ví dụ
def fig_s2():
    fig, ax = canvas()
    lines = ["“Bệnh nhân nam, 58 tuổi, tiền sử tăng huyết áp, vào viện vì đau thượng vị.",
             "Nội soi dạ dày phát hiện ổ loét ở hang vị,",
             "chỉ định omeprazol 20 mg, uống 2 lần/ngày.”"]
    box(ax, 0.05, 4.18, W - 0.10, 1.02, fc=TINT_BLUE, ec=NEU["blue"], lw=1.2)
    for i, l in enumerate(lines):
        ax.text(0.20, 4.96 - i * 0.27, l, fontsize=12.5, color=INK, va="center", style="italic")

    def step(y, n, title):
        ax.add_patch(plt.Circle((0.22, y), 0.15, fc=NEU["blue"], ec="none"))
        ax.text(0.22, y, str(n), color="white", fontsize=11.5, ha="center", va="center", fontweight="bold")
        ax.text(0.46, y, title, fontsize=13.5, fontweight="bold", color=NEU["blue"], va="center")

    step(3.88, 1, "Nhận diện thực thể (NER)")
    ents = [("tăng huyết áp", "CONDITION"), ("đau thượng vị", "CONDITION"), ("nội soi dạ dày", "TEST"),
            ("ổ loét", "CONDITION"), ("hang vị", "BODY_PART"), ("omeprazol", "DRUG"),
            ("20 mg", "DOSAGE")]
    x, y = 0.46, 3.47
    for lab, t in ents:
        need = text_width(fig, ax, lab, 11.5) + text_width(fig, ax, t, 8.5, "bold") + 0.26
        if x + need > W - 0.05:
            x, y = 0.46, y - 0.42
        x = chip(fig, ax, x, y, lab, t, size=11.5)
    y2 = y - 0.46
    step(y2, 2, "Gán mã chuẩn")
    codes = [("tăng huyết áp", "I10", "ICD-10"), ("đau thượng vị", "R10.1", "ICD-10"),
             ("ổ loét", "K25.9", "ICD-10"), ("omeprazol", "7646", "RxCUI")]
    for i, (a, code, cat) in enumerate(codes):
        cx, cy = 0.46 + (i % 2) * 2.85, y2 - 0.37 - (i // 2) * 0.33
        ax.text(cx, cy, a, fontsize=12.5, color=INK, va="center")
        aw = text_width(fig, ax, a, 12.5)
        arrow(ax, (cx + aw + 0.06, cy), (cx + aw + 0.34, cy), color=MUTED, lw=1.1, ms=9)
        ax.text(cx + aw + 0.40, cy, code, fontsize=12.5, fontweight="bold", color=NEU["blue"], va="center")
        cw = text_width(fig, ax, code, 12.5, "bold")
        ax.text(cx + aw + 0.46 + cw, cy, cat, fontsize=9.5, color=MUTED, va="center")
    y3 = y2 - 1.14
    step(y3, 3, "Trích xuất quan hệ (RE)")
    top = y3 - 0.36
    rowy = [top, top - 0.37, top - 0.74]
    hub = (0.80, rowy[1])

    def node(x, yy, lab, t, ha="left"):
        ax.text(x, yy, lab, fontsize=12, ha=ha, va="center", color=INK,
                bbox=dict(boxstyle="round,pad=0.20", fc="white", ec=TYPE_COLOR[t], lw=1.4))
        return x + (text_width(fig, ax, lab, 12) if ha == "left" else 0)

    node(hub[0], hub[1], "ổ loét", "CONDITION", ha="center")
    hx = hub[0] + text_width(fig, ax, "ổ loét", 12) / 2 + 0.12
    tx = 2.75
    tails = [("hang vị", "BODY_PART", "located_at"), ("nội soi dạ dày", "TEST", "diagnosed_by"),
             ("omeprazol", "DRUG", "treated_by")]
    ends = {}
    for (lab, t, rel), yy in zip(tails, rowy):
        ends[lab] = node(tx, yy, lab, t)
        arrow(ax, (hx, hub[1] + (yy - hub[1]) * 0.25), (tx - 0.10, yy), color=MUTED, lw=1.2, ms=10)
        ax.text(tx - 0.16, yy + (0.13 if yy >= hub[1] else -0.14), rel, fontsize=10.5, color=NEU["blue"], ha="right", va="center", style="italic")
    ox = ends["omeprazol"] + 0.12
    dx = ox + 0.95
    arrow(ax, (ox, rowy[2]), (dx - 0.10, rowy[2]), color=MUTED, lw=1.2, ms=10)
    ax.text((ox + dx) / 2 - 0.04, rowy[2] + 0.15, "has_dosage", fontsize=10.5, color=NEU["blue"], ha="center",
            va="center", style="italic")
    node(dx, rowy[2], "20 mg", "DOSAGE")
    save(fig, "s2_ba_buoc")


# ---------------------------------------------------------------- s3: lược đồ 6 thực thể, 5 quan hệ
def fig_s3():
    fig, ax = canvas()
    # số cặp dương của từng quan hệ trên ba tập (Bảng 3.4: train + dev + test)
    pos = {"located_at": 714 + 83 + 115, "treated_by": 44 + 2 + 6, "treated_by_procedure": 69 + 11 + 9,
           "diagnosed_by": 26 + 0 + 3, "has_dosage": 13 + 0 + 3}
    nodes = {"CONDITION": (1.95, 2.75), "BODY_PART": (1.95, 4.65), "TEST": (0.90, 0.95),
             "PROCEDURE": (3.30, 0.95), "DRUG": (4.95, 2.75), "DOSAGE": (4.95, 4.65)}
    vi = {"CONDITION": "bệnh, triệu chứng", "BODY_PART": "bộ phận cơ thể", "TEST": "xét nghiệm",
          "PROCEDURE": "thủ thuật", "DRUG": "thuốc", "DOSAGE": "liều dùng"}
    bw, bh = 1.62, 0.66
    for k, (x, y) in nodes.items():
        c = TYPE_COLOR[k]
        box(ax, x - bw / 2, y - bh / 2, bw, bh, fc="white", ec=c, lw=1.8, r=0.08)
        ax.text(x, y + 0.11, k, fontsize=13, fontweight="bold", color=c, ha="center", va="center")
        ax.text(x, y - 0.15, vi[k], fontsize=11.5, color=MUTED, ha="center", va="center")
    edges = [("CONDITION", "BODY_PART", "located_at", (0.12, 0.0)),
             ("CONDITION", "TEST", "diagnosed_by", (-0.15, 0.05)),
             ("CONDITION", "PROCEDURE", "treated_by_procedure", (0.15, 0.05)),
             ("CONDITION", "DRUG", "treated_by", (0.0, 0.27)),
             ("DRUG", "DOSAGE", "has_dosage", (0.12, 0.0))]

    def border(a, b):
        (x0, y0), (x1, y1) = a, b
        dx, dy = x1 - x0, y1 - y0
        s = min((bw / 2) / abs(dx) if dx else 9, (bh / 2) / abs(dy) if dy else 9)
        return x0 + dx * s, y0 + dy * s

    for h, t, rel, (ox, oy) in edges:
        p = border(nodes[h], nodes[t])
        q = border(nodes[t], nodes[h])
        arrow(ax, p, q, color=INK, lw=1.4, ms=13)
        mx, my = (p[0] + q[0]) / 2 + ox, (p[1] + q[1]) / 2 + oy
        ha = "left" if ox > 0.05 else ("right" if ox < -0.05 else "center")
        ax.text(mx, my + 0.11, rel, fontsize=12, style="italic", color=NEU["blue"], ha=ha, va="center")
        ax.text(mx, my - 0.13, f"n = {pos[rel]:,}".replace(",", "."), fontsize=11, color=MUTED, ha=ha, va="center")
    ax.text(W / 2, 0.20, "n: số cặp dương trên cả ba tập sau khi chuyên gia duyệt",
            fontsize=10.5, color=MUTED, ha="center", style="italic")
    save(fig, "s3_luoc_do")


# ---------------------------------------------------------------- s4: dữ liệu 8:1:1
def fig_s4():
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0.50, 1, 0.50])
    ax.set_xlim(0, W); ax.set_ylim(0, H * 0.5); ax.axis("off")
    top = (W / 2, 2.25)
    box(ax, 0.40, top[1] - 0.40, W - 0.80, 0.78, fc=TINT_BLUE, ec=NEU["blue"], lw=1.4)
    ax.text(W / 2, top[1] + 0.13, "VietMed-NER: 9.264 câu", fontsize=14, fontweight="bold", color=NEU["blue"], ha="center", va="center")
    ax.text(W / 2, top[1] - 0.17, "gộp 3 phần, bỏ câu trùng, chia lại 8:1:1, phân tầng theo quan hệ hiếm",
            fontsize=11, style="italic", color=MUTED, ha="center", va="center")
    cols = [(1.05, "Huấn luyện", "7.410 câu", "1.632 cặp"), (3.05, "Kiểm định", "927 câu", "143 cặp"),
            (5.05, "Kiểm tra", "927 câu", "212 cặp")]
    for x, n, s, p in cols:
        arrow(ax, (x, top[1] - 0.40), (x, 1.28), color=MUTED, lw=1.2, rad=0.0, ms=10)
        box(ax, x - 0.88, 0.18, 1.76, 1.08, fc="white", ec=INK, lw=1.2)
        ax.text(x, 1.04, n, fontsize=13, fontweight="bold", ha="center", va="center", color=INK)
        ax.text(x, 0.72, s, fontsize=12.5, ha="center", va="center", color=MUTED)
        ax.text(x, 0.40, p, fontsize=13, ha="center", va="center", color=NEU["blue"], fontweight="bold")
    # bar nhãn của tập huấn luyện
    bx = fig.add_axes([0.37, 0.115, 0.56, 0.34])
    labs = ["located_at", "treated_by_procedure", "treated_by", "diagnosed_by", "has_dosage", "NO_RELATION"]
    tr = [714, 69, 44, 26, 13, 766]
    cs = [NEU["blue"]] * 5 + [LIGHT]
    bars = bx.barh(range(len(labs)), tr, color=cs, edgecolor=INK, linewidth=0.8, height=0.66)
    bars[-1].set_hatch("///")
    for b, v in zip(bars, tr):
        bx.text(v + 15, b.get_y() + b.get_height() / 2, f"{v:,}".replace(",", "."), va="center", fontsize=12)
    bx.set_yticks(range(len(labs)), labs, fontsize=12)
    bx.invert_yaxis()
    bx.set_xlim(0, 900)
    bx.set_xticks([0, 400, 800])
    bx.tick_params(axis="x", labelsize=11)
    bx.set_xlabel("Số cặp trong tập huấn luyện", fontsize=12)
    save(fig, "s4_du_lieu")


# ---------------------------------------------------------------- s5: quy trình gán nhãn
def fig_s5():
    fig, ax = canvas()
    steps = [("Sinh cặp ứng viên", "theo lược đồ kiểu thực thể", "1.407 câu có cặp", False),
             ("Gán nhãn hai bước", "gpt-5.4-mini, self-consistency", "1,18 lượt gọi/câu", True),
             ("Kiểm tra từ điển, công cụ", "ICD-10, RxNorm, regex, rule-based", "6 phép, không dùng LLM", False),
             ("Phản biện", "gpt-5.4 xem lại cặp đáng nghi", "644 cặp xem, 120 đổi", True),
             ("Chuyên gia duyệt", "ghi 0 khi nhãn sai", "1.529/1.632 cặp", False)]
    y0, dy, bh = 4.85, 0.98, 0.72
    for i, (t, sub, num, llm) in enumerate(steps):
        y = y0 - i * dy
        fc = TINT_BLUE if llm else "white"
        box(ax, 0.05, y - bh / 2, 3.62, bh, fc=fc, ec=NEU["blue"] if llm else INK, lw=1.3)
        ax.add_patch(plt.Circle((0.36, y), 0.18, fc=NEU["blue"], ec="none"))
        ax.text(0.36, y, str(i + 1), color="white", fontsize=12, ha="center", va="center", fontweight="bold")
        ax.text(0.66, y + 0.14, t, fontsize=13.5, fontweight="bold", color=INK, va="center")
        ax.text(0.66, y - 0.16, sub, fontsize=11.5, color=MUTED, va="center")
        ax.text(3.80, y, num, fontsize=12, color=NEU["blue"], fontweight="bold", va="center")
        if i < len(steps) - 1:
            arrow(ax, (1.85, y - bh / 2), (1.85, y - dy + bh / 2), color=INK, lw=1.3, ms=11)
    ax.text(0.05, 0.17, "Nền xanh: bước gọi mô hình ngôn ngữ lớn.  Tổng ≈ 6,2 triệu token",
            fontsize=11, style="italic", color=MUTED, va="center")
    save(fig, "s5_gan_nhan")


# ---------------------------------------------------------------- s6: sáu bước xử lý
def fig_s6():
    fig, ax = canvas()
    cx, bw, bh = W / 2, 3.6, 0.62

    def node(y, n, t, sub, x=cx, w=bw, fc="white", ec=INK, ls="-"):
        box(ax, x - w / 2, y - bh / 2, w, bh, fc=fc, ec=ec, lw=1.3, ls=ls)
        lab = f"{n}. {t}" if n else t
        ax.text(x, y + 0.12, lab, fontsize=13.5, fontweight="bold", ha="center", va="center", color=INK)
        ax.text(x, y - 0.16, sub, fontsize=11.5, ha="center", va="center", color=MUTED)

    node(4.90, None, "Văn bản tiếng Việt", "câu hoặc đoạn tự do", fc=TINT_BLUE, ec=NEU["blue"])
    ys = [4.05, 3.25]
    node(ys[0], 1, "Tiền xử lý", "tách từ, chia đoạn dài")
    node(ys[1], 2, "NER và hậu xử lý", "ViHealthBERT, quy tắc liều")
    box(ax, cx - bw / 2 - 0.12, ys[1] - bh / 2 - 0.10, bw + 0.24, ys[0] - ys[1] + bh + 0.20,
        fc="none", ec=NEU["blue"], lw=1.1, ls="--")
    ax.text(cx + bw / 2 + 0.17, ys[0] + 0.05, "6 loại\nthực thể", fontsize=11, color=NEU["blue"], va="center")
    arrow(ax, (cx, 4.90 - bh / 2), (cx, ys[0] + bh / 2), color=INK)
    arrow(ax, (cx, ys[0] - bh / 2), (cx, ys[1] + bh / 2), color=INK)
    lx, rx, w2, yb = 1.55, 4.55, 2.85, 2.20
    node(yb, 3, "Gán mã chuẩn", "ICD-10, RxNorm", x=lx, w=w2)
    node(yb, 4, "Trích xuất quan hệ", "ViHealthBERT, 5 quan hệ", x=rx, w=w2)
    arrow(ax, (cx - 0.5, ys[1] - bh / 2 - 0.10), (lx, yb + bh / 2), color=INK)
    arrow(ax, (cx + 0.5, ys[1] - bh / 2 - 0.10), (rx, yb + bh / 2), color=INK)
    node(1.25, 5, "Bản ghi có cấu trúc", "thực thể, mã, quan hệ")
    arrow(ax, (lx, yb - bh / 2), (cx - 0.6, 1.25 + bh / 2), color=INK)
    arrow(ax, (rx, yb - bh / 2), (cx + 0.6, 1.25 + bh / 2), color=INK)
    node(0.40, 6, "Đồ thị tri thức", "gộp bộ ba của nhiều văn bản", fc=TINT_BLUE, ec=NEU["blue"])
    arrow(ax, (cx, 1.25 - bh / 2), (cx, 0.40 + bh / 2), color=INK)
    save(fig, "s6_he_thong")


# ---------------------------------------------------------------- s7: NER so với baseline
def fig_s7():
    nb = J("eval/ner_baselines_2026-11-08/baselines.json")
    ni = J("eval/ner_baselines_2026-11-08/inherited_checkpoint.json")
    L6 = ["CONDITION", "DRUG", "BODY_PART", "TEST", "PROCEDURE", "DOSAGE"]
    series = [("Từ điển", nb["dictionary"]["test"]["target"], LIGHT, "///"),
              ("CRF", nb["crf"]["test"]["target"], NEU["red"], None),
              ("ViHealthBERT", ni["scores"]["test"]["target"], NEU["blue"], None)]
    cats = L6 + ["Micro-F1"]
    fig, ax = plt.subplots(figsize=(W, H))
    h = 0.27
    for j, (name, tg, c, hatch) in enumerate(series):
        v = [tg["report"][k]["f1-score"] for k in L6] + [tg["micro"]["f1"]]
        pos = [i + (j - 1) * h for i in range(len(cats))]
        bars = ax.barh(pos, v, height=h, color=c, edgecolor=INK, linewidth=0.7, label=name, hatch=hatch)
        for i, (b, val) in enumerate(zip(bars, v)):
            if i < len(L6):
                ax.text(val + 0.012, b.get_y() + h / 2, vn(val, 2), va="center", fontsize=10.5, color=INK)
        lo, hi = tg["micro_f1_ci95"]
        m = tg["micro"]["f1"]
        ax.errorbar([m], [pos[-1]], xerr=[[m - lo], [hi - m]], fmt="none", ecolor=INK, elinewidth=1.1, capsize=3)
        ax.text(hi + 0.012, pos[-1], vn(m), va="center", fontsize=11.5, color=INK,
                fontweight="bold" if name == "ViHealthBERT" else "normal")
    ax.axhline(len(L6) - 0.5, color=LIGHT, lw=1.0)
    ax.set_yticks(range(len(cats)), cats, fontsize=12.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 1.0)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0], ["0", "0,25", "0,5", "0,75", "1"])
    ax.set_xlabel("F1 khớp chặt trên tập test (3.497 câu)", fontsize=12.5)
    hs, ls = ax.get_legend_handles_labels()
    ax.legend(hs[::-1], ls[::-1], loc="upper center", ncol=3, bbox_to_anchor=(0.42, 1.08), fontsize=12.5,
              handlelength=1.4, columnspacing=1.2)
    fig.tight_layout(pad=0.6)
    save(fig, "s7_ner")


# ---------------------------------------------------------------- s8: chuẩn hóa mã
def fig_s8():
    na = J("eval/normalization_2026-11-07/test_after/report.json")
    fig = plt.figure(figsize=(W, H))
    # (a) độ chính xác ICD-10 so với baseline
    a = fig.add_axes([0.38, 0.60, 0.56, 0.30])
    meth = ["Khớp chính xác", "Fuzzy không ràng buộc", "Hệ thống, chế độ chặt"]
    acc = [0.069, 0.187, 0.354]
    prec = [1.000, 0.187, 1.000]
    cs = [LIGHT, NEU["red"], NEU["blue"]]
    bars = a.barh(range(3), acc, color=cs, edgecolor=INK, linewidth=0.7, height=0.58)
    bars[0].set_hatch("///")
    for b, v, p in zip(bars, acc, prec):
        a.text(v + 0.008, b.get_y() + b.get_height() / 2, f"{vn(v)}  (P = {vn(p)})", va="center", fontsize=11.5)
    a.set_yticks(range(3), meth, fontsize=12)
    a.invert_yaxis()
    a.set_xlim(0, 0.62)
    a.set_xticks([0, 0.2, 0.4], ["0", "0,2", "0,4"])
    a.tick_params(axis="x", labelsize=11)
    fig.text(0.02, 0.955, "ICD-10: độ chính xác trên tập test", fontsize=13.5, fontweight="bold", color=NEU["blue"])
    # (b) Top-k
    b = fig.add_axes([0.12, 0.08, 0.50, 0.34])
    ks = [1, 3, 5, 10]
    lines = [("ICD-10", "category", "ICD-10, nhóm 3 ký tự", NEU["red"], "s"),
             ("ICD-10", "code", "ICD-10, mã đầy đủ", NEU["blue"], "o"),
             ("RxNorm", "code", "RxNorm", TEAL, "^")]
    ends = []
    for onto, lv, name, c, m in lines:
        t = na["results"][onto][lv]["type"]
        v = [t[f"top{k}_acc"] for k in ks]
        b.plot(ks, v, color=c, marker=m, markersize=6, lw=2, markeredgecolor=INK, markeredgewidth=0.6)
        ends.append([name, v[-1], c])
    ys = sorted(range(3), key=lambda i: ends[i][1])
    pos = [ends[i][1] for i in range(3)]
    for p_, q_ in zip(ys, ys[1:]):
        if pos[q_] - pos[p_] < 0.05:
            pos[q_] = pos[p_] + 0.05
    for (name, v, c), yy in zip(ends, pos):
        b.text(10.5, yy, f"{name}: {vn(v)}", fontsize=11, color=c, va="center", fontweight="bold")
    b.set_xticks(ks, [f"Top-{k}" for k in ks], fontsize=11.5)
    b.set_ylim(0.3, 0.95)
    b.set_yticks([0.4, 0.6, 0.8], ["0,4", "0,6", "0,8"])
    b.tick_params(axis="y", labelsize=11)
    b.set_xlim(0.5, 10.4)
    fig.text(0.02, 0.475, "Tỉ lệ mã đúng nằm trong k ứng viên đầu", fontsize=13.5, fontweight="bold", color=NEU["blue"])
    b.spines["bottom"].set_bounds(1, 10)
    save(fig, "s8_chuan_hoa")


# ---------------------------------------------------------------- s9: forest plot RE
def fig_s9():
    d = J("outputs/re_811_gold/compare.json")["test"]
    rows = [("Rule-based", "rules", NEU["red"]), ("Nối thực thể gần nhất", "nearest", NEU["red"]),
            ("Logistic Regression, đặc trưng", "feat_lr", MUTED), ("Luôn trả lời có quan hệ", "cooccur", NEU["red"]),
            ("Logistic Regression, TF-IDF", "tfidf_lr", MUTED), ("XLM-RoBERTa-base", "xlmr", MUTED),
            ("SVM tuyến tính, TF-IDF", "tfidf_svm", MUTED), ("PhoBERT-base", "phobert", MUTED),
            ("Nhãn LLM sau phản biện", "llm_v4_critic", NEU["gold"]), ("ViHealthBERT", "vihealthbert", NEU["blue"])]
    fig, ax = plt.subplots(figsize=(W, H))
    ref = d["vihealthbert"]["score"]["positive_micro"]["f1"]
    ax.axvline(ref, color=NEU["blue"], lw=1.0, ls="--", zorder=0)
    for i, (name, k, c) in enumerate(rows):
        s = d[k]["score"]
        f = s["positive_micro"]["f1"]
        lo, hi = s["positive_micro_f1_ci95"]
        ax.plot([lo, hi], [i, i], color=INK, lw=1.3, zorder=1)
        ax.plot([lo, lo], [i - 0.15, i + 0.15], color=INK, lw=1.3)
        ax.plot([hi, hi], [i - 0.15, i + 0.15], color=INK, lw=1.3)
        mk = "D" if k == "vihealthbert" else "o"
        ax.scatter([f], [i], s=95 if k == "vihealthbert" else 70, color=c, edgecolor=INK, linewidth=0.8,
                   zorder=3, marker=mk)
        ax.text(hi + 0.012, i, vn(f), va="center", fontsize=12,
                fontweight="bold" if k == "vihealthbert" else "normal", color=INK)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=12.5)
    ax.get_yticklabels()[-1].set_fontweight("bold")
    ax.set_xlim(0.25, 1.0)
    ax.set_xticks([0.3, 0.5, 0.7, 0.9], ["0,3", "0,5", "0,7", "0,9"])
    ax.tick_params(axis="x", labelsize=11.5)
    ax.set_xlabel("Micro-F1 trên tập kiểm tra, thanh ngang: CI95", fontsize=12)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    fig.tight_layout(pad=0.6)
    save(fig, "s9_re")


# ---------------------------------------------------------------- s11: trả lời câu hỏi nghiên cứu
def fig_s11():
    """Ba câu hỏi nghiên cứu, trả lời bằng phát hiện (không chỉ có/không). Số liệu từ báo cáo v49."""
    fig, ax = canvas()
    BL = NEU["blue"]
    qs = [("CH1", "Mô hình học từ dữ liệu có tốt hơn quy tắc?",
           "Lợi thế đến từ dữ liệu, chưa phải từ mô hình lớn",
           ["Quy tắc 0,370, ViHealthBERT 0,867", "SVM trên TF-IDF 0,847, chênh lệch không có ý nghĩa"]),
          ("CH2", "Lỗi NER ảnh hưởng tới RE thế nào?",
           "Chất lượng thực thể là nút thắt của RE",
           ["36% lượt đề cập ở tập kiểm tra không hợp lệ", "82/177 câu mất hết cặp sau khi kiểm tra thực thể"]),
          ("CH3", "Các bước bổ sung đem lại gì?",
           "Ràng buộc an toàn đáng giá hơn quy tắc viết tay",
           ["Quy tắc NER chỉ thêm 0,0014 F1", "Ràng buộc gán mã: precision từ 0,187 lên 1,000"])]
    bh, gap = 1.62, 0.17
    for i, (tag, q, head, ev) in enumerate(qs):
        top = H - 0.03 - i * (bh + gap)
        y0 = top - bh
        box(ax, 0.05, y0, 0.80, bh, fc=BL, ec=BL, lw=1.2)
        ax.text(0.45, y0 + bh / 2, tag, color="white", fontsize=15, fontweight="bold", ha="center", va="center")
        box(ax, 0.95, y0, W - 1.0, bh, fc="white", ec=LIGHT, lw=1.2)
        ax.text(1.10, top - 0.22, q, fontsize=11, color=MUTED, va="center", style="italic")
        ax.text(1.10, top - 0.55, head, fontsize=13.5, color=BL, fontweight="bold", va="center")
        for k, line in enumerate(ev):
            yy = top - 0.95 - k * 0.32
            ax.add_patch(plt.Circle((1.17, yy), 0.035, fc=INK, ec="none"))
            ax.text(1.28, yy, line, fontsize=11.5, color=INK, va="center")
    save(fig, "s11_cau_hoi")


# ---------------------------------------------------------------- s2 mở đầu: số liệu bối cảnh
def fig_hook():
    """Bốn thẻ số liệu có nguồn (APA) + một dải kết luận. Số to là thông tin chính, chữ nhỏ là ngữ cảnh."""
    fig, ax = canvas()
    cards = [
        ("186,2 triệu", "lượt khám, chữa bệnh BHYT\ntrong năm 2024", "(Luật sư Việt Nam, 2025)", NEU["blue"]),
        ("1.188 / 1.650", "cơ sở khám, chữa bệnh đã có\nbệnh án điện tử, cuối 2025", "(VietTimes, 2026)", NEU["blue"]),
        ("5,8 giờ", "trên hồ sơ điện tử cho mỗi 8 giờ\nkhám, 200.081 bác sĩ Hoa Kỳ", "(Holmgren et al., 2024)", NEU["red"]),
        ("35,5%", "hồ sơ sai sót khi nhập mã ICD-10,\n800 hồ sơ, BVĐK tỉnh Quảng Ngãi", "(Nguyễn Hoàng Lan & Lê Văn Trị, 2020)", NEU["red"]),
    ]
    cw, ch, gx, gy = 2.95, 1.92, 0.10, 0.14
    for i, (num, lab, src, c) in enumerate(cards):
        x = 0.05 + (i % 2) * (cw + gx)
        y = H - 0.05 - ch - (i // 2) * (ch + gy)
        box(ax, x, y, cw, ch, fc="white", ec=LIGHT, lw=1.2, r=0.05)
        ax.add_patch(plt.Rectangle((x, y + 0.02), 0.09, ch - 0.04, fc=c, ec="none"))
        ax.text(x + 0.25, y + ch - 0.50, num, fontsize=30, fontweight="bold", color=c, va="center")
        ax.text(x + 0.25, y + ch - 1.08, lab, fontsize=12.5, color=INK, va="center", linespacing=1.25)
        ax.text(x + 0.25, y + 0.24, src, fontsize=10.5, color=MUTED, va="center", style="italic")
    # dải kết luận
    yb = H - 0.05 - 2 * ch - gy - 0.16 - 0.92
    box(ax, 0.05, yb, W - 0.10, 0.92, fc=NEU["blue"], ec=NEU["blue"], lw=1.2, r=0.05)
    ax.text(0.30, yb + 0.46, "0", fontsize=36, fontweight="bold", color=NEU["gold"], va="center")
    ax.text(0.95, yb + 0.60, "bộ dữ liệu quan hệ lâm sàng tiếng Việt", fontsize=14, fontweight="bold",
            color="white", va="center")
    ax.text(0.95, yb + 0.30, "được công bố, theo khảo sát của khóa luận", fontsize=12, color="white",
            va="center", style="italic")
    save(fig, "s2_so_lieu")


# ---------------------------------------------------------------- s3: pipeline hoàn chỉnh trên một câu thật
def fig_pipeline():
    """Đầu ra THẬT của hệ thống (MedKG, chạy trên CPU) cho một câu, theo từng bước.
    Số liệu lấy từ lần chạy server.engine ngày 03/12/2026 (relation scores, mã, ứng viên)."""
    fig, ax = canvas()
    BL = NEU["blue"]

    def step(x, y, n, title, sub):
        ax.add_patch(plt.Circle((x + 0.15, y), 0.15, fc=BL, ec="none"))
        ax.text(x + 0.15, y, str(n), color="white", fontsize=11, ha="center", va="center", fontweight="bold")
        ax.text(x + 0.38, y + 0.01, title, fontsize=13, fontweight="bold", color=BL, va="center")
        tw = text_width(fig, ax, title, 13, "bold")
        ax.text(x + 0.48 + tw, y, sub, fontsize=10.5, color=MUTED, va="center", style="italic")

    # đầu vào
    box(ax, 0.05, 4.78, W - 0.10, 0.42, fc=TINT_BLUE, ec=BL, lw=1.2)
    ax.text(W / 2, 4.99, "“viêm khớp gối khiến bệnh nhân đau nhức ở đầu gối, bác sĩ cho tiêm corticoid”",
            fontsize=12, style="italic", ha="center", va="center", color=INK)
    # 1. tiền xử lý
    step(0.05, 4.48, 1, "Tiền xử lý", "tách âm tiết, chia đoạn ≤ 140 từ, giữ vị trí ký tự")
    # 2. NER
    step(0.05, 4.09, 2, "NER", "ViHealthBERT, 37 nhãn BIO, ánh xạ 6 loại, hậu xử lý")
    x, y = 0.43, 3.69
    for lab, t in [("viêm khớp gối", "CONDITION"), ("đau nhức", "CONDITION"), ("đầu gối", "BODY_PART"),
                   ("tiêm", "PROCEDURE"), ("corticoid", "DRUG")]:
        need = text_width(fig, ax, lab, 11) + text_width(fig, ax, t, 8.5, "bold") + 0.26
        if x + need > W - 0.05:
            x, y = 0.43, y - 0.38
        x = chip(fig, ax, x, y, lab, t, size=11)
    # nhánh
    top = y - 0.22
    arrow(ax, (W / 2 - 0.25, top + 0.02), (W * 0.27, top - 0.10), color=INK, ms=10)
    arrow(ax, (W / 2 + 0.25, top + 0.02), (W * 0.73, top - 0.10), color=INK, ms=10)
    cw, ch = 2.98, 2.26
    yb = top - 0.12 - ch
    for cx in (0.05, W - 0.05 - cw):
        box(ax, cx, yb, cw, ch, fc="white", ec=LIGHT, lw=1.2)
    # 3. gán mã (trái)
    lx = 0.05
    step(lx + 0.05, yb + ch - 0.24, 3, "Gán mã", "chế độ chặt")
    rows = [("đau nhức", "R52.9", BL, "khớp tên gọi khác"),
            ("viêm khớp gối", "không gán", NEU["red"], "ứng viên 1: S83.1 Sai khớp gối"),
            ("corticoid", "không gán", NEU["red"], "ứng viên 1: Corticool")]
    yy = yb + ch - 0.62
    for a, b, c, note in rows:
        ax.text(lx + 0.15, yy, a, fontsize=11.5, color=INK, va="center")
        aw = text_width(fig, ax, a, 11.5)
        arrow(ax, (lx + 0.20 + aw, yy), (lx + 0.45 + aw, yy), color=MUTED, lw=1.0, ms=8)
        ax.text(lx + 0.52 + aw, yy, b, fontsize=11.5, color=c, fontweight="bold", va="center")
        ax.text(lx + 0.15, yy - 0.22, note, fontsize=9.5, color=MUTED, va="center", style="italic")
        yy -= 0.47
    # 4. RE (phải)
    rx = W - 0.05 - cw
    step(rx + 0.05, yb + ch - 0.24, 4, "RE", "6 cặp, TB 3 seed, ngưỡng 0,5")
    rels = [("viêm khớp gối", "đầu gối", "located_at", "0,95", True),
            ("đau nhức", "đầu gối", "located_at", "1,00", True),
            ("đau nhức", "tiêm", "treated_by_proc.", "0,79", True),
            ("đau nhức", "corticoid", "treated_by", "0,74", True),
            ("viêm khớp gối", "corticoid", "treated_by", "0,43", False)]
    yy = yb + ch - 0.60
    for h, t, r, sc, pos in rels:
        c = INK if pos else MUTED
        ax.text(rx + 0.15, yy, f"{h} → {t}", fontsize=10.5, color=c, va="center",
                style="normal" if pos else "italic")
        ax.text(rx + cw - 0.12, yy, sc, fontsize=10.5, ha="right", va="center",
                color=BL if pos else NEU["red"], fontweight="bold")
        ax.text(rx + 0.15, yy - 0.17, r if pos else f"{r}, dưới ngưỡng", fontsize=9, color=BL if pos else NEU["red"],
                va="center", style="italic")
        yy -= 0.355
    # 5-6. bản ghi và đồ thị
    box(ax, 0.05, 0.05, W - 0.10, 0.53, fc=TINT_BLUE, ec=BL, lw=1.2)
    ax.text(W / 2, 0.40, "5. Bản ghi JSON   →   6. Đồ thị tri thức (gộp nút theo mã)", fontsize=12.5,
            fontweight="bold", color=BL, ha="center", va="center")
    ax.text(W / 2, 0.18, "5 thực thể · 1 mã · 4 quan hệ · khoảng 0,5 giây trên CPU", fontsize=10.5,
            color=MUTED, ha="center", va="center", style="italic")
    save(fig, "s3_pipeline")


# ---------------------------------------------------------------- s3: Hình 3.3 của báo cáo, vẽ lại theo style slide
def fig_report_pipeline():
    """Cùng nội dung và chữ với Hình 3.3 (h3_1_luong_xu_ly) của báo cáo v49; chỉ đổi font Times và màu NEU."""
    fig, ax = canvas()
    BL = NEU["blue"]
    cx, bw, bh = 2.85, 3.30, 0.52

    def node(x, y, title, sub, w=bw, fc="white", ec=INK, lw=1.4, ls="-"):
        box(ax, x - w / 2, y - bh / 2, w, bh, fc=fc, ec=ec, lw=lw, ls=ls)
        ax.text(x, y + 0.11, title, fontsize=13, fontweight="bold", ha="center", va="center", color=INK)
        ax.text(x, y - 0.13, sub, fontsize=11, ha="center", va="center", color=MUTED)

    def lab(x, y, t):
        ax.text(x, y, t, fontsize=10.5, color=MUTED, va="center", style="italic")

    y0, y1, y2, y3 = 5.02, 4.36, 3.62, 2.88
    box(ax, cx - bw / 2, y0 - 0.21, bw, 0.42, fc=TINT_BLUE, ec=BL, lw=1.4)
    ax.text(cx, y0, "Văn bản tiếng Việt", fontsize=13, fontweight="bold", ha="center", va="center", color=INK)
    # phần NER
    box(ax, cx - bw / 2 - 0.14, y3 - bh / 2 - 0.12, bw + 0.28 + 0.95, y1 - y3 + bh + 0.26,
        fc="none", ec=BL, lw=1.1, ls="--")
    ax.text(cx + bw / 2 + 0.22, y1 + 0.02, "Phần\nNER", fontsize=11.5, color=BL, fontweight="bold", va="center")
    node(cx, y1, "1. Tiền xử lý", "tách từ và chia đoạn")
    node(cx, y2, "2. Suy luận NER", "ViHealthBERT gán nhãn BIO")
    node(cx, y3, "3. Quy tắc liều và hậu xử lý", "sửa lỗi đã biết, giải mã thực thể")
    arrow(ax, (cx, y0 - 0.21), (cx, y1 + bh / 2), color=INK, ms=9)
    arrow(ax, (cx, y1 - bh / 2), (cx, y2 + bh / 2), color=INK, ms=10)
    lab(cx + 0.08, (y1 + y2) / 2, "đoạn từ kèm vị trí ký tự")
    arrow(ax, (cx, y2 - bh / 2), (cx, y3 + bh / 2), color=INK, ms=10)
    lab(cx + 0.08, (y2 + y3) / 2, "thực thể thô, độ tin cậy")
    # hai nhánh
    yb, w2 = 1.95, 2.85
    lx, rx = 0.05 + w2 / 2, W - 0.05 - w2 / 2
    node(lx, yb, "4. Chuẩn hóa mã", "tra danh mục theo loại thực thể", w=w2)
    node(rx, yb, "5. Sinh cặp và phân loại RE", "lọc thực thể, ghép cặp đúng kiểu", w=w2)
    yt = y3 - bh / 2 - 0.12
    arrow(ax, (cx - 0.6, yt), (lx, yb + bh / 2), color=INK, ms=10)
    arrow(ax, (cx + 0.6, yt), (rx, yb + bh / 2), color=INK, ms=10)
    ax.text(W / 2, (yt + yb + bh / 2) / 2 + 0.02, "6 loại thực thể kèm span", fontsize=10.5, color=MUTED,
            ha="center", va="center", style="italic")
    ax.text(lx, yb - bh / 2 - 0.16, "CONDITION sang ICD-10, DRUG sang RxNorm", fontsize=10, color=BL,
            ha="center", va="center")
    ax.text(rx, yb - bh / 2 - 0.16, "5 quan hệ, mô hình ViHealthBERT", fontsize=10, color=BL,
            ha="center", va="center")
    # bản ghi, đồ thị
    yr, yk = 0.99, 0.29
    node(cx, yr, "Bản ghi có cấu trúc", "thực thể, mã chuẩn, quan hệ", w=2.9)
    arrow(ax, (lx, yb - bh / 2 - 0.29), (cx - 0.7, yr + bh / 2), color=INK, ms=10)
    arrow(ax, (rx, yb - bh / 2 - 0.29), (cx + 0.7, yr + bh / 2), color=INK, ms=10)
    box(ax, cx - 1.45 - 0.0, yk - 0.25, 2.9, 0.50, fc=TINT_BLUE, ec=BL, lw=1.4)
    ax.text(cx, yk + 0.10, "6. Đồ thị tri thức", fontsize=13, fontweight="bold", ha="center", va="center", color=INK)
    ax.text(cx, yk - 0.13, "gộp khái niệm trùng mã thành một nút", fontsize=11, ha="center", va="center", color=MUTED)
    arrow(ax, (cx, yr - bh / 2), (cx, yk + 0.25), color=INK, ms=9)
    lab(cx + 0.08, (yr - bh / 2 + yk + 0.25) / 2, "gộp bộ ba của nhiều văn bản")
    save(fig, "s3_pipeline_bao_cao")


# ---------------------------------------------------------------- s3: Hình 2.1 của báo cáo ở khổ nửa slide
def fig_hinh21():
    """Cùng nội dung với Hình 2.1 (h1_1_luong_ba_buoc_bio, make_review_figures.py): câu ví dụ, nhãn BIO,
    thực thể kèm vị trí ký tự, mã R52.9 và RxNorm 161, ba bộ ba. Chỉ đổi font Times, màu NEU và khổ."""
    fig, ax = canvas()
    BL = NEU["blue"]
    sent = "Bệnh nhân đau dạ dày, kê Paracetamol 500mg."
    words = ["Bệnh", "nhân", "đau", "dạ", "dày", "kê", "Paracetamol", "500mg"]
    labels = ["O", "O", "B-CONDITION", "B-BODY_PART", "I-BODY_PART", "O", "B-DRUG", "B-DOSAGE"]
    starts, pos = [], 0
    for w in words:
        pos = sent.index(w, pos)
        starts.append(pos)
        pos += len(w)

    def step(y, n, title, sub):
        ax.add_patch(plt.Circle((0.20, y), 0.15, fc=BL, ec="none"))
        ax.text(0.20, y, str(n), color="white", fontsize=11, ha="center", va="center", fontweight="bold")
        ax.text(0.43, y, title, fontsize=13, fontweight="bold", color=BL, va="center")
        tw = text_width(fig, ax, title, 13, "bold")
        ax.text(0.53 + tw, y, sub, fontsize=10.5, color=MUTED, va="center", style="italic")

    # đầu vào
    box(ax, 0.05, 4.82, W - 0.10, 0.40, fc=TINT_BLUE, ec=BL, lw=1.2)
    ax.text(W / 2, 5.02, f"“{sent}”", fontsize=13, fontweight="bold", ha="center", va="center", color=INK)
    # bước 1: từ, nhãn BIO
    step(4.55, 1, "NER", "gán nhãn BIO cho từng từ rồi giải mã")
    x0, RW, gap = 0.05, W - 0.10, 0.05
    need = [max(text_width(fig, ax, w, 10.5, "bold") + 0.16, text_width(fig, ax, lab, 7.2, "bold") + 0.10)
            for w, lab in zip(words, labels)]
    k = (RW - (len(words) - 1) * gap) / sum(need)
    cx, cw = [], []
    x = x0
    for (w, lab), nd in zip(zip(words, labels), need):
        wd = nd * k
        cx.append(x)
        cw.append(wd)
        box(ax, x, 3.98, wd, 0.30, fc="white" if lab == "O" else TINT_BLUE, ec=INK if lab == "O" else BL,
            lw=1.0, r=0.04)
        ax.text(x + wd / 2, 4.13, w, fontsize=10.5, fontweight="bold", ha="center", va="center", color=INK)
        ax.text(x + wd / 2, 3.84, lab, fontsize=7.2 if lab != "O" else 9, ha="center", va="center",
                color=BL if lab != "O" else MUTED, fontweight="bold" if lab != "O" else "normal")
        x += wd + gap
    # giải mã thành thực thể
    spans = [(2, 2, "CONDITION"), (3, 4, "BODY_PART"), (6, 6, "DRUG"), (7, 7, "DOSAGE")]
    eg = 0.12
    ew = (W - 0.10 - 3 * eg) / 4
    for j, (a, b, typ) in enumerate(spans):
        xa, xb = cx[a] + 0.04, cx[b] + cw[b] - 0.04
        ax.plot([xa, xa, xb, xb], [3.72, 3.66, 3.66, 3.72], color=INK, lw=1.0)
        ex = 0.05 + j * (ew + eg)
        ax.plot([(xa + xb) / 2, ex + ew / 2], [3.66, 3.42], color=INK, lw=1.0)
        c = TYPE_COLOR[typ]
        box(ax, ex, 2.86, ew, 0.56, fc="white", ec=c, lw=1.4, r=0.05)
        ax.text(ex + ew / 2, 3.27, " ".join(words[a:b + 1]), fontsize=12, fontweight="bold", ha="center",
                va="center", color=INK)
        ax.text(ex + ew / 2, 3.08, typ, fontsize=8.5, fontweight="bold", ha="center", va="center", color=c)
        ax.text(ex + ew / 2, 2.93, f"ký tự {starts[a]} đến {starts[b] + len(words[b])}", fontsize=8.5,
                ha="center", va="center", color=MUTED)
    # bước 2: chuẩn hóa
    step(2.60, 2, "Chuẩn hóa", "chỉ CONDITION và DRUG được gán mã")
    nw = (W - 0.10 - 0.12) / 2
    for i, (a, b, c) in enumerate([("đau", "ICD-10  R52.9", "Đau, không đặc hiệu"),
                                   ("Paracetamol", "RxNorm  161", "acetaminophen")]):
        bx = 0.05 + i * (nw + 0.12)
        box(ax, bx, 1.80, nw, 0.56, fc="white", ec=INK, lw=1.2)
        ax.text(bx + 0.12, 2.18, a, fontsize=12, fontweight="bold", va="center", color=INK)
        aw = text_width(fig, ax, a, 12, "bold")
        arrow(ax, (bx + 0.20 + aw, 2.18), (bx + 0.52 + aw, 2.18), color=MUTED, lw=1.1, ms=9)
        ax.text(bx + 0.60 + aw, 2.18, b, fontsize=12, fontweight="bold", va="center", color=BL)
        ax.text(bx + 0.12, 1.94, c, fontsize=9.5, va="center", color=MUTED)
    # bước 3: RE
    step(1.56, 3, "RE", "nối thực thể thành quan hệ")
    triples = [("đau", "located_at", "dạ dày", "đau ở dạ dày"),
               ("đau", "treated_by", "Paracetamol", "đau được điều trị bằng Paracetamol"),
               ("Paracetamol", "has_dosage", "500mg", "Paracetamol dùng liều 500mg")]
    hw, tx, tw_ = 1.05, 2.70, 1.05
    for i, (h, r, t, read) in enumerate(triples):
        y = 1.18 - i * 0.40
        box(ax, 0.05, y - 0.15, hw, 0.30, fc="white", ec=INK, lw=1.1, r=0.04)
        ax.text(0.05 + hw / 2, y, h, fontsize=10.5, fontweight="bold", ha="center", va="center", color=INK)
        arrow(ax, (0.05 + hw, y), (tx, y), color=INK, lw=1.2, ms=10)
        ax.text((0.05 + hw + tx) / 2, y + 0.10, r, fontsize=9.5, ha="center", va="center", color=BL,
                fontweight="bold")
        box(ax, tx, y - 0.15, tw_, 0.30, fc="white", ec=INK, lw=1.1, r=0.04)
        ax.text(tx + tw_ / 2, y, t, fontsize=10.5, fontweight="bold", ha="center", va="center", color=INK)
        ax.text(tx + tw_ + 0.12, y, read, fontsize=10, va="center", color=MUTED, style="italic")
    save(fig, "s3_hinh21")


if __name__ == "__main__":
    for f in [fig_hinh21, fig_report_pipeline, fig_pipeline, fig_hook, fig_s2, fig_s3, fig_s4, fig_s5, fig_s6, fig_s7, fig_s8, fig_s9, fig_s11]:
        f()
        print("ok", f.__name__)
