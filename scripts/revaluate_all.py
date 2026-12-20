import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from decimal import Decimal, ROUND_DOWN

import fitz  # PyMuPDF
from pptx import Presentation

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCEL_JSON = os.path.join(BASE_DIR, "src", "data", "excel_cezalar.json")
DOCS_DIR = os.path.join(BASE_DIR, "public", "dokumanlar")
META_JSON = os.path.join(DOCS_DIR, "meta.json")
ARSIV_DIR = os.path.join(DOCS_DIR, "arsiv")
BACKUP_DIR = os.path.join(BASE_DIR, "Yedekler", "YDO_Son_Yedek")

PPTX_FILE = os.path.join(DOCS_DIR, "IPC_El_Kitabi_Sunumu.pptx")
PPTX_PDF_FILE = os.path.join(DOCS_DIR, "IPC_El_Kitabi_Sunumu.pdf")
PDF_A6_FILE = os.path.join(DOCS_DIR, "IPC_El_Kitabi.pdf")
PDF_A5_FILE = os.path.join(DOCS_DIR, "IPC_Kitapcigi.pdf")

TL_PATTERN = re.compile(r"\b(\d{1,3}(?:\.\d{3})+|\d{3,})(\s*)(TL|₺)")
DOTTED_AMOUNT_PATTERN = re.compile(
    r"\b(\d{1,3}(?:\.\d{3})+)\b(?!\s*(?:[–—-]\s*\d{1,3}(?:\.\d{3})+\s*)?(?:gün|adet|ton|kg|gr|ml|lt|saat|yıl|ay|hafta|metre|cm|mm|kulaç|mil|km)\b)",
    re.IGNORECASE,
)


def format_tr_number(value: int) -> str:
    return f"{int(value):,}".replace(",", ".")


def calc_revaluated(old_val: int, multiplier: Decimal) -> int:
    return int((Decimal(old_val) * multiplier).to_integral_value(rounding=ROUND_DOWN))


def parse_tr_number(num_str: str) -> int:
    return int(num_str.replace(".", "").strip())


def load_meta():
    if os.path.exists(META_JSON):
        with open(META_JSON, "r", encoding="utf-8") as f:
            data = json.load(f)
            if "activeYear" not in data:
                data["activeYear"] = data.get("year", 2026)
            if "docsYear" not in data:
                data["docsYear"] = 2027
            if "availableYears" not in data:
                data["availableYears"] = [data["activeYear"]]
            if "yearRates" not in data:
                data["yearRates"] = {}
            return data
    return {
        "activeYear": 2026,
        "year": 2026,
        "docsYear": 2027,
        "availableYears": [2026],
        "yearRates": {"2026": 25.49},
        "lastRate": None,
        "updatedAt": None,
        "hasBackup": False,
    }


def archive_year_files(year: int, include_docs: bool = False):
    year_dir = os.path.join(ARSIV_DIR, str(year))
    os.makedirs(year_dir, exist_ok=True)
    if os.path.exists(EXCEL_JSON):
        shutil.copy2(EXCEL_JSON, os.path.join(year_dir, "cezalar.json"))
    if include_docs:
        for src in [PPTX_FILE, PPTX_PDF_FILE, PDF_A6_FILE, PDF_A5_FILE]:
            if os.path.exists(src):
                shutil.copy2(src, os.path.join(year_dir, os.path.basename(src)))


def save_meta(meta):
    with open(META_JSON, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)


def create_backup():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    for src in [EXCEL_JSON, META_JSON, PPTX_FILE, PPTX_PDF_FILE, PDF_A6_FILE, PDF_A5_FILE]:
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(BACKUP_DIR, os.path.basename(src)))


def rollback_backup():
    if not os.path.exists(BACKUP_DIR):
        raise RuntimeError("Geri alınacak yedek bulunamadı.")

    restored = []
    mapping = {
        "excel_cezalar.json": EXCEL_JSON,
        "meta.json": META_JSON,
        "IPC_El_Kitabi_Sunumu.pptx": PPTX_FILE,
        "IPC_El_Kitabi_Sunumu.pdf": PPTX_PDF_FILE,
        "IPC_El_Kitabi.pdf": PDF_A6_FILE,
        "IPC_Kitapcigi.pdf": PDF_A5_FILE,
    }
    for fname, dest in mapping.items():
        src = os.path.join(BACKUP_DIR, fname)
        if os.path.exists(src):
            shutil.copy2(src, dest)
            restored.append(fname)

    meta = load_meta()
    meta["hasBackup"] = False
    save_meta(meta)

    with open(EXCEL_JSON, "r", encoding="utf-8") as f:
        cezalar_data = json.load(f)

    return {
        "success": True,
        "restored": restored,
        "meta": meta,
        "cezalar": cezalar_data.get("TümCezalar", cezalar_data) if isinstance(cezalar_data, dict) else cezalar_data,
    }


