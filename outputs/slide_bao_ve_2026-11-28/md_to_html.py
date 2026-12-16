"""Chuyển KICH_BAN_BAO_VE_10_PHUT.md thành một trang HTML đọc trên điện thoại (artifact claude.ai).
Chạy:  python md_to_html.py   ->  KICH_BAN_BAO_VE.html"""
import html
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "KICH_BAN_BAO_VE_10_PHUT.md"
OUT = HERE / "KICH_BAN_BAO_VE.html"


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    return t


def slug(t):
    t = re.sub(r"[^\w\s-]", "", t.lower())
    return re.sub(r"\s+", "-", t).strip("-")[:40]


def convert(lines):
    """Markdown con (đúng những gì file kịch bản dùng) sang HTML."""
    out, i, n = [], 0, len(lines)
    while i < n:
        ln = lines[i]
        s = ln.strip()
        if not s or s == "---":
            i += 1
            continue
        if s.startswith("|") and i + 1 < n and re.match(r"^\|[-| :]+\|$", lines[i + 1].strip()):
            head = [c.strip() for c in s.strip("|").split("|")]
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            th = "".join(f"<th>{inline(c)}</th>" for c in head)
            tb = "".join("<tr>" + "".join(f'<td data-l="{html.escape(h)}">{inline(c)}</td>'
                                          for h, c in zip(head, r)) + "</tr>" for r in rows)
            out.append(f'<div class="tbl"><table class="stack"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>')
            continue
        if s.startswith("> "):
            ps = []
            while i < n and lines[i].strip().startswith("> "):
                ps.append(f"<p>{inline(lines[i].strip()[2:])}</p>")
                i += 1
            out.append('<blockquote class="say">' + "".join(ps) + "</blockquote>")
            continue
        m = re.match(r"^(\d+)\. (.*)", s)
        if m or s.startswith("- "):
            ordered = bool(m)
            start = int(m.group(1)) if m else 1
            items = []
            while i < n:
                cur = lines[i]
                cs = cur.strip()
                mm = re.match(r"^(\d+)\. (.*)", cur) if ordered else None
                if (ordered and mm) or (not ordered and cur.startswith("- ")):
                    items.append([inline(mm.group(2) if ordered else cur[2:]), []])
                    i += 1
                elif cur.startswith("  ") and cs and items:
                    if cs.startswith("> "):
                        items[-1][1].append(f'<blockquote class="say"><p>{inline(cs[2:])}</p></blockquote>')
                    elif cs.startswith("- "):
                        items[-1][1].append(f"<li>{inline(cs[2:])}</li>")
                    i += 1
                else:
                    break
            lis = []
            for txt, sub in items:
                subs = [x for x in sub if x.startswith("<li>")]
                quotes = [x for x in sub if not x.startswith("<li>")]
                inner = txt + (f"<ul>{''.join(subs)}</ul>" if subs else "") + "".join(quotes)
                lis.append(f"<li>{inner}</li>")
            tag = "ol" if ordered else "ul"
            st = f' start="{start}"' if ordered and start != 1 else ""
            out.append(f"<{tag}{st}>{''.join(lis)}</{tag}>")
            continue
        if re.match(r"^\*\(.*\)\*$", s):
            out.append(f'<p class="cue">{inline(s)}</p>')
            i += 1
            continue
        buf = []
        while i < n and lines[i].strip() and not lines[i].strip().startswith(("> ", "- ", "|", "#", "---")) \
                and not re.match(r"^\d+\. ", lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(buf))}</p>")
    return "\n".join(out)


