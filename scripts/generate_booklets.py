import argparse
import json
import os
import shutil
import subprocess
import sys
from collections import OrderedDict
from datetime import datetime

import fitz  # PyMuPDF
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCEL_JSON = os.path.join(BASE_DIR, "src", "data", "excel_cezalar.json")
DOCS_DIR = os.path.join(BASE_DIR, "public", "dokumanlar")
META_JSON = os.path.join(DOCS_DIR, "meta.json")
ARSIV_DIR = os.path.join(DOCS_DIR, "arsiv")
BACKUP_DIR = os.path.join(BASE_DIR, "Yedekler", "Kitapcik_Son_Yedek")

ARIAL_REG = r"C:\Windows\Fonts\arial.ttf"
ARIAL_BOLD = r"C:\Windows\Fonts\arialbd.ttf"

NAVY = (13 / 255, 59 / 255, 102 / 255)
RED = (185 / 255, 28 / 255, 28 / 255)
DARK = (15 / 255, 23 / 255, 42 / 255)
MUTED = (71 / 255, 85 / 255, 105 / 255)
LIGHT_BG = (248 / 255, 250 / 255, 252 / 255)
PINK_BG = (254 / 255, 242 / 255, 242 / 255)
BORDER = (203 / 255, 213 / 255, 225 / 255)
WHITE = (1, 1, 1)


def fmt_tl(val) -> str:
    if val is None:
        return "-"
    s = str(val).strip()
    if not s or s == "-":
        return "-"
    clean = s.replace(".", "")
    if clean.isdigit():
        return f"{int(clean):,} TL".replace(",", ".")
    return s


def fmt_madde36(bent) -> str:
    if not bent or str(bent).strip() == "-":
        return "-"
    b = str(bent).strip()
    return b if "36" in b else f"36/{b}"


def load_meta():
    if os.path.exists(META_JSON):
        with open(META_JSON, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"activeYear": 2027, "year": 2027, "docsYear": 2027, "availableYears": [2026, 2027]}


def load_cezalar(year: int):
    arsiv_file = os.path.join(ARSIV_DIR, str(year), "cezalar.json")
    src = arsiv_file if os.path.exists(arsiv_file) else EXCEL_JSON
    with open(src, "r", encoding="utf-8") as f:
        d = json.load(f)
    return d.get("TümCezalar", d) if isinstance(d, dict) else d


def group_by_category(items):
    groups = OrderedDict()
    for it in items:
        cat = (it.get("kategori") or it.get("ana_baslik") or "Diğer İhlaller").strip()
        groups.setdefault(cat, []).append(it)
    return groups


def wrap_lines(text: str, max_chars: int):
    words = str(text or "").split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= max_chars:
            cur = f"{cur} {w}".strip()
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines or ["-"]