def scale_text_amounts_and_year(text: str, multiplier: Decimal, old_year: int, new_year: int):
    changed_amounts = 0

    def repl_dotted(m):
        nonlocal changed_amounts
        raw_num = m.group(1)
        try:
            old_val = parse_tr_number(raw_num)
            if old_val < 500 or old_val == 1380:
                return m.group(0)
            new_val = calc_revaluated(old_val, multiplier)
            changed_amounts += 1
            return format_tr_number(new_val)
        except Exception:
            return m.group(0)

    # 1. Tüm binlik noktalı TL tutarlarını (aralıklı, slash'lı, parantezli, tekli) dönüştür
    # (5.000–10.000 gün gibi gün/adet/ton birimli sayılara dokunmaz)
    updated = DOTTED_AMOUNT_PATTERN.sub(repl_dotted, text)

    # 2. Noktasız 3-4 haneli "500 TL" gibi tutarları da yakala
    def repl_plain_tl(m):
        nonlocal changed_amounts
        raw_num, space, unit = m.group(1), m.group(2), m.group(3)
        if "." in raw_num:
            return m.group(0)
        try:
            old_val = parse_tr_number(raw_num)
            new_val = calc_revaluated(old_val, multiplier)
            changed_amounts += 1
            return f"{format_tr_number(new_val)}{space}{unit}"
        except Exception:
            return m.group(0)

    updated = TL_PATTERN.sub(repl_plain_tl, updated)

    if old_year and new_year and old_year != new_year:
        updated = re.sub(rf"\b{old_year}\b", str(new_year), updated)
        # Kapaktaki "2 0 2 7" gibi aralıklı rakamlı yılları da değiştir
        spaced_old = r"\s+".join(list(str(old_year)))
        spaced_new = " ".join(list(str(new_year)))
        updated = re.sub(rf"\b{spaced_old}\b", spaced_new, updated)

    return updated, changed_amounts


def scale_pdf_span_text(text: str, multiplier: Decimal, old_year: int, new_year: int):
    # 1. Önce TL/₺ içeren tutarlar + yıl + aralıklı yıl
    updated, changed_amounts = scale_text_amounts_and_year(text, multiplier, old_year, new_year)

    # 2. Ayrı span'da tek başına duran binlik noktalı tutarlar (ör. "60.587", "121.196", "1.212.044")
    if changed_amounts == 0:
        stripped = updated.strip()
        if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", stripped):
            old_val = parse_tr_number(stripped)
            if old_val >= 500 and old_val != 1380:
                new_val = calc_revaluated(old_val, multiplier)
                leading = updated[: len(updated) - len(updated.lstrip())]
                trailing = updated[len(updated.rstrip()) :]
                updated = f"{leading}{format_tr_number(new_val)}{trailing}"
                changed_amounts += 1

    return updated, changed_amounts
def scale_json_value(val, multiplier: Decimal):
    if val is None:
        return val, False
    s = str(val).strip()
    if not s or s == "-":
        return val, False

    # Saf sayı (ör. "9473" veya "9.473")
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+|\d+", s):
        num = parse_tr_number(s)
        if num > 0:
            new_num = calc_revaluated(num, multiplier)
            return str(new_num), True
        return val, False

    # Metin içinde geçen sayılar (ör. "5000 - 10000" veya "12.109 TL")
    changed = False

    def repl_num(m):
        nonlocal changed
        raw = m.group(0)
        num = parse_tr_number(raw)
        if num >= 100:  # Madde no/tek haneli sayılara dokunma
            changed = True
            return str(calc_revaluated(num, multiplier))
        return raw

    new_s = re.sub(r"\b(?:\d{1,3}(?:\.\d{3})+|\d{3,})\b", repl_num, s)
    return new_s, changed