def build():
    md = SRC.read_text(encoding="utf-8").splitlines()
    title = md[0].lstrip("# ").strip()
    # bảng thời gian
    times = []
    for ln in md:
        m = re.match(r"^\| (\d+) \| (.+?) \| (\d+:\d\d) \| (\d+:\d\d) \|$", ln)
        if m:
            mm, ss = m.group(4).split(":")
            times.append((int(m.group(1)), re.sub(r"\*\*", "", m.group(2)), m.group(3), int(mm) * 60 + int(ss)))
    total = sum(t[3] for t in times)
    # tách phần mở đầu và các mục ##
    idx = [i for i, l in enumerate(md) if l.startswith("## ")]
    intro = md[1:idx[0]]
    intro = [l for l in intro if not re.match(r"^\|", l)]
    sections = []
    for k, a in enumerate(idx):
        b = idx[k + 1] if k + 1 < len(idx) else len(md)
        sections.append((md[a][3:].strip(), md[a + 1:b]))

    bar = "".join(
        f'<a class="seg{" key" if t[0] in (3, 9) else ""}" href="#s{t[0]}" style="flex:{t[3]}" '
        f'title="Slide {t[0]}: {html.escape(t[1])}"><b>{t[0]}</b></a>' for t in times)
    rows = "".join(
        f'<a class="row" href="#s{t[0]}"><span class="t">{t[2]}</span><span class="n">{t[0]}</span>'
        f'<span class="l">{html.escape(t[1])}</span><span class="d">{t[3] // 60}:{t[3] % 60:02d}</span></a>'
        for t in times)
    dur = {t[0]: t[3] for t in times}
    start = {t[0]: t[2] for t in times}

    body, nav = [], []
    for name, lines in sections:
        m = re.match(r"^Slide (\d+)\. (.*)", name)
        if m:
            k = int(m.group(1))
            sid = f"s{k}"
            d = dur.get(k, 0)
            nav.append(f'<a href="#{sid}">{k}</a>')
            body.append(f'<section class="slide" id="{sid}"><header><span class="num">{k}</span>'
                        f'<h2>{inline(m.group(2))}</h2><span class="time">{start.get(k, "")} · {d // 60}:{d % 60:02d}</span>'
                        f'</header>{convert(lines)}</section>')
        else:
            sid = slug(name)
            short = {"kịch-bản-demo-trực-tiếp-khoảng-1-phút-50-giây": "Demo"}.get(sid, None)
            if name.startswith("Kịch bản demo"):
                short = "Demo"
            elif name.startswith("Câu hỏi"):
                short = "Hỏi đáp"
            elif name.startswith("Mẹo"):
                short = "Mẹo"
            nav.append(f'<a href="#{sid}">{short or name}</a>')
            body.append(f'<section class="extra" id="{sid}"><h2>{inline(name)}</h2>{convert(lines)}</section>')

    page = f"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kịch bản bảo vệ</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:ital,wght@0,400;0,600;0,700;1,400&display=swap" rel="stylesheet">