def build_pdf(items, year: int, out_path: str, page_size: str, title_text: str, cover_pdf_path: str = None):
    # A6: 297.6 x 419.5 pt | A5: 419.5 x 595.3 pt
    if page_size == "A5":
        pw, ph = 419.5, 595.3
        margin = 22
        fs_title = 10.5
        fs_body = 7.8
        fs_small = 6.8
        max_chars = 58
    else:
        pw, ph = 297.6, 419.5
        margin = 14
        fs_title = 8.5
        fs_body = 6.3
        fs_small = 5.5
        max_chars = 42

    doc = fitz.open()
    has_arial = os.path.exists(ARIAL_REG) and os.path.exists(ARIAL_BOLD)
    f_reg = "tr_reg" if has_arial else "helv"
    f_bold = "tr_bold" if has_arial else "hebo"
    ff_reg = ARIAL_REG if has_arial else None
    ff_bold = ARIAL_BOLD if has_arial else None

    # Kapak sayfası: mevcut A6 PDF'in kapağı varsa ilk sayfayı al, yoksa temiz kapak çiz
    cover_added = False
    if cover_pdf_path and os.path.exists(cover_pdf_path):
        try:
            src_doc = fitz.open(cover_pdf_path)
            if len(src_doc) > 0:
                p_cov = doc.new_page(width=pw, height=ph)
                p_cov.show_pdf_page(fitz.Rect(0, 0, pw, ph), src_doc, 0)
                cover_added = True
            src_doc.close()
        except Exception:
            cover_added = False

    if not cover_added:
        p_cov = doc.new_page(width=pw, height=ph)
        p_cov.draw_rect(fitz.Rect(0, 0, pw, ph), color=NAVY, fill=NAVY)
        p_cov.draw_rect(fitz.Rect(0, ph * 0.42, pw, ph * 0.50), color=RED, fill=RED)
        p_cov.insert_text(fitz.Point(margin, ph * 0.25), "T.C. SİNOP VALİLİĞİ", fontname=f_bold, fontfile=ff_bold, fontsize=fs_title + 4, color=WHITE)
        p_cov.insert_text(fitz.Point(margin, ph * 0.31), "İl Tarım ve Orman Müdürlüğü", fontname=f_reg, fontfile=ff_reg, fontsize=fs_title + 1, color=WHITE)
        p_cov.insert_text(fitz.Point(margin, ph * 0.47), f"{year} YILI — {title_text}", fontname=f_bold, fontfile=ff_bold, fontsize=fs_title + 2, color=WHITE)

    groups = group_by_category(items)
    content_w = pw - 2 * margin
    page = None
    y = 0
    page_num = 1

    def new_content_page():
        nonlocal page, y, page_num
        page = doc.new_page(width=pw, height=ph)
        page_num += 1
        # Üst başlık şeridi
        page.draw_rect(fitz.Rect(0, 0, pw, 22), color=NAVY, fill=NAVY)
        page.insert_text(
            fitz.Point(margin, 14),
            f"{year} {title_text} — Sinop İl Tarım ve Orman Müdürlüğü",
            fontname=f_bold, fontfile=ff_bold, fontsize=fs_small + 0.5, color=WHITE,
        )
        # Alt sayfa numarası
        page.insert_text(
            fitz.Point(pw / 2 - 12, ph - 8),
            f"— {page_num} —",
            fontname=f_reg, fontfile=ff_reg, fontsize=fs_small, color=MUTED,
        )
        y = 32

    new_content_page()

    for cat_name, rows in groups.items():
        # Kategori başlık bandı sığmazsa yeni sayfa
        if y + 36 > ph - 18:
            new_content_page()

        page.draw_rect(fitz.Rect(margin, y, pw - margin, y + 16), color=NAVY, fill=NAVY)
        page.insert_text(
            fitz.Point(margin + 6, y + 11.5),
            cat_name[:55],
            fontname=f_bold, fontfile=ff_bold, fontsize=fs_body + 0.8, color=WHITE,
        )
        y += 20

        for it in rows:
            reason_lines = wrap_lines(it.get("ihlal_nedeni", ""), max_chars)
            ref_parts = []
            if it.get("kanun_maddesi") and it.get("kanun_maddesi") != "-":
                ref_parts.append(f"Kanun: {it['kanun_maddesi']}")
            if it.get("yonetmelik") and it.get("yonetmelik") != "-":
                ref_parts.append(f"Yön: {it['yonetmelik']}")
            if it.get("teblig") and it.get("teblig") != "-":
                ref_parts.append(f"Tebliğ: {it['teblig']}")
            ref_parts.append(f"Bent: {fmt_madde36(it.get('madde_36_bendi'))}")
            ref_line = " | ".join(ref_parts)

            el_koyma = f"El Koyma: Ürün {it.get('el_koyma_urun', '-')} • Vasıta {it.get('el_koyma_vasita', '-')}"
            tutar_str = fmt_tl(it.get("para_cezasi_tl"))

            line_h = fs_body + 2.2
            card_h = 8 + len(reason_lines) * line_h + (fs_small + 3) * 2 + 4

            if y + card_h > ph - 18:
                new_content_page()

            # Kart çerçevesi
            page.draw_rect(fitz.Rect(margin, y, pw - margin, y + card_h), color=BORDER, fill=LIGHT_BG, width=0.5)
            # Sağ tarafta tutar kutusu
            tutar_w = 68 if page_size == "A5" else 52
            page.draw_rect(fitz.Rect(pw - margin - tutar_w, y, pw - margin, y + card_h), color=BORDER, fill=PINK_BG, width=0.5)

            cy = y + fs_body + 3
            for rl in reason_lines:
                page.insert_text(fitz.Point(margin + 5, cy), rl, fontname=f_bold, fontfile=ff_bold, fontsize=fs_body, color=DARK)
                cy += line_h

            page.insert_text(fitz.Point(margin + 5, cy + 1), ref_line[: max_chars + 12], fontname=f_reg, fontfile=ff_reg, fontsize=fs_small, color=NAVY)
            page.insert_text(fitz.Point(margin + 5, cy + fs_small + 4), el_koyma[: max_chars + 12], fontname=f_reg, fontfile=ff_reg, fontsize=fs_small, color=MUTED)

            # Tutar
            page.insert_text(
                fitz.Point(pw - margin - tutar_w + 4, y + card_h / 2 + 3),
                tutar_str,
                fontname=f_bold, fontfile=ff_bold, fontsize=fs_body + 0.5, color=RED,
            )

            y += card_h + 4

        y += 4

    doc.set_metadata({"title": f"{year} {title_text}"})
    tmp = out_path + ".tmp.pdf"
    doc.save(tmp, garbage=3, deflate=True)
    doc.close()
    shutil.move(tmp, out_path)
    return page_num