def update_excel_json(multiplier: float):
    with open(EXCEL_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    items = data.get("TümCezalar", data) if isinstance(data, dict) else data
    updated_count = 0

    for item in items:
        item_changed = False
        if "para_cezasi_tl" in item:
            new_v, ch = scale_json_value(item["para_cezasi_tl"], multiplier)
            if ch:
                item["para_cezasi_tl"] = new_v
                item_changed = True

        if isinstance(item.get("ceza_oranlari"), dict):
            for k in list(item["ceza_oranlari"].keys()):
                new_v, ch = scale_json_value(item["ceza_oranlari"][k], multiplier)
                if ch:
                    item["ceza_oranlari"][k] = new_v
                    item_changed = True

        if item_changed:
            updated_count += 1

    with open(EXCEL_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    return updated_count, items


def update_text_frame(tf, multiplier: float, old_year: int, new_year: int):
    count = 0
    for p in tf.paragraphs:
        # Önce run bazlı kontrol (stil %100 korunur)
        full_text = p.text
        new_full, c_full = scale_text_amounts_and_year(full_text, multiplier, old_year, new_year)
        if new_full == full_text:
            continue

        # Runların her birini ayrı ayrı dene
        run_changed_total = 0
        run_texts = []
        for r in p.runs:
            nt, rc = scale_text_amounts_and_year(r.text, multiplier, old_year, new_year)
            run_texts.append((r, nt))
            run_changed_total += rc

        joined = "".join(nt for _, nt in run_texts)
        if joined == new_full:
            for r, nt in run_texts:
                if r.text != nt:
                    r.text = nt
            count += run_changed_total
        else:
            # Sayı birden fazla run'a bölünmüşse ilk run'a yaz, diğerlerini boşalt (stil korunur)
            if p.runs:
                p.runs[0].text = new_full
                for r in p.runs[1:]:
                    r.text = ""
                count += c_full
    return count


def process_shapes(shapes, multiplier: float, old_year: int, new_year: int):
    total = 0
    for sh in shapes:
        if sh.has_text_frame:
            total += update_text_frame(sh.text_frame, multiplier, old_year, new_year)
        if sh.has_table:
            for row in sh.table.rows:
                for cell in row.cells:
                    total += update_text_frame(cell.text_frame, multiplier, old_year, new_year)
        if hasattr(sh, "shapes"):
            total += process_shapes(sh.shapes, multiplier, old_year, new_year)
    return total


def refresh_pptx_embedded_pages(prs):
    if not os.path.exists(PDF_A6_FILE):
        return 0
    doc = fitz.open(PDF_A6_FILE)
    non_blank_pages = [i for i in range(len(doc)) if len(doc[i].get_text("text").strip()) > 0]
    replaced = 0
    for slide_idx, slide in enumerate(prs.slides):
        if slide_idx >= len(non_blank_pages):
            break
        pdf_page_idx = non_blank_pages[slide_idx]
        for sh in slide.shapes:
            if sh.shape_type == 13 and sh.height > 5000000:
                pix = doc[pdf_page_idx].get_pixmap(dpi=180)
                rId = sh._element.blipFill.blip.rEmbed
                slide.part.related_part(rId)._blob = pix.tobytes("png")
                replaced += 1
                break
    doc.close()
    return replaced


def update_pptx(multiplier: Decimal, old_year: int, new_year: int):
    if not os.path.exists(PPTX_FILE):
        return 0, False

    prs = Presentation(PPTX_FILE)
    total_changes = 0
    for slide in prs.slides:
        total_changes += process_shapes(slide.shapes, multiplier, old_year, new_year)

    refresh_pptx_embedded_pages(prs)
    prs.save(PPTX_FILE)

    # PowerPoint COM ile PDF önizlemesini yenile
    pdf_refreshed = False
    try:
        ps_cmd = (
            f"$ppt = New-Object -ComObject PowerPoint.Application; "
            f"$pres = $ppt.Presentations.Open('{PPTX_FILE}', $true, $false, $false); "
            f"$pres.SaveAs('{PPTX_PDF_FILE}', 32); "
            f"$pres.Close()"
        )
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_cmd],
            capture_output=True,
            text=True,
            timeout=45,
        )
        pdf_refreshed = res.returncode == 0
        if pdf_refreshed and os.path.exists(PPTX_PDF_FILE):
            pdoc = fitz.open(PPTX_PDF_FILE)
            pm = dict(pdoc.metadata or {})
            pm["title"] = f"{new_year} İPC El Kitabı Sunumu"
            pdoc.set_metadata(pm)
            ptmp = PPTX_PDF_FILE + ".tmp.pdf"
            pdoc.save(ptmp, garbage=2, deflate=True)
            pdoc.close()
            shutil.move(ptmp, PPTX_PDF_FILE)
    except Exception:
        pdf_refreshed = False

    return total_changes, pdf_refreshed