<style>
/* VOICE: bình tĩnh, rõ, như bộ thẻ nhắc lời của người trình bày.
   IDEA: tập thẻ nhắc lời (cue cards) cho một bài nói 10 phút.
   PICTURE: thanh thời gian 10 phút chia theo slide, bấm để nhảy tới slide.
   COLOUR and TYPE: xanh NEU #005088 chủ đạo, vàng #F8C00A làm điểm nhấn, nền trắng; Be Vietnam Pro.
   LAYOUT: một cột đọc, mỗi slide một thẻ; lời nói chữ lớn, động tác chữ nghiêng nhỏ. */
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#0b1620);--ink:light-dark(#14212b,#e9eef2);--mut:light-dark(#5b6872,#9aa8b3);
--blue:light-dark(#005088,#6fb2e6);--band:light-dark(#005088,#0f2f4a);--soft:light-dark(#eef4f9,#13283a);--line:light-dark(#d7e1e9,#24394b);--gold:#F8C00A}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
html{{scroll-padding-top:16px}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 "Be Vietnam Pro",system-ui,sans-serif;overflow-x:clip}}
.top{{background:var(--band);color:#fff;padding:28px max(5vw,16px) 22px}}
.top h1{{margin:0 0 6px;font-size:clamp(26px,6vw,40px);line-height:1.1;text-wrap:balance}}
.top .meta{{opacity:.85;font-size:14px;margin:0 0 18px}}
.bar{{display:flex;gap:3px;height:44px;border-radius:8px;overflow:hidden}}
.seg{{display:flex;align-items:center;justify-content:center;background:rgba(255,255,255,.18);color:#fff;text-decoration:none;font-size:13px;min-width:18px}}
.seg.key{{background:var(--gold);color:#14212b}}
.scale{{display:flex;justify-content:space-between;font-size:12px;opacity:.8;margin-top:6px}}
.wrap{{max-width:760px;margin:0 auto;padding:0 max(4vw,16px) 64px}}
.rows{{margin:18px 0 8px;border-top:1px solid var(--line)}}
.row{{display:grid;grid-template-columns:3.2em 2em 1fr 3.2em;gap:8px;padding:10px 2px;border-bottom:1px solid var(--line);color:var(--ink);text-decoration:none;align-items:baseline}}
.row .t,.row .d{{font-variant-numeric:tabular-nums;color:var(--mut);font-size:14px;white-space:nowrap}}
.row .d{{text-align:right}}.row .n{{font-weight:700;color:var(--blue)}}
.nav{{display:flex;gap:6px;overflow-x:auto;padding:12px 0;position:relative}}
.nav a{{flex:none;padding:8px 12px;border-radius:999px;background:var(--soft);color:var(--blue);text-decoration:none;font-weight:600;font-size:14px;min-height:40px;display:flex;align-items:center}}
@media(min-width:900px){{.nav{{position:sticky;top:0;background:var(--bg);z-index:2}}}}
details.intro{{background:var(--soft);border-radius:10px;padding:12px 16px;margin:8px 0 16px}}
details.intro summary{{font-weight:600;cursor:pointer;color:var(--blue)}}
section{{padding:22px 0;border-bottom:1px solid var(--line)}}
.slide header{{display:grid;grid-template-columns:auto 1fr;gap:4px 12px;align-items:center;margin-bottom:10px}}
.slide .num{{grid-row:span 2;width:44px;height:44px;border-radius:50%;background:var(--blue);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:18px}}
.slide h2,.extra h2{{margin:0;font-size:22px;line-height:1.2;text-wrap:balance}}
.slide .time{{color:var(--mut);font-size:13px;font-variant-numeric:tabular-nums}}
.cue{{color:var(--mut);font-size:15px;margin:8px 0}}
blockquote.say{{margin:12px 0;padding:4px 0 4px 16px;border-left:4px solid var(--blue)}}
blockquote.say p{{font-size:18px;line-height:1.65;margin:0 0 12px}}
blockquote.say em{{color:var(--mut);font-size:15px}}
strong{{color:var(--blue)}}
li{{margin:6px 0}}li blockquote.say p{{font-size:17px}}
code{{font-size:14px;background:var(--soft);padding:1px 5px;border-radius:4px;overflow-wrap:anywhere}}
.tbl{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;margin:10px 0;font-size:15px}}
th,td{{text-align:left;vertical-align:top;padding:8px;border-bottom:1px solid var(--line)}}th{{color:var(--mut);font-weight:600}}
.up{{position:fixed;right:16px;bottom:16px;width:46px;height:46px;border-radius:50%;background:var(--blue);color:#fff;display:flex;align-items:center;justify-content:center;text-decoration:none;font-size:20px;box-shadow:0 2px 8px rgba(0,0,0,.25)}}
@media(max-width:600px){{table{{font-size:14px}}.stack thead{{display:none}}.stack tr{{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}}.stack td{{display:block;border:0;padding:3px 0}}.stack td::before{{content:attr(data-l);display:block;color:var(--mut);font-size:13px;font-weight:600}}}}
</style></head><body>
<div class="top" id="top">
<h1>{inline(title)}</h1>
<p class="meta">Nguyễn Hải Hoàng · 11236110 · lời nói trong khung xanh, động tác in nghiêng</p>
<div class="bar">{bar}</div>
<div class="scale"><span>0:00</span><span>{total // 60}:{total % 60:02d}</span></div>
</div>
<div class="wrap">
<div class="rows">{rows}</div>
<details class="intro"><summary>Quy ước và lưu ý</summary>{convert(intro)}</details>
<nav class="nav">{''.join(nav)}</nav>
{''.join(body)}
</div>
<a class="up" href="#top" aria-label="Lên đầu trang">↑</a>
</body></html>
"""
    OUT.write_text(page, encoding="utf-8")
    print("wrote", OUT, len(page))


if __name__ == "__main__":
    build()