def build_pptx(items, year: int, out_pptx: str, out_pdf: str):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    c_navy = RGBColor(13, 59, 102)
    c_red = RGBColor(185, 28, 28)
    c_white = RGBColor(255, 255, 255)
    c_dark = RGBColor(15, 23, 42)
    c_light = RGBColor(241, 245, 249)

    # Kapak Slaytı
    sl = prs.slides.add_slide(blank)
    bg = sl.background.fill
    bg.solid()
    bg.fore_color.rgb = c_navy

    tb = sl.shapes.add_textbox(Inches(1), Inches(1.4), Inches(11.3), Inches(1.2))
    p = tb.text_frame.paragraphs[0]
    p.text = "T.C. SİNOP VALİLİĞİ — İL TARIM VE ORMAN MÜDÜRLÜĞÜ"
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = c_white

    badge = sl.shapes.add_shape(1, Inches(1), Inches(2.7), Inches(3.2), Inches(0.75))
    badge.fill.solid()
    badge.fill.fore_color.rgb = c_red
    badge.line.fill.background()
    bp = badge.text_frame.paragraphs[0]
    bp.text = f"{year} YILI"
    bp.alignment = PP_ALIGN.CENTER
    bp.font.size = Pt(22)
    bp.font.bold = True
    bp.font.color.rgb = c_white

    tb2 = sl.shapes.add_textbox(Inches(1), Inches(3.7), Inches(11.3), Inches(2.0))
    p2 = tb2.text_frame.paragraphs[0]
    p2.text = "1380 SAYILI SU ÜRÜNLERİ KANUNU\nİDARİ PARA CEZASI İŞLEMLERİ EL KİTABI"
    p2.font.size = Pt(34)
    p2.font.bold = True
    p2.font.color.rgb = c_white

    groups = group_by_category(items)
    rows_per_slide = 7

    for cat_name, rows in groups.items():
        for start in range(0, len(rows), rows_per_slide):
            chunk = rows[start : start + rows_per_slide]
            sl = prs.slides.add_slide(blank)

            # Üst bant
            hdr = sl.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
            hdr.fill.solid()
            hdr.fill.fore_color.rgb = c_navy
            hdr.line.fill.background()
            hp = hdr.text_frame.paragraphs[0]
            hp.text = f"  {year} İPC — {cat_name}"
            hp.font.size = Pt(20)
            hp.font.bold = True
            hp.font.color.rgb = c_white

            table_shape = sl.shapes.add_table(len(chunk) + 1, 4, Inches(0.45), Inches(1.2), Inches(12.43), Inches(5.8))
            tbl = table_shape.table
            tbl.columns[0].width = Inches(6.2)
            tbl.columns[1].width = Inches(2.6)
            tbl.columns[2].width = Inches(1.7)
            tbl.columns[3].width = Inches(1.93)

            headers = ["İhlal Konusu", "Kanun / Yön / Tebliğ", "Ceza Maddesi", f"{year} İPC"]
            for ci, htxt in enumerate(headers):
                cell = tbl.cell(0, ci)
                cell.fill.solid()
                cell.fill.fore_color.rgb = c_navy
                cp = cell.text_frame.paragraphs[0]
                cp.text = htxt
                cp.font.size = Pt(12)
                cp.font.bold = True
                cp.font.color.rgb = c_white

            for ri, it in enumerate(chunk, start=1):
                refs = f"K:{it.get('kanun_maddesi','-')} | Y:{it.get('yonetmelik','-')} | T:{it.get('teblig','-')}"
                vals = [
                    str(it.get("ihlal_nedeni", ""))[:110],
                    refs,
                    f"Md. {fmt_madde36(it.get('madde_36_bendi'))}",
                    fmt_tl(it.get("para_cezasi_tl")),
                ]
                for ci, v in enumerate(vals):
                    cell = tbl.cell(ri, ci)
                    if ri % 2 == 0:
                        cell.fill.solid()
                        cell.fill.fore_color.rgb = c_light
                    cp = cell.text_frame.paragraphs[0]
                    cp.text = v
                    cp.font.size = Pt(11)
                    if ci == 3:
                        cp.font.bold = True
                        cp.font.color.rgb = c_red
                    else:
                        cp.font.color.rgb = c_dark

    prs.save(out_pptx)

    # PDF önizleme üret
    pdf_ok = False
    try:
        ps_cmd = (
            f"$ppt = New-Object -ComObject PowerPoint.Application; "
            f"$pres = $ppt.Presentations.Open('{out_pptx}', $true, $false, $false); "
            f"$pres.SaveAs('{out_pdf}', 32); "
            f"$pres.Close()"
        )
        res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], capture_output=True, text=True, timeout=60)
        pdf_ok = res.returncode == 0
        if pdf_ok and os.path.exists(out_pdf):
            pdoc = fitz.open(out_pdf)
            pm = dict(pdoc.metadata or {})
            pm["title"] = f"{year} İPC El Kitabı Sunumu"
            pdoc.set_metadata(pm)
            ptmp = out_pdf + ".tmp.pdf"
            pdoc.save(ptmp, garbage=2, deflate=True)
            pdoc.close()
            shutil.move(ptmp, out_pdf)
    except Exception:
        pdf_ok = False

    return len(prs.slides), pdf_ok


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--year", type=int, default=None)
    parser.add_argument("--out-dir", type=str, default=None, help="Opsiyonel test çıktı klasörü")
    args = parser.parse_args()

    meta = load_meta()
    year = args.year or int(meta.get("activeYear") or meta.get("year") or 2027)
    items = load_cezalar(year)

    target_dir = args.out_dir if args.out_dir else DOCS_DIR
    os.makedirs(target_dir, exist_ok=True)

    # Gerçek üretimse önce mevcut dosyaları yedekle
    existing_cover = os.path.join(DOCS_DIR, "IPC_El_Kitabi.pdf")
    if not args.out_dir:
        os.makedirs(BACKUP_DIR, exist_ok=True)
        for fname in ["IPC_El_Kitabi.pdf", "IPC_Kitapcigi.pdf", "IPC_El_Kitabi_Sunumu.pptx", "IPC_El_Kitabi_Sunumu.pdf"]:
            src = os.path.join(DOCS_DIR, fname)
            if os.path.exists(src):
                shutil.copy2(src, os.path.join(BACKUP_DIR, fname))
        existing_cover = os.path.join(BACKUP_DIR, "IPC_El_Kitabi.pdf")

    out_a6 = os.path.join(target_dir, "IPC_El_Kitabi.pdf")
    out_a5 = os.path.join(target_dir, "IPC_Kitapcigi.pdf")
    out_pptx = os.path.join(target_dir, "IPC_El_Kitabi_Sunumu.pptx")
    out_pptx_pdf = os.path.join(target_dir, "IPC_El_Kitabi_Sunumu.pdf")

    p_a6 = build_pdf(items, year, out_a6, "A6", "İPC El Kitabı", cover_pdf_path=existing_cover)
    p_a5 = build_pdf(items, year, out_a5, "A5", "İPC Kitapçığı", cover_pdf_path=existing_cover)
    slides_count, ppt_pdf_ok = build_pptx(items, year, out_pptx, out_pptx_pdf)

    if not args.out_dir:
        # Yıl arşivini ve meta zaman damgasını da güncelle
        yr_dir = os.path.join(ARSIV_DIR, str(year))
        os.makedirs(yr_dir, exist_ok=True)
        for src in [out_a6, out_a5, out_pptx, out_pptx_pdf]:
            if os.path.exists(src):
                shutil.copy2(src, os.path.join(yr_dir, os.path.basename(src)))
        meta["updatedAt"] = datetime.now().isoformat()
        with open(META_JSON, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)

    # Şube İşlemleri El Kitabı (A6, A5/2, A6/2) ve Sunumu da güncel verilerle otomatik yenile
    sube_script = os.path.join(BASE_DIR, "scripts", "generate_sube_el_kitabi.py")
    if os.path.exists(sube_script):
        subprocess.run([sys.executable, sube_script], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(json.dumps({
        "success": True,
        "year": year,
        "recordCount": len(items),
        "a6Pages": p_a6,
        "a5Pages": p_a5,
        "pptxSlides": slides_count,
        "pptxPdfOk": ppt_pdf_ok,
    }, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"success": False, "error": str(exc)}, ensure_ascii=False))
        sys.exit(1)