def int_color_to_rgb(color_int: int):
    r = ((color_int >> 16) & 255) / 255.0
    g = ((color_int >> 8) & 255) / 255.0
    b = (color_int & 255) / 255.0
    return (r, g, b)


def sample_bg_color(page, rect):
    try:
        clip = fitz.Rect(
            max(0, rect.x0 - 2),
            max(0, rect.y0 - 2),
            min(page.rect.width, rect.x1 + 2),
            min(page.rect.height, rect.y1 + 2),
        )
        pix = page.get_pixmap(clip=clip, dpi=72)
        if pix.width > 0 and pix.height > 0:
            # Sol üst köşedeki arka plan pikselini al
            r, g, b = pix.pixel(0, 0)[:3]
            return (r / 255.0, g / 255.0, b / 255.0)
    except Exception:
        pass
    return (1, 1, 1)


def update_pdf(pdf_path: str, multiplier: Decimal, old_year: int, new_year: int):
    if not os.path.exists(pdf_path):
        return 0

    doc = fitz.open(pdf_path)
    total_changes = 0

    # PDF dahili başlık (metadata title) güncelle
    if new_year:
        meta_info = dict(doc.metadata or {})
        base_name = os.path.basename(pdf_path)
        if base_name == "IPC_El_Kitabi.pdf":
            meta_info["title"] = f"{new_year} İPC El Kitabı"
        elif base_name == "IPC_Kitapcigi.pdf":
            meta_info["title"] = f"{new_year} İPC Kitapçığı"
        elif base_name == "IPC_El_Kitabi_Sunumu.pdf":
            meta_info["title"] = f"{new_year} İPC El Kitabı Sunumu"
        doc.set_metadata(meta_info)

    arial_reg = r"C:\Windows\Fonts\arial.ttf"
    arial_bold = r"C:\Windows\Fonts\arialbd.ttf"
    has_arial = os.path.exists(arial_reg) and os.path.exists(arial_bold)

    for page in doc:
        text_dict = page.get_text("dict")
        replacements = []

        for block in text_dict.get("blocks", []):
            if block.get("type") != 0:
                continue
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    orig_text = span.get("text", "")
                    if not orig_text.strip():
                        continue
                    new_text, changed_amt = scale_pdf_span_text(orig_text, multiplier, old_year, new_year)
                    if new_text != orig_text:
                        rect = fitz.Rect(span["bbox"])
                        bg_color = sample_bg_color(page, rect)
                        text_color = int_color_to_rgb(span.get("color", 0))
                        font_size = span.get("size", 9.0)
                        is_bold = bool(span.get("flags", 0) & 16)
                        origin = span.get("origin", (rect.x0, rect.y1 - 1))
                        replacements.append((rect, bg_color, text_color, font_size, is_bold, origin, new_text))
                        total_changes += max(1, changed_amt)

        if replacements:
            for rect, bg_color, *_ in replacements:
                page.add_redact_annot(rect, fill=False)
            page.apply_redactions(
                images=fitz.PDF_REDACT_IMAGE_NONE,
                graphics=getattr(fitz, "PDF_REDACT_LINE_ART_NONE", 0),
            )

            for rect, bg_color, text_color, font_size, is_bold, origin, new_text in replacements:
                fontfile = (arial_bold if is_bold else arial_reg) if has_arial else None
                fontname = ("tr_bold" if is_bold else "tr_reg") if has_arial else ("hebo" if is_bold else "helv")
                cur_size = font_size
                tw = fitz.get_text_length(new_text, fontname="hebo" if is_bold else "helv", fontsize=cur_size)
                max_w = max(rect.width * 1.15, rect.width + 6)
                if tw > max_w and tw > 0:
                    cur_size = max(5.5, cur_size * (max_w / tw))
                page.insert_text(
                    fitz.Point(origin[0], origin[1]),
                    new_text,
                    fontname=fontname,
                    fontfile=fontfile,
                    fontsize=cur_size,
                    color=text_color,
                )

    tmp_path = pdf_path + ".tmp.pdf"
    doc.save(tmp_path, garbage=3, deflate=True)
    doc.close()
    shutil.move(tmp_path, pdf_path)
    return total_changes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--percentage", type=float, default=None)
    parser.add_argument("--year", type=int, default=None)
    parser.add_argument("--rollback", action="store_true")
    args = parser.parse_args()

    if args.rollback:
        result = rollback_backup()
        print(json.dumps(result, ensure_ascii=False))
        return

    if args.percentage is None:
        raise ValueError("Zam oranı (--percentage) zorunludur.")

    meta = load_meta()
    old_year = int(meta.get("activeYear") or meta.get("year") or 2026)
    docs_year = int(meta.get("docsYear") or old_year)
    new_year = int(args.year) if args.year else (old_year + 1)
    multiplier = Decimal("1") + (Decimal(str(args.percentage)) / Decimal("100"))

    # 1. Yedek al
    create_backup()

    # Kaynak yılı belirle:
    # - Hedef yılın arşivi zaten varsa (aynı yıl içinde ek artış) -> hedef yılın mevcut dosyalarını baz al
    # - Hedef yıl ilk kez oluşturuluyorsa (ör. 2028) -> bir önceki yılın (2027) arşivini baz al
    target_arsiv_dir = os.path.join(ARSIV_DIR, str(new_year))
    prev_arsiv_dir = os.path.join(ARSIV_DIR, str(new_year - 1))

    if os.path.exists(os.path.join(target_arsiv_dir, "cezalar.json")):
        source_year = new_year
        source_dir = target_arsiv_dir
    elif os.path.exists(os.path.join(prev_arsiv_dir, "cezalar.json")):
        source_year = new_year - 1
        source_dir = prev_arsiv_dir
    else:
        source_year = old_year
        source_dir = None

    # Kaynak dosyaları çalışma dizinine kopyala (varsa arşivden)
    if source_dir:
        src_cezalar = os.path.join(source_dir, "cezalar.json")
        if os.path.exists(src_cezalar):
            shutil.copy2(src_cezalar, EXCEL_JSON)
        for fname, dest in [
            ("IPC_El_Kitabi.pdf", PDF_A6_FILE),
            ("IPC_Kitapcigi.pdf", PDF_A5_FILE),
            ("IPC_El_Kitabi_Sunumu.pptx", PPTX_FILE),
            ("IPC_El_Kitabi_Sunumu.pdf", PPTX_PDF_FILE),
        ]:
            src_doc = os.path.join(source_dir, fname)
            if os.path.exists(src_doc):
                shutil.copy2(src_doc, dest)
        docs_year = source_year

    # 2. Sistem cezalarını güncelle ve yeni yılı arşive yaz
    json_updated, items = update_excel_json(multiplier)
    archive_year_files(new_year, include_docs=False)

    # 3. Kitapçıklar ve PowerPoint'i kaynak yıldan hedef yıla güncelle
    a6_changes = update_pdf(PDF_A6_FILE, multiplier, docs_year, new_year)
    a5_changes = update_pdf(PDF_A5_FILE, multiplier, docs_year, new_year)
    pptx_changes, pptx_pdf_ok = update_pptx(multiplier, docs_year, new_year)
    docs_year = new_year
    docs_updated = True
    archive_year_files(new_year, include_docs=True)

    # 4. Meta güncelle
    available_years = sorted(list(set(meta.get("availableYears", []) + [old_year, new_year])))
    year_rates = dict(meta.get("yearRates", {}))
    year_rates[str(new_year)] = args.percentage

    new_meta = {
        "activeYear": new_year,
        "year": new_year,
        "docsYear": docs_year,
        "availableYears": available_years,
        "yearRates": year_rates,
        "lastRate": args.percentage,
        "updatedAt": datetime.now().isoformat(),
        "hasBackup": True,
    }
    save_meta(new_meta)

    result = {
        "success": True,
        "meta": new_meta,
        "stats": {
            "jsonUpdated": json_updated,
            "docsUpdated": docs_updated,
            "pptxChanges": pptx_changes,
            "pptxPdfRefreshed": pptx_pdf_ok,
            "pdfA6Changes": a6_changes,
            "pdfA5Changes": a5_changes,
        },
        "cezalar": items,
    }
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"success": False, "error": str(exc)}, ensure_ascii=False))
        sys.exit(1)
