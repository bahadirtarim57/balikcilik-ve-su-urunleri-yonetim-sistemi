import json
import os
import re
import subprocess
import fitz  # PyMuPDF
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(BASE_DIR, "public", "dokumanlar")
DATA_DIR = os.path.join(BASE_DIR, "src", "data")
META_JSON = os.path.join(DOCS_DIR, "meta.json")
ARSIV_DIR = os.path.join(DOCS_DIR, "arsiv")

OUT_EL_KITABI = os.path.join(DOCS_DIR, "Sube_Islemleri_El_Kitabi.pdf")            # A6 tek sayfa sıralı (A5'ten %70.7 küçültülmüş)
OUT_A5_2 = os.path.join(DOCS_DIR, "Sube_Islemleri_Kitapcigi.pdf")                 # A5/2: A4 Yatay 2xA5 tel dikişli
OUT_A6_2 = os.path.join(DOCS_DIR, "Sube_Islemleri_Kitapcigi_A6_2.pdf")            # A6/2: A5 Yatay 2xA6 tel dikişli
OUT_PPTX = os.path.join(DOCS_DIR, "Sube_Islemleri_Sunumu.pptx")                   # PowerPoint sunum
OUT_PPTX_PDF = os.path.join(DOCS_DIR, "Sube_Islemleri_Sunumu.pdf")                # Ekranda önizleme PDF

FONT_DIR = r"C:\Windows\Fonts"


def fmt_tl(val) -> str:
    if val is None:
        return "-"
    s = str(val).strip()
    if not s or s == "-":
        return "-"
    clean = re.sub(r"[^\d]", "", s)
    if clean.isdigit() and int(clean) > 0:
        return f"{int(clean):,} TL".replace(",", ".")
    return s


def load_dynamic_context():
    """Aktif yıl, cezalar.json, 6/1 & 6/2 Tebliğler, Kanun & Yönetmelik verilerini dinamik okur."""
    meta = {"activeYear": 2027, "year": 2027, "docsYear": 2027}
    if os.path.exists(META_JSON):
        try:
            with open(META_JSON, "r", encoding="utf-8") as f:
                meta = json.load(f)
        except Exception:
            pass
    year = int(meta.get("docsYear") or meta.get("activeYear") or meta.get("year") or 2027)

    # Cezalar
    arsiv_cezalar = os.path.join(ARSIV_DIR, str(year), "cezalar.json")
    src_cezalar = arsiv_cezalar if os.path.exists(arsiv_cezalar) else os.path.join(DATA_DIR, "excel_cezalar.json")
    cezalar = []
    if os.path.exists(src_cezalar):
        with open(src_cezalar, "r", encoding="utf-8") as f:
            raw = json.load(f)
            cezalar = raw.get("TümCezalar", raw) if isinstance(raw, dict) else raw

    def find_fine(kanun_pat=None, bent_pat=None, desc_pat=None, exclude_pat=None):
        matches = []
        for c in cezalar:
            km = str(c.get("kanun_maddesi", ""))
            b = str(c.get("madde_36_bendi", ""))
            d = str(c.get("ihlal_nedeni", ""))
            if kanun_pat and not re.search(kanun_pat, km, re.I):
                continue
            if bent_pat and not re.search(bent_pat, b, re.I):
                continue
            if desc_pat and not re.search(desc_pat, d, re.I):
                continue
            if exclude_pat and re.search(exclude_pat, d, re.I):
                continue
            val = re.sub(r"[^\d]", "", str(c.get("para_cezasi_tl", "")))
            if val.isdigit() and int(val) > 0:
                matches.append(int(val))
        if not matches:
            return "-"
        mn, mx = min(matches), max(matches)
        return fmt_tl(mn) if mn == mx else f"{fmt_tl(mn)} – {fmt_tl(mx)}"

    fines = {
        "ruhsat_kisi": find_fine(r"^3$", None, r"kişi", r"amatör"),
        "ruhsat_gemi": find_fine(r"^3$", None, r"gemi", r"amatör"),
        "ruhsat_gostermeme": find_fine(r"^3", None, r"göster", r"amatör"),
        "amator": find_fine(None, None, r"amatör"),
        "yabanci": find_fine(r"^21$"),
        "yasak_av_23": find_fine(r"23/b|23/a", None, None, r"amatör"),
        "trol_24a": find_fine(r"24/a"),
        "trol_24b": find_fine(r"24/b"),
        "patlayici_19": find_fine(r"^19$"),
        "kirlilik_20": find_fine(r"^20$"),
        "yetistiricilik_13": find_fine(r"^13$"),
        "nakil_satis_25": find_fine(r"^25$"),
        "engel_28": find_fine(r"^28$"),
        "bilimsel_29": find_fine(r"^29$"),
    }

    # Tebliğ & Kanun/Yönetmelik dosyalarından boy limitleri (varsayılan + dinamik tarama)
    sizes = {
        "hamsi": "9 cm",
        "sardalya": "11 cm",
        "istavrit": "13 cm",
        "mezgit": "13 cm",
        "barbun": "13 cm",
        "lufer": "18 cm",
        "cipura": "20 cm",
        "palamut": "25 cm",
        "levrek": "25 cm",
        "kalkan": "45 cm",
        "sazan": "40 cm",
        "yayin": "90 cm",
        "turna": "40 cm",
        "sudak": "26 cm",
        "kasna": "20 cm",
        "alabalik": "25 cm",
    }

    teblig_ticari_path = os.path.join(DATA_DIR, "teblig_ticari.json")
    teblig_amator_path = os.path.join(DATA_DIR, "teblig_amator.json")
    law_path = os.path.join(DATA_DIR, "law_articles.json")
    reg_path = os.path.join(DATA_DIR, "regulation_articles.json")

    def extract_boy(txt, fish_kw, default_val):
        m = re.search(rf"{fish_kw}[^.\n]{{0,60}}?(\d{{1,2}})\s*cm", txt, re.I)
        return f"{m.group(1)} cm" if m else default_val

    for p in (teblig_ticari_path, teblig_amator_path):
        if os.path.exists(p):
            try:
                raw_t = json.load(open(p, "r", encoding="utf-8"))
                joined = " ".join(str(x.get("icerik", "")) for x in raw_t if isinstance(x, dict))
                sizes["hamsi"] = extract_boy(joined, r"Hamsi", sizes["hamsi"])
                sizes["kalkan"] = extract_boy(joined, r"Kalkan", sizes["kalkan"])
                sizes["palamut"] = extract_boy(joined, r"Palamut", sizes["palamut"])
                sizes["lufer"] = extract_boy(joined, r"Lüfer", sizes["lufer"])
            except Exception:
                pass

    law_count = len(json.load(open(law_path, "r", encoding="utf-8"))) if os.path.exists(law_path) else 0
    reg_count = len(json.load(open(reg_path, "r", encoding="utf-8"))) if os.path.exists(reg_path) else 0

    return {"year": year, "fines": fines, "sizes": sizes, "law_count": law_count, "reg_count": reg_count}


def make_css() -> str:
    return """
@page {
    size: 148mm 210mm;
    margin: 10mm 8.5mm 10mm 8.5mm;
}
* {
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
}
body {
    font-family: Arial, Helvetica, sans-serif;
    font-size: 8.1pt;
    line-height: 1.34;
    color: #1e293b;
    margin: 0;
    padding: 0;
}

.cover-page { text-align: center; padding-top: 6px; }
.cover-top {
    background-color: #0d3b66; color: #ffffff;
    padding: 15px 12px; border-radius: 6px; margin-bottom: 10px;
}
.cover-top .tc { font-size: 11.4pt; font-weight: bold; letter-spacing: 0.8px; margin-bottom: 3px; }
.cover-top .il { font-size: 10.0pt; font-weight: bold; margin-bottom: 2px; }
.cover-top .sube { font-size: 8.8pt; color: #bae6fd; }

.cover-title-box {
    border: 1.8px solid #0d3b66; background-color: #f8fafc;
    border-radius: 8px; padding: 14px 11px; margin: 10px 0;
}
.cover-badge {
    display: inline-block; background-color: #b91c1c; color: #ffffff;
    font-size: 7.5pt; font-weight: bold;
    padding: 3.5px 12px; border-radius: 12px; margin-bottom: 6px;
}
.cover-main-title { font-size: 18pt; font-weight: bold; color: #0d3b66; margin: 4px 0 6px 0; line-height: 1.18; }
.cover-sub { font-size: 8.6pt; color: #475569; margin: 0; }

.cover-law-box {
    text-align: left; background-color: #eff6ff; border-left: 3.5px solid #1d4ed8;
    padding: 7px 10px; border-radius: 4px; margin: 9px 0;
}
.cover-law-box h4 { margin: 0 0 4px 0; color: #1e3a8a; font-size: 8.2pt; }
.cover-law-box ul { margin: 0; padding-left: 14px; }
.cover-law-box li { margin-bottom: 2px; font-size: 7.6pt; color: #1e293b; }

.cover-credits {
    margin-top: 10px; padding: 7px 10px;
    background-color: #f1f5f9; border-top: 2px solid #0d3b66; border-radius: 4px;
    font-size: 7.7pt; color: #0f172a;
}
.cover-credits .cr-title { font-weight: bold; color: #b91c1c; font-size: 7.8pt; margin-bottom: 3px; }

.page-break { page-break-before: always; }

h1.chapter-title {
    background-color: #0d3b66; color: #ffffff;
    font-size: 10.0pt; font-weight: bold;
    padding: 5.5px 9px; border-radius: 5px; margin: 0 0 6px 0;
}

h2.section-title {
    color: #0d3b66; font-size: 8.8pt; font-weight: bold;
    border-bottom: 1.2px solid #cbd5e1; padding-bottom: 1.5px;
    margin: 6.5px 0 3.5px 0; page-break-after: avoid;
}

p { margin: 0 0 4px 0; }
ul, ol { margin: 1.5px 0 4.5px 0; padding-left: 14px; }
li { margin-bottom: 1.5px; }

.law-box {
    background-color: #eff6ff; border-left: 3px solid #1d4ed8;
    border-top: 1px solid #dbeafe; border-right: 1px solid #dbeafe; border-bottom: 1px solid #dbeafe;
    padding: 5.5px 8px; margin: 4px 0 6px 0;
    border-radius: 4px; page-break-inside: avoid;
}
.law-box-title { font-weight: bold; color: #1e3a8a; font-size: 7.5pt; margin-bottom: 1.5px; }
.law-box p { font-size: 7.4pt; color: #1e293b; margin: 0; }

.note-box {
    background-color: #fefce8; border-left: 3px solid #ca8a04;
    border-top: 1px solid #fef08a; border-right: 1px solid #fef08a; border-bottom: 1px solid #fef08a;
    padding: 5.5px 8px; margin: 4px 0 6px 0;
    border-radius: 4px; page-break-inside: avoid;
}
.note-box-title { font-weight: bold; color: #854d0e; font-size: 7.5pt; margin-bottom: 1.5px; }
.note-box p { font-size: 7.4pt; color: #3f3f46; margin: 0; }

.ipc-badge {
    display: inline-block;
    background-color: #fee2e2;
    color: #991b1b;
    font-weight: bold;
    font-size: 7.2pt;
    padding: 0.5px 4px;
    border-radius: 3px;
}

table.data-table {
    width: 100%; border-collapse: collapse; margin: 4px 0 5.5px 0; font-size: 7.0pt;
}
table.data-table th {
    background-color: #0d3b66; color: #ffffff; font-weight: bold;
    text-align: left; padding: 3.2px 4.5px; border: 1px solid #0d3b66;
}
table.data-table td {
    padding: 2.6px 4.5px; border: 1px solid #cbd5e1; vertical-align: top;
}
table.data-table tr:nth-child(even) td { background-color: #f8fafc; }

table.toc-table { width: 100%; border-collapse: collapse; margin-top: 3px; }
table.toc-table td { padding: 2.6px 5px; border-bottom: 1px dashed #cbd5e1; font-size: 7.5pt; }
table.toc-table tr.toc-main td { font-weight: bold; color: #0d3b66; background-color: #f1f5f9; border-bottom: 1px solid #cbd5e1; }
"""


def build_html_body(ctx: dict) -> str:
    yr = ctx["year"]
    f = ctx["fines"]
    s = ctx["sizes"]

    return f"""
<div class="cover-page">
    <div class="cover-top">
        <div class="tc">T.C. SİNOP VALİLİĞİ</div>
        <div class="il">İl Tarım ve Orman Müdürlüğü</div>
        <div class="sube">Balıkçılık ve Su Ürünleri Şube Müdürlüğü</div>
    </div>

    <div class="cover-title-box">
        <div class="cover-badge">{yr} YILI • GÖREV, FORMLAR, İPC VE MEVZUAT REHBERİ</div>
        <div class="cover-main-title">ŞUBE İŞLEMLERİ<br/>EL KİTABI</div>
        <p class="cover-sub">
            BSGM Yapısı • Ruhsatlandırma • Amatör &amp; Ticari Avcılık (6/1 &amp; 6/2)<br/>
            1380 İPC Tutarları &amp; 14 Form • Yetiştiricilik &amp; ÇED • Desteklemeler<br/>
            Barınaklar • IUU • Genel Müdürlük Kesişimleri
        </p>
    </div>

    <div class="cover-law-box">
        <h4>Dayanak Mevzuat</h4>
        <ul>
            <li><b>1380 Sayılı Su Ürünleri Kanunu</b> (7191 s. Kanun ile güncel)</li>
            <li><b>Su Ürünleri Yönetmeliği</b> &amp; <b>Su Ürünleri Yetiştiriciliği Yönetmeliği</b></li>
            <li><b>6/1 Numaralı Ticari</b> ve <b>6/2 Numaralı Amatör</b> Su Ürünleri Tebliğleri</li>
            <li><b>5326 s. Kabahatler Kanunu</b> &amp; <b>7201 s. Tebligat Kanunu</b></li>
            <li><b>Kiralama Yönetmeliği</b>, <b>Balıkçı Barınakları Yönetmeliği</b> &amp; <b>ÇED Yönetmeliği</b></li>
        </ul>
    </div>

    <div class="cover-credits">
        <div class="cr-title">HAZIRLAYAN VE DERLEYEN</div>
        <div><b>Balıkçılık ve Su Ürünleri Şube Müdürü</b> – Ümit YILDIRIM</div>
        <div><b>Su Ürünleri Mühendisi</b> – Bahadır ŞENOĞLU</div>
    </div>
</div>

<!-- İÇİNDEKİLER (TEK SAYFA) -->
<div class="page-break">
    <h1 class="chapter-title">İÇİNDEKİLER</h1>
    <table class="toc-table">
        <tr class="toc-main"><td>BÖLÜM 1 — BSGM TEŞKİLAT YAPISI VE BAKANLIK KESİŞİMLERİ</td></tr>
        <tr><td>1.1. BSGM 5 Daire Başkanlığı • 1.2. GKGM, TRGM, DKMP, TAGEM, SYGM/DSİ Kesişim Matrisi</td></tr>

        <tr class="toc-main"><td>BÖLÜM 2 — RUHSATLANDIRMA İŞLEMLERİ (SUBİS) &amp; İPC</td></tr>
        <tr><td>2.1. Gerçek Kişi Ruhsatı • 2.2. Balıkçı Gemisi • 2.3. Amatör Belge • 2.4. Özel/Uluslararası İzinler</td></tr>

        <tr class="toc-main"><td>BÖLÜM 3 — DENİZLERDE VE İÇSULARDA AMATÖR AVCILIK (6/2 TEBLİĞ)</td></tr>
        <tr><td>3.1. Denizlerde Olta, İğne, Çapari, Serpme, Zıpkın &amp; Boylar • 3.2. İçsularda Kurallar &amp; Sinop Yasakları</td></tr>

        <tr class="toc-main"><td>BÖLÜM 4 — DENİZLERDE VE İÇSULARDA TİCARİ AVCILIK (6/1 TEBLİĞ)</td></tr>
        <tr><td>4.1. Karadeniz/Sinop Genel Yasaklar, Kalkan, Algarna, BAGİS • 4.2. İçsularda Ticari Avcılık Şartları</td></tr>

        <tr class="toc-main"><td>BÖLÜM 5 — AVCILIK DENETİMİ VE {yr} YILI 1380 İPC TARİFESİ</td></tr>
        <tr><td>5.1. 6 Adımlı Evrak &amp; Tahsilat Akışı • 5.2. El Koyma &amp; Tasfiye • 5.3. {yr} İPC Tutarları Tablosu</td></tr>

        <tr class="toc-main"><td>BÖLÜM 6 — SU ÜRÜNLERİ YETİŞTİRİCİLİĞİ, ÇED VE TEKNİK ELEMAN</td></tr>
        <tr><td>6.1. Yeni Tesis Kurulumu &amp; ÇED Eşikleri • 6.2. Teknik Eleman, Canlı Materyal İthalatı &amp; Sağlık</td></tr>

        <tr class="toc-main"><td>BÖLÜM 7 — DESTEKLEMELER, ÖTV'SİZ YAKIT VE KREDİLER</td></tr>
        <tr><td>7.1. Küçük Ölçekli Balıkçılık &amp; Kadın Balıkçı • 7.2. Yetiştiricilik Destekleri • 7.3. ÖTV'siz Yakıt &amp; Kredi</td></tr>

        <tr class="toc-main"><td>BÖLÜM 8 — KAYNAK YÖNETİMİ, İMAR/HES GÖRÜŞÜ VE ACİL MÜDAHALE</td></tr>
        <tr><td>8.1. Avlak Kiralama &amp; Stok Tespiti • 8.2. Balıklandırma &amp; İmar/HES • 8.3. Toplu Balık Ölümleri</td></tr>

        <tr class="toc-main"><td>BÖLÜM 9 — BARINAKLAR, STOK SAYIMI, IUU, CITES VE BİLİMSEL İZİNLER</td></tr>
        <tr><td>9.1. Barınaklar &amp; Karaya Çıkış • 9.2. Soğuk Hava Stok Sayımı • 9.3. IUU, CITES, Hayalet Ağ, Bilimsel İzinler</td></tr>

        <tr class="toc-main"><td>BÖLÜM 10 — RESMİ FORMLAR, TUTANAKLAR VE EKLERİ REHBERİ (14 FORM)</td></tr>
        <tr><td>Denetim, Tespit/Zapt, El Koyma, İPC, Tebligat, Tasfiye, Ruhsat, Nakil, Stok, Barınak &amp; Numune Formları</td></tr>

        <tr class="toc-main"><td>BÖLÜM 11 — DÖNER SERMAYE, KOORDİNASYON VE YILLIK ŞUBE TAKVİMİ</td></tr>
        <tr><td>11.1. Döner Sermaye, SUBİS &amp; CİMER/EBYS • 11.2. Dış Kurumlar • 11.3. Ay Ay Yıllık İş Takvimi</td></tr>
    </table>
</div>

<!-- BÖLÜM 1 (TEK SAYFA) -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 1 — BSGM TEŞKİLAT YAPISI VE BAKANLIK KESİŞİMLERİ</h1>

    <h2 class="section-title">1.1. BSGM 5 Daire Başkanlığı (Merkez – Taşra Yazışma Rehberi)</h2>
    <table class="data-table">
        <thead><tr><th style="width:34%;">BSGM Daire Başkanlığı</th><th style="width:66%;">Taşra (Şube) İle Ortak İş Konuları</th></tr></thead>
        <tbody>
            <tr><td><b>1. Avcılık ve Kontrol Dairesi</b></td><td>6/1 &amp; 6/2 Tebliğler, kota, denetim, IUU Av Sertifikası, karaya çıkış, bilimsel izinler (m. 29), uluslararası sularda avcılık</td></tr>
            <tr><td><b>2. Yetiştiricilik Dairesi</b></td><td>Ön izin, proje onayı, kiralama, canlı materyal (yumurta/yavru/damızlık) ithalatı, desteklemeler, teknik eleman istihdamı</td></tr>
            <tr><td><b>3. Kaynak Yönetimi ve Yapılar</b></td><td>Balıkçı filosu yönetimi, gemi/kişi ruhsat &amp; tahsis, içsu balıklandırma, balıkçı barınakları kiralama ve denetimi</td></tr>
            <tr><td><b>4. İstatistik ve Bilgi Sistemleri</b></td><td>SUBİS, SÜBS, e-Seyir, BAGİS, e-Devlet entegrasyonu, yıllık avcılık ve yetiştiricilik üretim istatistikleri</td></tr>
            <tr><td><b>5. İdari İşler ve Koordinasyon</b></td><td>Bütçe, denetim teknesi/araç lojistiği, personel eğitimi ve kurum içi/dışı koordinasyon</td></tr>
        </tbody>
    </table>

    <h2 class="section-title">1.2. Bakanlığın Diğer Genel Müdürlükleri ile Görev Kesişim Matrisi</h2>
    <table class="data-table">
        <thead><tr><th style="width:24%;">Genel Müdürlük</th><th style="width:76%;">Balıkçılık ve Su Ürünleri Şubesi ile Kesişen İş ve İşlemler</th></tr></thead>
        <tbody>
            <tr><td><b>GKGM</b><br/>(Gıda ve Kontrol)</td><td>İşleme/satış hijyeni (5996 SK), su ürünleri yem denetimi, balık hastalıkları, <b>Ulusal Kalıntı İzleme (NKİP)</b>, canlı materyal karantina ve <b>ihracat sağlık sertifikası</b>.</td></tr>
            <tr><td><b>TRGM</b><br/>(Tarım Reformu)</td><td>Su ürünleri kooperatifleri &amp; üretici birlikleri mevzuatı, ulusal tarımsal desteklemeler, <b>KKYDP / IPARD</b> hibe projeleri, sulama göletleri.</td></tr>
            <tr><td><b>DKMP</b><br/>(Doğa Koruma)</td><td>Milli park, tabiat parkı ve <b>sulak alan</b> koruma statüleri (ör. <b>Sinop Sarıkum Gölü</b>), endemik ve koruma altındaki tür izinleri, yaban hayatı.</td></tr>
            <tr><td><b>TAGEM</b><br/>(Araştırmalar)</td><td>Su Ürünleri Araştırma Enstitüleri (Trabzon <b>SUMAE</b>, Eğirdir <b>SAREM</b>) ile ortak stok tespiti, balıklandırma ve bilimsel raporlar.</td></tr>
            <tr><td><b>SYGM / DSİ</b><br/>(Su Yönetimi)</td><td>Havza koruma planları, içsu/baraj su tahsisi, gölet avlak sahası kiralama uygunluk görüşleri ve su kalitesi izleme.</td></tr>
        </tbody>
    </table>
</div>

<!-- BÖLÜM 2 (TEK SAYFA) -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 2 — RUHSATLANDIRMA İŞLEMLERİ (SUBİS)</h1>
    <h2 class="section-title">2.1. Gerçek Kişiler İçin Su Ürünleri Ruhsat Tezkeresi</h2>
    <ul>
        <li><b>Kimler Alabilir?</b> T.C. vatandaşı, 18 yaş+ (18 yaş altı noter onaylı veli muvafakati), ticari faaliyete yasal engeli olmayan kişiler. Yabancılar Türk sularında ticari avcılık yapamaz (<b>m. 21</b> <span class="ipc-badge">{f['yabanci']}</span>).</li>
        <li><b>Belgeler &amp; İşlem:</b> Dilekçe, kimlik (MERNİS), 2 fotoğraf, Döner Sermaye dekontu. SUBİS'ten kayıt açılır, onay sonrası imza karşılığı teslim edilir (<b>5 yıl</b> geçerlidir).</li>
        <li><b>Ruhsatsız / Göstermeme:</b> Ruhsatsız ticari avlanan kişiye <span class="ipc-badge">{f['ruhsat_kisi']}</span>, ruhsatı göstermeyene <span class="ipc-badge">{f['ruhsat_gostermeme']}</span> uygulanır.</li>
    </ul>

    <h2 class="section-title">2.2. Balıkçı Gemisi Ruhsat Tezkeresi (Deniz &amp; İçsu)</h2>
    <ul>
        <li><b>Yeni Ruhsat Kapalıdır:</b> Denizlerde filo kapasitesini korumak için yeni gemi ruhsatı verilmez (Bakanlık yedek hak hariç). Ruhsatsız gemi avcılığı: <span class="ipc-badge">{f['ruhsat_gemi']}</span>.</li>
        <li><b>Devir / Satış:</b> Yeni malik adına Bağlama Kütüğü Ruhsatnamesi, noter satış senedi, vergi yazısı, eski ruhsat aslı ve döner sermaye dekontu ile SUBİS'te devir yapılır.</li>
        <li><b>Vize &amp; BAGİS:</b> Gemi ruhsatları <b>2 yılda bir</b> vize edilir (vizesiz gemi <b>iptal riski</b> taşır). <b>12 m+</b> tüm gemilerde <b>BAGİS</b> zorunludur (<b>6/1 m. 46</b>).</li>
        <li><b>Boy/Motor Tadilatı &amp; İçsu:</b> Liman Başkanlığı ölçümü + BSGM limit teyidi şarttır. İçsuda kiralama sözleşmesi veya kooperatif tahsis belgesi aranır.</li>
    </ul>

    <h2 class="section-title">2.3. Amatör Belge &amp; 2.4. Özel / Uluslararası Avcılık İzinleri</h2>
    <ul>
        <li><b>Amatör / Misafir Belge:</b> T.C. vatandaşına isteğe bağlı <b>5 yıl</b>, yabancıya pasaport/ikametle <b>2 yıl</b> geçerli.</li>
        <li><b>Özel &amp; Uluslararası İzinler:</b> Gırgır, trol, algarna, kum midyesi, orkinos/kılıç için SUBİS'ten sezonluk <b>İzin Belgesi</b>; açık deniz/yabancı sular için BSGM izni düzenlenir.</li>
        <li><b>Nakil / Menşe Belgesi:</b> Karaya çıkış noktaları veya tesislerden sevk edilen 50 kg üzeri (veya zorunlu) ürünlerde düzenlenir.</li>
    </ul>
</div>

<!-- BÖLÜM 3 (TEK SAYFA) -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 3 — DENİZLERDE VE İÇSULARDA AMATÖR AVCILIK (6/2 TEBLİĞ)</h1>

    <h2 class="section-title">3.1. Denizlerde Amatör Avcılık Kuralları (6/2 Tebliğ m. 16)</h2>
    <ul>
        <li><b>Olta &amp; İğne:</b> Her oltada en fazla <b>6 iğne</b> olmak üzere en fazla <b>4 olta takımı</b> + en fazla <b>15 iğneli 1 adet çapari</b>. <b>Serpme:</b> Max 3 m yükseklik, min. 28 mm göz açıklığı.</li>
        <li><b>Günlük Limit &amp; Yasaklar:</b> Kişi başı toplam <b>5 kg</b> (tek balık 5 kg'ı aşarsa 1 adet). <b>Zıpkın:</b> Yalnızca tüpsüz serbest dalış; gece/ışık ve liman/plaj içi yasaktır. Amatör ürün <b>satılamaz</b>! <span class="ipc-badge">İPC: {f['amator']}</span></li>
    </ul>

    <table class="data-table">
        <thead><tr><th style="width:30%;">Deniz Türü</th><th style="width:20%;">Asgari Boy</th><th style="width:20%;">Günlük Limit</th><th style="width:30%;">Özel Not</th></tr></thead>
        <tbody>
            <tr><td><b>Hamsi / Sardalya</b></td><td>{s['hamsi']} / {s['sardalya']}</td><td>5 kg</td><td>Boy altı yasak</td></tr>
            <tr><td><b>İstavrit / Mezgit / Barbun</b></td><td>{s['istavrit']}</td><td>5 kg</td><td>Boy altı yasak</td></tr>
            <tr><td><b>Lüfer / Levrek / Çipura</b></td><td>{s['lufer']} / {s['levrek']} / {s['cipura']}</td><td>5 kg</td><td>Doğal stok koruması</td></tr>
            <tr><td><b>Palamut / Kalkan</b></td><td>{s['palamut']} / {s['kalkan']}</td><td>5 kg / <b>1 adet</b></td><td>Kalkan: <b>15 Nis–15 Haz yasak</b></td></tr>
            <tr><td><b>Mersin, Orfoz, Lahoz, Fok</b></td><td colspan="3"><b>Avlanması ve alıkonulması YIL BOYU YASAK koruma türleri!</b></td></tr>
        </tbody>
    </table>

    <h2 class="section-title">3.2. İçsularda Amatör Avcılık &amp; Sinop Yasak Dönemleri (6/2 m. 13)</h2>
    <ul>
        <li><b>Olta &amp; İğne:</b> En fazla <b>4 olta / 3 iğne</b>; <b>Alabalıkta en fazla 2 olta / 2 iğne</b> (akarsuda sadece <b>yapay yem</b>). Tırıvırı/ağ/zıpkın/küspe yasaktır!</li>
    </ul>

    <table class="data-table">
        <thead><tr><th style="width:26%;">İçsu Türü</th><th style="width:18%;">Asgari Boy</th><th style="width:20%;">Günlük Limit</th><th style="width:36%;">Sinop İli Yasak Dönemi (6/2)</th></tr></thead>
        <tbody>
            <tr><td><b>Sazan / Yayın</b></td><td>{s['sazan']} / {s['yayin']}</td><td>5 ad. / 1 ad.</td><td><b>1 Nisan – 30 Haziran</b></td></tr>
            <tr><td><b>Tatlısu Kefali (Kasna)</b></td><td>{s['kasna']}</td><td>5 kg</td><td><b>1 Nisan – 30 Haziran</b></td></tr>
            <tr><td><b>Turna / Sudak</b></td><td>{s['turna']} / {s['sudak']}</td><td>5 ad. / 10 ad.</td><td>Turna: <b>15 Ara–31 Mar</b> • Sudak: <b>15 Mar–30 Nis</b></td></tr>
            <tr><td><b>Doğal / Gökkuşağı Alabalık</b></td><td>{s['alabalik']} / Yok</td><td>3 ad. / 10 ad.</td><td>Doğal: <b>1 Eki–28 Şub</b> • Gökkuşağı: Serbest</td></tr>
        </tbody>
    </table>
</div>

<!-- BÖLÜM 4 (TEK SAYFA) -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 4 — DENİZLERDE VE İÇSULARDA TİCARİ AVCILIK (6/1 TEBLİĞ)</h1>

    <h2 class="section-title">4.1. Denizlerde Ticari Avcılık ve Karadeniz / Sinop Kuralları</h2>
    <ul>
        <li><b>Genel Av Yasağı (Gırgır &amp; Dip Trolü):</b> Karadeniz'de <b>15 Nisan – 31 Ağustos</b> arası yasaktır (1 Eylül'de açılır).</li>
        <li><b>Derinlik &amp; Kıyı Mesafesi:</b> Gırgır <b>24 metreden sığ sularda</b> atılamaz; dip trolü kıyıdan <b>3 mil</b> içinde ve Sinop özel yasak sahalarında (<b>6/1 m. 7 &amp; m. 9</b>) tamamen yasaktır.</li>
        <li><b>Kalkan &amp; Algarna:</b> Kalkan <b>15 Nisan – 15 Haziran</b> yasak (min. 400 mm ağ, {s['kalkan']}). Algarna (deniz salyangozu) <b>1 Mayıs – 31 Ağustos</b> yasak (500 m &amp; gece yasak).</li>
        <li><b>Işık, Kota &amp; BAGİS:</b> Karadeniz'de ışıkla av yasaktır. Hamsi kotası, 12 m+ gemilerde aktif BAGİS ve günlük e-Seyir Defteri zorunludur.</li>
    </ul>

    <table class="data-table">
        <thead><tr><th style="width:32%;">Karadeniz Ticari Tür</th><th style="width:18%;">Asgari Boy</th><th style="width:50%;">Kritik Tebliğ Kuralı (6/1)</th></tr></thead>
        <tbody>
            <tr><td><b>Hamsi</b></td><td>{s['hamsi']}</td><td>Kota + boy altı oran kontrolü (%15 tolerans)</td></tr>
            <tr><td><b>İstavrit / Mezgit / Barbun / Tekir</b></td><td>{s['istavrit']}</td><td>Trol/uzatma göz açıklığı ve boy denetimi</td></tr>
            <tr><td><b>Lüfer / Palamut</b></td><td>{s['lufer']} / {s['palamut']}</td><td>Palamut 15 Nis–14 Ağu yasak (15 Ağu çapari)</td></tr>
            <tr><td><b>Kalkan / Pisi</b></td><td>{s['kalkan']} / 20 cm</td><td>Kalkan 15 Nis–15 Haz yasak, min. 400 mm ağ</td></tr>
            <tr><td><b>Kefal (Has / Altınbaş / Rus)</b></td><td>30 / 20 / 20 cm</td><td>Türe göre boy kontrolü</td></tr>
        </tbody>
    </table>

    <h2 class="section-title">4.2. İçsularda Ticari Avcılık Şartları (6/1 Tebliğ m. 35–44)</h2>
    <ul>
        <li><b>Kiralama &amp; Zaman Yasağı:</b> Yalnızca kiralanmış avlaklarda ruhsatlı balıkçılarca yapılır. Sinop'ta sazangiller <b>1 Nisan – 30 Haziran</b> yasaktır (m. 37/1-c).</li>
        <li><b>Misina Ağ Yasağı &amp; Kerevit:</b> İçsularda <b>monofilament (misina) ağ</b> yasaktır. Kerevit <b>1 Kas – 30 Haz</b> yasak (10 cm).</li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat &amp; {yr} İPC — Kanun m. 23 (m. 36/h) &amp; m. 24 (m. 36/i)</div>
        <p>Yer/zaman/boy/araç ihlalinde <span class="ipc-badge">{f['yasak_av_23']}</span> (12–22 m <b>x2</b>, &gt;22 m/gırgır <b>x3</b>); yasak dip trolünde <span class="ipc-badge">{f['trol_24a']}</span> uygulanır.</p>
    </div>
</div>

<!-- BÖLÜM 5 (TEK SAYFA) -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 5 — AVCILIK DENETİMİ VE {yr} YILI 1380 İPC TARİFESİ</h1>

    <h2 class="section-title">5.1. 6 Adımlı Evrak &amp; Tahsilat Akışı ve 5.2. El Koyma / Tasfiye</h2>
    <ol>
        <li><b>Tespit / Zapt Tutanağı:</b> Koordinat, tarih/saat, kimlik, gemi no, tür, boy, miktar ve <b>Kanun + Yönetmelik + Tebliğ</b> maddesi yazılır (imzalamazsa <i>"İmzadan imtina etmiştir"</i> şerhi).</li>
        <li><b>El Koyma Tutanağı &amp; İPC Kararı:</b> Ürün/vasıta ve yediemin yazılır; m. 36 bendi + gemi boy katsayısı + <b>son 2 yılda tekerrür (2 kat ceza!)</b> SUBİS'ten kontrol edilerek İl/İlçe Müdürü onayına sunulur.</li>
        <li><b>Tebligat, İtiraz &amp; %25 İndirim (7201 &amp; 5326 SK):</b> Tebliğden itibaren <b>15 gün</b> Sulh Ceza itirazı veya peşin ödemede <b>%25 indirim</b>; ödenmeyenler <b>Vergi Dairesine</b> bildirilir.</li>
        <li><b>El Konulanlar &amp; Tasfiye:</b> Canlılar <b>suya iade</b>; ölü-uygunlar <b>satış/bağış</b>; bozulmuşlar <b>imha</b>. Yasak av araçları kesinleşince komisyonca <b>imha</b>, diğerleri <b>Milli Emlakça</b> tasfiye edilir.</li>
    </ol>

    <h2 class="section-title">5.3. {yr} Yılı 1380 Sayılı Kanun İPC Tutarları Özeti</h2>
    <table class="data-table">
        <thead><tr><th style="width:17%;">Ceza Mad.</th><th style="width:13%;">Kanun</th><th style="width:42%;">İhlal Konusu</th><th style="width:28%;">{yr} İPC Tutarı</th></tr></thead>
        <tbody>
            <tr><td><b>m. 36/a-1,3</b></td><td>m. 3</td><td>Ruhsatsız kişi / Ruhsatı göstermeme</td><td><b>{f['ruhsat_kisi']}</b> / {f['ruhsat_gostermeme']}</td></tr>
            <tr><td><b>m. 36/a-2</b></td><td>m. 3</td><td>Ruhsatsız gemi ile ticari avcılık</td><td><b>{f['ruhsat_gemi']}</b></td></tr>
            <tr><td><b>m. 36/a-5</b></td><td>m. 3/7</td><td>Amatör avcılık kurallarına aykırılık (6/2)</td><td><b>{f['amator']}</b></td></tr>
            <tr><td><b>m. 36/c / e</b></td><td>m. 13</td><td>İzinsiz yetiştiricilik / Yönetmeliğe aykırılık</td><td><b>{f['yetistiricilik_13']}</b></td></tr>
            <tr><td><b>m. 36/d</b></td><td>m. 19</td><td>Patlayıcı, zehirli madde, elektrikle avcılık</td><td><b>{f['patlayici_19']}</b> + Adli</td></tr>
            <tr><td><b>m. 36/e / h</b></td><td>m. 20</td><td>Sulara zararlı/kirletici madde dökülmesi</td><td><b>{f['kirlilik_20']}</b></td></tr>
            <tr><td><b>m. 36/h</b></td><td>m. 23/a,b</td><td>Yasak yer, zaman, tür, boy, av aracı</td><td><b>{f['yasak_av_23']}</b> (x2 / x3)</td></tr>
            <tr><td><b>m. 36/i / l</b></td><td>m. 24/a,b</td><td>Yasak dip trolü (Marmara/Boğaz &amp; Deniz)</td><td><b>{f['trol_24a']}</b> / {f['trol_24b']}</td></tr>
            <tr><td><b>m. 36/j</b></td><td>m. 25</td><td>Yasak su ürünlerinin nakli, satışı, imalatı</td><td><b>{f['nakil_satis_25']}</b></td></tr>
            <tr><td><b>m. 36/l</b></td><td>m. 28</td><td>Bilgi/belge vermeme, denetimi engelleme</td><td><b>{f['engel_28']}</b></td></tr>
        </tbody>
    </table>
</div>

<!-- BÖLÜM 6 (TEK SAYFA) -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 6 — SU ÜRÜNLERİ YETİŞTİRİCİLİĞİ, ÇED VE TEKNİK ELEMAN</h1>

    <h2 class="section-title">6.1. Yeni Yetiştiricilik Tesisi Kurulumu ve ÇED Eşikleri</h2>
    <ol>
        <li><b>Ön İzin → Saha &amp; Kurum Görüşleri:</b> DSİ, Çevre Şehircilik (ÇED), Liman Başkanlığı, Kültür ve Turizm, Milli Emlak / Orman uygun görüşleri toplanır.</li>
        <li><b>ÇED Yönetmeliği Kapasite Eşikleri:</b>
            <ul>
                <li><b>30 ton/yıl altı:</b> ÇED Kapsam Dışı / Muafiyet.</li>
                <li><b>30 – 1.000 ton/yıl arası:</b> EK-2 (<i>ÇED Gerekli Değildir</i> kararı).</li>
                <li><b>1.000 ton/yıl ve üzeri:</b> EK-1 (<i>ÇED Olumlu</i> kararı zorunlu).</li>
            </ul>
        </li>
        <li><b>Kesin Proje → Kira Sözleşmesi → Yetiştiricilik Belgesi:</b> Onaylı proje ile su/kara alanı kiralanır; tesis projeye uygun kurulunca belge düzenlenip SÜBS'e işlenir.</li>
    </ol>

    <h2 class="section-title">6.2. Teknik Eleman, Canlı Materyal İthalatı, Sağlık &amp; Denetim</h2>
    <ul>
        <li><b>Teknik Eleman İstihdamı:</b> Mevzuat kapasitesi üzerindeki tesislerde yetkili teknik eleman (Su Ürünleri Müh. vb.) çalıştırılması zorunludur; sözleşme ve SGK dökümleri denetlenir.</li>
        <li><b>Canlı Materyal İthalatı &amp; Kuluçkahane:</b> Yumurta/yavru/damızlık ithalatında BSGM ön izni + GKGM karantina/sağlık sertifikası aranır; kuluçkahaneler ayrı projeye tabidir.</li>
        <li><b>Sağlık, Kira &amp; Pasif Tesis:</b> Salgın şüphesinde Hayvan Sağlığı + Enstitü ortak numune alınır; ilaç arınma süreleri (NKİP), yıllık kira ödemeleri ve pasif tesis iptalleri takip edilir.</li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat &amp; {yr} İPC — 1380 s. Kanun m. 13 &amp; Yetiştiricilik Yönetmeliği</div>
        <p>İzinsiz tesis kurma veya Yetiştiricilik Yönetmeliğine aykırılıkta kapasiteye göre <span class="ipc-badge">{f['yetistiricilik_13']}</span> İPC uygulanır ve faaliyet durdurulabilir.</p>
    </div>
</div>

<!-- BÖLÜM 7 (TEK SAYFA) -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 7 — DESTEKLEMELER, ÖTV'SİZ YAKIT VE KREDİLER</h1>

    <h2 class="section-title">7.1. Küçük Ölçekli Balıkçılık &amp; Kadın Balıkçı Ek Desteği</h2>
    <ul>
        <li><b>Kapsam:</b> Denizlerde <b>12 m altı</b> (11,99 m dahil) ve <b>içsulardaki tüm</b> aktif/vizeli balıkçı gemileri yararlanır.</li>
        <li><b>Kadın Balıkçı Ek Desteği:</b> Geminin sahibi/ortağı kadın balıkçı ise destekleme tutarı mevzuat oranında (<b>%25–35</b>) artırımlı ödenir.</li>
        <li><b>Şartlar:</b> Güncel SUBİS ruhsatı &amp; vizesi, başvuru dilekçesi ve <b>Balıkçı Anketi</b> doldurulması zorunludur. İcmal-1 askısı sonrası ödeme listesi BSGM'ye gönderilir.</li>
    </ul>

    <h2 class="section-title">7.2. Yetiştiricilik Desteklemeleri &amp; 7.3. ÖTV'siz Yakıt / Krediler</h2>
    <ul>
        <li><b>Yetiştiricilik Destekleri:</b> e-Fatura/müstahsil, sevk irsaliyesi, SÜBS hasat kayıtları ve <b>yerinde hasat tespit tutanağı</b> ile İcmal-1/2/3 süreçleri yürütülür.</li>
        <li><b>ÖTV'siz Yakıt:</b> Balıkçı gemilerinin ÖTV'siz akaryakıt alabilmesi için SUBİS'te aktif ruhsat/vize teyidi ve Liman Başkanlığı koordinasyonu sağlanır.</li>
        <li><b>Ziraat Bankası Sübvansiyonlu Kredi / IPARD / KKYDP:</b> Yatırım/işletme kredisi veya hibe başvurularında şube teknik personelince <b>uygunluk / keşif ve proje inceleme raporu</b> düzenlenir.</li>
    </ul>
</div>

<!-- BÖLÜM 8 (TEK SAYFA) -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 8 — KAYNAK YÖNETİMİ, İMAR/HES GÖRÜŞÜ VE ACİL MÜDAHALE</h1>

    <h2 class="section-title">8.1. Avlak Kiralama, Stok Tespiti &amp; 8.2. Balıklandırma / İmar-HES Görüşü</h2>
    <ul>
        <li><b>Avlak Kiralama &amp; Stok Tespiti (Kanun m. 4):</b> Göl/baraj/akarsuların avcılık hakkı öncelikle bölge su ürünleri kooperatiflerine pazarlık usulüyle, yoksa ihale ile kiralanır; TAGEM/SUMAE koordinasyonunda stok tespitiyle yıllık kota ve kira belirlenir.</li>
        <li><b>Balıklandırma:</b> Tahsis edilen yavrular su sıcaklığı adaptasyonuyla salınır; koordinat ve adetle <b>Balıklandırma Tutanağı</b> tutulup SUBİS'e işlenir.</li>
        <li><b>İmar Planı, Kıyı Yapıları ve HES / Baraj Projelerinde Kurum Görüşü:</b> İlde yapılacak marina, kıyı dolgusu, taş ocağı, HES, regülatör veya imar planlarında su ürünleri stokları, balık geçidi ve istihsal sahalarına etkisi incelenerek resmi <b>Teknik Kurum Görüşü</b> hazırlanır.</li>
    </ul>

    <h2 class="section-title">8.3. Toplu Balık Ölümleri ve Su Kirliliğinde Acil Müdahale</h2>
    <ol>
        <li><b>Aynı Gün İntikal:</b> Kirlilik dalgası hızla uzaklaşır; gecikmeden olay yerine gidilir, deşarj, su rengi/kokusu fotoğraflanır.</li>
        <li><b>Sahada Anlık Ölçüm:</b> Çözünmüş Oksijen (mg/L), Sıcaklık (°C), pH ve İletkenlik ölçülüp tutanağa yazılır.</li>
        <li><b>Su &amp; Balık Numunesi:</b> Memba (üst), deşarj ve mansap (alt) su numuneleri + <b>yeni ölmüş/can çekişen</b> (kokuşmamış) balıklar soğuk zincirle <b>Veteriner Kontrol Enstitüsü / Laboratuvara</b> gönderilir.</li>
        <li><b>Bildirim &amp; Yaptırım:</b> Çevre İl Müd., DSİ ve gerekirse Savcılığa bildirilir; failde <b>Kanun m. 20</b> <span class="ipc-badge">{f['kirlilik_20']}</span> uygulanır.</li>
    </ol>
</div>

<!-- BÖLÜM 9 (TEK SAYFA) -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 9 — BARINAKLAR, STOK SAYIMI, IUU, CITES VE BİLİMSEL İZİNLER</h1>

    <h2 class="section-title">9.1. Balıkçı Barınakları ve Karaya Çıkış Noktaları</h2>
    <ul>
        <li>Barınak kiralamalarında öncelik bölge balıkçı kooperatiflerindedir; yılda en az 2 kez amaç dışı kullanım (yat işgali), hijyen/buzhane, atık ve güvenlik kontrolü yapılıp <b>Barınak Denetim Formu</b> düzenlenir.</li>
        <li>Ticari ürünler yalnızca ilan edilmiş <b>Karaya Çıkış Noktalarından</b> çıkarılır; satış yerlerinde asgari boy ve belge denetimi yapılır.</li>
    </ul>

    <h2 class="section-title">9.2. Soğuk Hava Deposu Stok Sayımı &amp; 9.3. IUU, CITES, Hayalet Ağ, Bilimsel İzin</h2>
    <ul>
        <li><b>Soğuk Hava Stok Sayımı:</b> <b>15 Nisan</b> yasağı öncesi soğuk hava depolarındaki balıklar yerinde tartılıp <b>Stok Tespit Tutanağı</b> düzenlenir (belgesiz yasak dönem satışına <b>m. 25</b> <span class="ipc-badge">{f['nakil_satis_25']}</span>).</li>
        <li><b>Av Sertifikası (IUU):</b> İhracat öncesi SUBİS, e-Seyir ve karaya çıkış kayıtları doğrulanarak yasal avcılık sertifikası onaylanır.</li>
        <li><b>CITES &amp; Hayalet Ağ:</b> Mersin havyarı/sülük CITES kontrolü; deniz/içsularda terkedilmiş hayalet ağ temizliği ve istilacı tür bildirimleri yürütülür.</li>
        <li><b>Bilimsel Amaçlı Avcılık İzinleri (Kanun m. 29):</b> Üniversite/Enstitü numune izinleri takip edilir; izin şartına uymayana <span class="ipc-badge">{f['bilimsel_29']}</span> uygulanır.</li>
    </ul>
</div>

<!-- BÖLÜM 10 (TEK SAYFA) -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 10 — RESMİ FORMLAR, TUTANAKLAR VE EKLERİ REHBERİ</h1>
    <p>Şube personelinin düzenlediği <b>14 temel resmi form ve tutanak</b> (1–6 arası formlar doğrudan <b>BSÜSY</b> üzerinden yazdırılabilir):</p>

    <table class="data-table">
        <thead><tr><th style="width:31%;">Resmi Form / Tutanak</th><th style="width:41%;">Ne Zaman Düzenlenir?</th><th style="width:28%;">Zorunlu Ekler / Kayıt</th></tr></thead>
        <tbody>
            <tr><td><b>1. Su Ürünleri Denetim Formu</b></td><td>Her rutin/ihbar deniz, içsu, barınak, nakil ve satış denetiminde</td><td>Görevli imzaları, koordinat, SUBİS</td></tr>
            <tr><td><b>2. Tespit / Zapt Tutanağı</b></td><td>1380 SK, Yönetmelik veya 6/1–6/2 Tebliğ ihlali tespitinde</td><td>Kimlik/gemi no, boy, fotoğraf, 2 imza</td></tr>
            <tr><td><b>3. El Koyma / Yediemin Tutanağı</b></td><td>Yasak su ürününe veya av aracına (ağ, zıpkın, elektroşok) el konduğunda</td><td>Cins, adet, göz açıklığı, yediemin</td></tr>
            <tr><td><b>4. İdari Para Cezası (İPC) Kararı</b></td><td>Tespit edilen her 1380 m. 36 kabahatinde (tekerrür kontrollü)</td><td>Tespit tutanağı + Müdür onayı</td></tr>
            <tr><td><b>5. Tebliğ–Tebellüğ / 7201 Mazbata</b></td><td>İPC Kararının faile bildirilmesinde (15 gün itiraz / %25 indirim başlar)</td><td>İmzalı tebliğ veya PTT/e-Tebligat</td></tr>
            <tr><td><b>6. Mülkiyetin Kamuya Geçirilmesi &amp; Tasfiye/İmha/İade Tutanağı</b></td><td>Canlı iade, ölü ürün satış/bağış/imhası ve av aracı tasfiyesinde</td><td>El koyma tutanağı, veteriner, komisyon</td></tr>
            <tr><td><b>7. C. Savcılığı Suç Duyurusu</b></td><td>Patlayıcı/elektrik (m. 19), ağır kirlilik (m. 20), mukavemet/sahtecilik</td><td>Tutanaklar, analiz raporu, kolluk</td></tr>
            <tr><td><b>8. Ruhsat &amp; Vize Başvuru Formları</b></td><td>Gerçek kişi, balıkçı gemisi (devir/vize/tadilat) ve amatör belgelerde</td><td>Kimlik, Bağlama Kütüğü, Döner Serm.</td></tr>
            <tr><td><b>9. Nakil / Menşe Belgesi</b></td><td>Karaya çıkış veya tesisten 50 kg+ (veya zorunlu) ürün sevkinde</td><td>SUBİS kaydı, fatura/irsaliye, plaka</td></tr>
            <tr><td><b>10. Soğuk Hava Stok Tespit Tutanağı</b></td><td>15 Nisan genel av yasağı öncesi depo balık stoklarının sayımında</td><td>Tür/kg tartım listesi, işletme imzası</td></tr>
            <tr><td><b>11. Yetiştiricilik Saha, Denetim &amp; Hasat</b></td><td>Ön izin keşfi, yılda 2 tesis denetimi ve destekleme hasat tespitinde</td><td>Koordinat, ÇED, teknik eleman SGK</td></tr>
            <tr><td><b>12. Balıkçı Barınağı Denetim Formu</b></td><td>Yılda en az 2 kez barınak kiralama, hijyen ve güvenlik denetiminde</td><td>Fotoğraf, eksiklik ihtarı, imza</td></tr>
            <tr><td><b>13. Balık Ölümü &amp; Numune Tutanağı</b></td><td>Toplu balık ölümü ve kirlilik ihbarlarında su/balık numunesi alımında</td><td>O2/pH/sıcaklık, mühür no, Enstitü</td></tr>
            <tr><td><b>14. Balıklandırma &amp; IUU Formları</b></td><td>Yavru balık salımı ve ihracat IUU Av Sertifikası doğrulamasında</td><td>Koordinat/adet tutanağı, e-Seyir</td></tr>
        </tbody>
    </table>
</div>

<!-- BÖLÜM 11 (TEK SAYFA) -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 11 — DÖNER SERMAYE, KOORDİNASYON VE YILLIK TAKVİM</h1>

    <h2 class="section-title">11.1. Döner Sermaye, SUBİS, İstatistik &amp; 11.2. Dış Kurumlar</h2>
    <ul>
        <li><b>Döner Sermaye &amp; Yazışmalar:</b> Ruhsat, vize, amatör belge ve proje onaylarında güncel birim fiyat tarifesi uygulanır; SUBİS/SÜBS, TÜİK istatistikleri ve CİMER/EBYS (süresinde yanıt) yürütülür.</li>
        <li><b>Dış Kurum Koordinasyonu:</b> Sahil Güvenlik/Jandarma (denetim), Liman Bşk. (gemi/yakıt), DSİ/Milli Emlak (kira), Çevre İl Müd. (ÇED/kirlilik), Vergi Dairesi (İPC tahsilatı), Belediye Zabıtası (hal/tezgah).</li>
    </ul>

    <h2 class="section-title">11.3. Ay Ay Yıllık Şube İş Takvimi (Sinop / Karadeniz)</h2>
    <table class="data-table">
        <thead><tr><th style="width:24%;">Dönem</th><th style="width:76%;">Öne Çıkan Şube İşlemleri</th></tr></thead>
        <tbody>
            <tr><td><b>Ocak – Şubat</b></td><td>Yeni yıl İPC (YDO) güncellemesi, yıllık istatistik/brifing, tesis denetimleri</td></tr>
            <tr><td><b>Mart – Nisan</b></td><td><b>1 Nisan</b> Sinop içsu sazan/yayın yasağı • <b>15 Nisan</b> gırgır/trol/kalkan yasağı &amp; <b>soğuk hava stok sayımı</b></td></tr>
            <tr><td><b>Mayıs – Haziran</b></td><td><b>1 Mayıs</b> algarna yasağı • İçsu/barınak denetimleri • <b>15 Haz</b> kalkan, <b>30 Haz</b> içsu yasağı biter</td></tr>
            <tr><td><b>Temmuz – Ağustos</b></td><td>Balıklandırma (yavru salımı) • <b>15 Ağustos</b> palamut çapari • Sezon öncesi gemi vize/izin yoğunluğu</td></tr>
            <tr><td><b>Eylül – Ekim</b></td><td><b>1 Eylül</b> deniz av sezonu açılır • Karaya çıkış/boy/BAGİS/e-Seyir yoğun denetimleri • <b>1 Eki</b> doğal alabalık yasağı</td></tr>
            <tr><td><b>Kasım – Aralık</b></td><td>Küçük ölçekli balıkçılık &amp; yetiştiricilik destekleme icmalleri • Yıl sonu kira/tahsilat/SUBİS kapanışı</td></tr>
        </tbody>
    </table>

    <div class="note-box">
        <div class="note-box-title">Otomatik Güncelleme Notu</div>
        <p>Bu el kitabındaki <b>{yr} yılı İPC tutarları</b> ve <b>asgari boy limitleri</b> sistemdeki güncel cezalar ve Tebliğ verilerinden otomatik çekilmektedir; YDO veya mevzuat güncellendiğinde kitapçık ve sunum da otomatik yenilenir.</p>
    </div>
</div>
"""


def render_html_via_chrome(html_str: str, css_str: str, out_raw_pdf: str):
    chrome_candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    browser = next((p for p in chrome_candidates if os.path.exists(p)), None)
    if not browser:
        raise RuntimeError("Chrome or Edge executable not found for PDF rendering.")

    html_path = out_raw_pdf + ".html"
    full_html = (
        "<!DOCTYPE html><html lang='tr'><head><meta charset='utf-8'>"
        f"<style>{css_str}</style></head><body>{html_str}</body></html>"
    )
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(full_html)

    file_url = "file:///" + os.path.abspath(html_path).replace("\\", "/")
    cmd = [
        browser, "--headless=new", "--disable-gpu", "--no-sandbox",
        "--no-pdf-header-footer", f"--print-to-pdf={os.path.abspath(out_raw_pdf)}", file_url,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
    try:
        os.remove(html_path)
    except OSError:
        pass


def build_a5_single_pdf(html_body: str, out_path: str, title_meta: str):
    """A5 tek sayfa sıralı PDF üretir (tüm bölümler 1 sayfaya sığdırılmış + tel dikiş için 4'ün katı)."""
    os.makedirs(DOCS_DIR, exist_ok=True)
    raw_pdf = out_path + ".raw.pdf"
    render_html_via_chrome(html_body, make_css(), raw_pdf)

    width_pt, height_pt = 420.94, 595.28
    doc = fitz.open(raw_pdf)

    # Tel dikiş için toplam sayfa sayısını (içerik + 1 arka kapak) 4'ün katına tamamla
    rem = (len(doc) + 1) % 4
    if rem != 0:
        needed = 4 - rem
        for _ in range(needed):
            note_pg = doc.new_page(width=width_pt, height=height_pt)
            note_pg.insert_font(fontname="arb", fontfile=os.path.join(FONT_DIR, "arialbd.ttf"))
            note_pg.insert_textbox(
                fitz.Rect(21, 33, width_pt - 21, 53), "NOTLAR",
                fontname="arb", fontsize=10, color=(13 / 255, 59 / 255, 102 / 255), align=0,
            )
            y_line = 59
            while y_line < height_pt - 35:
                note_pg.draw_line(fitz.Point(21, y_line), fitz.Point(width_pt - 21, y_line), color=(0.82, 0.86, 0.90), width=0.5)
                y_line += 22

    # Tertemiz Arka Kapak / Künye
    back = doc.new_page(width=width_pt, height=height_pt)
    back.insert_font(fontname="ar", fontfile=os.path.join(FONT_DIR, "arial.ttf"))
    back.insert_font(fontname="arb", fontfile=os.path.join(FONT_DIR, "arialbd.ttf"))
    N_COL = (13 / 255, 59 / 255, 102 / 255)
    D_COL = (15 / 255, 23 / 255, 42 / 255)
    M_COL = (71 / 255, 85 / 255, 105 / 255)
    L_BG = (248 / 255, 250 / 255, 252 / 255)
    W_COL = (1, 1, 1)

    bx, by1, by2 = 22, round(height_pt * 0.22), round(height_pt * 0.78)
    back.draw_rect(fitz.Rect(bx, by1, width_pt - bx, by2), fill=L_BG, color=N_COL, width=1.6)
    back.insert_textbox(fitz.Rect(bx + 10, by1 + 22, width_pt - bx - 10, by1 + 44), "Sinop İl Tarım ve Orman Müdürlüğü", fontname="arb", fontsize=10.5, color=N_COL, align=1)
    back.insert_textbox(fitz.Rect(bx + 10, by1 + 42, width_pt - bx - 10, by1 + 62), "Balıkçılık ve Su Ürünleri Şube Müdürlüğü", fontname="ar", fontsize=9.2, color=M_COL, align=1)

    lbl_y1, lbl_y2 = by1 + 78, by1 + 102
    back.draw_rect(fitz.Rect(bx + 26, lbl_y1, width_pt - bx - 26, lbl_y2), fill=N_COL, color=None)
    back.insert_textbox(fitz.Rect(bx + 26, lbl_y1 + 6, width_pt - bx - 26, lbl_y2), "HAZIRLAYAN VE DERLEYEN", fontname="arb", fontsize=9.0, color=W_COL, align=1)

    back.insert_textbox(fitz.Rect(bx + 10, lbl_y2 + 18, width_pt - bx - 10, lbl_y2 + 40), "Balıkçılık ve Su Ürünleri Şube Müdürü – Ümit YILDIRIM", fontname="arb", fontsize=8.8, color=D_COL, align=1)
    back.insert_textbox(fitz.Rect(bx + 10, lbl_y2 + 40, width_pt - bx - 10, lbl_y2 + 62), "Su Ürünleri Mühendisi – Bahadır ŞENOĞLU", fontname="arb", fontsize=8.8, color=D_COL, align=1)

    foot_y = by2 - 28
    back.draw_line(fitz.Point(bx + 18, foot_y - 6), fitz.Point(width_pt - bx - 18, foot_y - 6), color=(0.8, 0.84, 0.88), width=0.6)
    back.insert_textbox(fitz.Rect(bx + 10, foot_y, width_pt - bx - 10, foot_y + 18), "T.C. SİNOP VALİLİĞİ • İL TARIM VE ORMAN MÜDÜRLÜĞÜ", fontname="arb", fontsize=7.6, color=M_COL, align=1)

    total_pages = len(doc)
    font_reg = fitz.Font(fontfile=os.path.join(FONT_DIR, "arial.ttf"))
    font_bold = fitz.Font(fontfile=os.path.join(FONT_DIR, "arialbd.ttf"))

    for i, page in enumerate(doc):
        if i == 0 or i == total_pages - 1:
            continue
        page.insert_font(fontname="ar", fontfile=os.path.join(FONT_DIR, "arial.ttf"))
        page.insert_font(fontname="arb", fontfile=os.path.join(FONT_DIR, "arialbd.ttf"))

        page.draw_line(fitz.Point(21, 18), fitz.Point(width_pt - 21, 18), color=(0.8, 0.84, 0.88), width=0.5)
        page.insert_text(fitz.Point(21, 15), "Sinop İl Tarım ve Orman Müdürlüğü", fontname="ar", fontsize=6.5, color=(0.39, 0.45, 0.55))
        rw = font_bold.text_length("Şube İşlemleri El Kitabı", fontsize=6.5)
        page.insert_text(fitz.Point(width_pt - 21 - rw, 15), "Şube İşlemleri El Kitabı", fontname="arb", fontsize=6.5, color=(0.05, 0.23, 0.4))

        page.draw_line(fitz.Point(21, height_pt - 20), fitz.Point(width_pt - 21, height_pt - 20), color=(0.8, 0.84, 0.88), width=0.5)
        p_txt = f"{i + 1} / {total_pages}"
        pw = font_reg.text_length(p_txt, fontsize=6.9)
        page.insert_text(fitz.Point((width_pt - pw) / 2, height_pt - 12), p_txt, fontname="ar", fontsize=6.9, color=(0.39, 0.45, 0.55))

    doc.set_metadata({"title": title_meta, "author": "Ümit YILDIRIM, Bahadır ŞENOĞLU"})
    doc.save(out_path, deflate=True)
    doc.close()
    for t in (raw_pdf, out_path + ".raw"):
        if os.path.exists(t):
            try:
                os.remove(t)
            except OSError:
                pass
    print(f"Generated A5 single {out_path} ({total_pages} pages)")
    return total_pages


def scale_pdf_to_a6(src_a5_path: str, out_a6_path: str, title_meta: str):
    """A5 sayfalarını %70.7 (1/sqrt(2)) oranında küçülterek birebir aynı sayfa düzeninde A6 PDF üretir."""
    src = fitz.open(src_a5_path)
    out = fitz.open()
    w_a6, h_a6 = 297.64, 419.53
    for i in range(len(src)):
        pg = out.new_page(width=w_a6, height=h_a6)
        pg.show_pdf_page(fitz.Rect(0, 0, w_a6, h_a6), src, i)
    out.set_metadata({"title": title_meta, "author": "Ümit YILDIRIM, Bahadır ŞENOĞLU"})
    out.save(out_a6_path, deflate=True)
    out.close()
    src.close()
    print(f"Generated scaled A6 (%70.7 of A5) {out_a6_path}")


def build_spread_booklet(src_pdf_path: str, out_pdf_path: str, sheet_w: float, sheet_h: float, title_meta: str):
    src = fitz.open(src_pdf_path)
    n = len(src)
    assert n % 4 == 0, f"Saddle-stitch requires multiple of 4 pages, got {n}"

    out = fitz.open()
    half_w = sheet_w / 2.0
    pairs = []
    left_front, right_front = n - 1, 0
    for s in range(n // 2):
        if s % 2 == 0:
            pairs.append((left_front, right_front))
            left_front -= 1
            right_front += 1
        else:
            pairs.append((right_front, left_front))
            right_front += 1
            left_front -= 1

    for l_idx, r_idx in pairs:
        pg = out.new_page(width=sheet_w, height=sheet_h)
        pg.show_pdf_page(fitz.Rect(0, 0, half_w, sheet_h), src, l_idx)
        pg.show_pdf_page(fitz.Rect(half_w, 0, sheet_w, sheet_h), src, r_idx)
        pg.draw_line(fitz.Point(half_w, 0), fitz.Point(half_w, sheet_h), color=(0.88, 0.90, 0.92), width=0.4)

    out.set_metadata({"title": title_meta, "author": "Ümit YILDIRIM, Bahadır ŞENOĞLU"})
    out.save(out_pdf_path, deflate=True)
    out.close()
    src.close()
    print(f"Generated spread booklet {out_pdf_path} ({len(pairs)} sheets, {sheet_w:.1f}x{sheet_h:.1f} pt)")


def build_slides_data(ctx: dict):
    yr = ctx["year"]
    f = ctx["fines"]
    s = ctx["sizes"]
    return [
        {
            "type": "cover",
            "title": "ŞUBE İŞLEMLERİ EL KİTABI",
            "subtitle": f"{yr} Yılı • BSGM Yapısı • Ruhsat • 6/1 & 6/2 Avcılık • 1380 İPC & 14 Form • Yetiştiricilik",
            "org1": "T.C. SİNOP VALİLİĞİ",
            "org2": "İl Tarım ve Orman Müdürlüğü — Balıkçılık ve Su Ürünleri Şube Müdürlüğü",
            "credits": ["HAZIRLAYAN VE DERLEYEN", "Balıkçılık ve Su Ürünleri Şube Müdürü – Ümit YILDIRIM", "Su Ürünleri Mühendisi – Bahadır ŞENOĞLU"],
        },
        {
            "type": "content",
            "badge": "BÖLÜM 1 • BSGM & BAKANLIK KESİŞİMLERİ",
            "title": "BSGM 5 Daire Başkanlığı ve Diğer Genel Müdürlükler",
            "bullets": [
                "BSGM 5 Daire: 1) Avcılık & Kontrol • 2) Yetiştiricilik • 3) Kaynak Yönetimi & Barınaklar • 4) İstatistik/SUBİS • 5) İdari İşler.",
                "GKGM (Gıda ve Kontrol): İşleme/satış hijyeni (5996), yem, balık hastalıkları, Kalıntı İzleme (NKİP), ihracat sağlık sertifikası.",
                "TRGM (Tarım Reformu): Üretici birlikleri, ulusal desteklemeler, KKYDP/IPARD, sulama göletleri.",
                "DKMP (Doğa Koruma): Milli/tabiat parkı ve sulak alan statüleri (Sinop Sarıkum Gölü!), endemik tür izinleri.",
                "TAGEM & SYGM/DSİ: SUMAE/SAREM ile stok tespiti & balıklandırma • DSİ ile su tahsisi ve baraj/gölet kiralama.",
            ],
            "law": "Dayanak: Tarım ve Orman Bakanlığı Merkez & Taşra Teşkilatı Görev Yönergesi • 1380 s. Su Ürünleri Kanunu.",
        },
        {
            "type": "content",
            "badge": f"BÖLÜM 2 • RUHSATLANDIRMA & {yr} İPC",
            "title": "Gerçek Kişi, Balıkçı Gemisi, Amatör ve Uluslararası İzinler",
            "bullets": [
                f"Gerçek Kişi Ruhsatı: T.C. vatandaşı, 18 yaş+, 5 yıl geçerli. Ruhsatsız kişi: {f['ruhsat_kisi']} • Yabancı avcılık: {f['yabanci']}.",
                f"Balıkçı Gemisi: Denizlerde yeni ruhsat kapalıdır. Ruhsatsız gemi avcılığı: {f['ruhsat_gemi']}.",
                "Vize & BAGİS: Gemi ruhsatları 2 yılda bir vize edilir (iptal riski!). 12 m+ tüm gemilerde BAGİS zorunludur (6/1 m. 46).",
                "Amatör / Misafir Belge: T.C. vatandaşına 5 yıl, yabancıya 2 yıl. Özel izinler (gırgır, trol, algarna, kum midyesi) SUBİS'ten verilir.",
                "Uluslararası Sularda Avcılık: Açık deniz veya yabancı ülke sularında avlanacak gemilerin dosyaları BSGM onayına sunulur.",
            ],
            "law": "1380 s. Kanun m. 3 (m. 36/a-1, 2, 3) & m. 21 (m. 36/f) • Su Ürünleri Yönetmeliği m. 4–6.",
        },
        {
            "type": "content",
            "badge": f"BÖLÜM 3 • AMATÖR AVCILIK (DENİZ) • {yr}",
            "title": "Denizlerde Amatör Avcılık Kuralları (6/2 Tebliğ m. 16)",
            "bullets": [
                "Olta & İğne: Her oltada max 6 iğne olmak üzere max 4 olta takımı + max 15 iğneli 1 adet çapari. Serpme: max 3 m / min. 28 mm.",
                f"Günlük Limit: Max 5 kg (tek balık 5 kg'ı geçerse 1 adet). Kalkan: max 1 adet ({s['kalkan']}, 15 Nis–15 Haz yasak).",
                f"Asgari Boylar: Hamsi {s['hamsi']}, İstavrit/Mezgit/Barbun {s['istavrit']}, Lüfer {s['lufer']}, Çipura {s['cipura']}, Palamut/Levrek {s['palamut']}/{s['levrek']}.",
                f"Zıpkın: Yalnızca tüpsüz serbest dalış! Gece/ışık ve liman/plaj içi yasak. Amatör ürün satılamaz. İPC: {f['amator']}.",
            ],
            "law": "6/2 Amatör Tebliğ m. 16 & Kanun m. 3/7 (m. 36/a-5) • Mersin, Orfoz, Lahoz, Fok, Yunus avı YIL BOYU YASAKTIR.",
        },
        {
            "type": "content",
            "badge": "BÖLÜM 3 • AMATÖR AVCILIK (İÇSU)",
            "title": "İçsularda Amatör Avcılık & Sinop Yasak Dönemleri (6/2 m. 13)",
            "bullets": [
                "Olta & İğne: Max 4 olta / 3 iğne. Alabalıkta max 2 olta / 2 iğne (akarsularda sadece yapay yem).",
                "Kesin Yasak Araçlar: Tırıvırı/paraşüt, her türlü ağ (yemlik hariç), zıpkın/sualtı tüfeği, parakete, pinter, sepet, çökertme ve küspe.",
                f"Sinop İçsu Yasakları: Sazan ({s['sazan']}, 5 ad.), Yayın ({s['yayin']}, 1 ad.), Kasna ({s['kasna']}) → 1 Nisan – 30 Haziran yasak!",
                f"Diğer Türler: Turna ({s['turna']}): 15 Ara–31 Mar • Sudak ({s['sudak']}): 15 Mar–30 Nis • Doğal Alabalık ({s['alabalik']}): 1 Eki–28 Şub.",
            ],
            "law": "6/2 Amatör Tebliğ m. 13 & Ek-4 / Ek-5 Yasak İçsular • Bent, regülatör ve balık geçitlerinde avcılık yasaktır.",
        },
        {
            "type": "content",
            "badge": f"BÖLÜM 4 • TİCARİ AVCILIK & {yr} İPC",
            "title": "Karadeniz/Sinop Ticari Avcılık Kuralları (6/1 Tebliğ)",
            "bullets": [
                "Genel Av Yasağı: 15 Nisan – 31 Ağustos arası gırgır ve dip trolü yasaktır (1 Eylül'de açılır).",
                "Derinlik & Kıyı Mesafesi: Gırgır 24 metreden sığ sularda atılamaz; dip trolü kıyıdan 3 mil içinde ve Sinop özel sahalarında yasaktır.",
                f"Kalkan & Algarna: Kalkan 15 Nis–15 Haz yasak (400 mm ağ, {s['kalkan']}). Algarna 1 May–31 Ağu yasak (500 m & gece yasak).",
                f"Karadeniz Boyları: Hamsi {s['hamsi']}, İstavrit/Mezgit/Barbun {s['istavrit']}, Lüfer {s['lufer']}, Palamut {s['palamut']}.",
                f"İçsu Ticari: Sinop sazangiller 1 Nis–30 Haz yasak; misina ağ yasaktır. İPC m. 36/h: {f['yasak_av_23']} • Dip trolü: {f['trol_24a']}.",
            ],
            "law": "1380 s. Kanun m. 23/a–b (m. 36/h: 12-22m x2, >22m/Gırgır x3) & m. 24/a–b (m. 36/i Dip Trolü).",
        },
        {
            "type": "content",
            "badge": f"BÖLÜM 5 • DENETİM & {yr} İPC",
            "title": f"Saha Denetimi, 6 Adımlı Evrak Akışı ve {yr} İPC Tutarları",
            "bullets": [
                "1. Tespit Tutanağı → 2. El Koyma Tutanağı → 3. İPC Kararı (tekerrür: 2 kat) → 4. Tebligat (7201 SK) → 5. 15 Gün İtiraz/%25 İndirim → 6. SUBİS.",
                f"Ruhsatsız Kişi: {f['ruhsat_kisi']} • Ruhsatsız Gemi: {f['ruhsat_gemi']} • Amatör İhlal: {f['amator']}.",
                f"Yasak Av (m. 23): {f['yasak_av_23']} • Dip Trolü (m. 24): {f['trol_24a']} • Patlayıcı/Elektrik (m. 19): {f['patlayici_19']}.",
                f"Kirlilik (m. 20): {f['kirlilik_20']} • Nakil/Satış (m. 25): {f['nakil_satis_25']} • Engelleme (m. 28): {f['engel_28']}.",
                "Tasfiye: Canlı suya iade; ölü-uygun satış/bağış; bozulmuş imha; yasak av aracı komisyonca imha edilir.",
            ],
            "law": f"{yr} Yılı İPC tutarları YDO ile otomatik güncellenir • 5326 s. Kabahatler K. m. 17 (%25 peşin indirim) & m. 27 (15 gün itiraz).",
        },
        {
            "type": "content",
            "badge": f"BÖLÜM 6–7 • YETİŞTİRİCİLİK & DESTEKLEMELER",
            "title": "Yetiştiricilik, ÇED Eşikleri, Desteklemeler ve ÖTV'siz Yakıt",
            "bullets": [
                f"ÇED Eşikleri: <30 ton/yıl Muafiyet • 30–1.000 ton/yıl EK-2 • 1.000 ton/yıl+ EK-1. İzinsiz tesis (m. 13): {f['yetistiricilik_13']}.",
                "Teknik Eleman & Canlı Materyal: Kapasite üzeri tesislerde SGK'lı teknik eleman şartı; yumurta/yavru ithalatında BSGM+GKGM izni.",
                "Küçük Ölçekli Balıkçılık: 12 m altı deniz & tüm içsu gemileri; kadın balıkçıya %25–35 artırımlı destek ödenir.",
                "Yetiştiricilik Destekleri & ÖTV'siz Yakıt: Yerinde hasat tespiti ile İcmal-1/2/3; ÖTV'siz yakıt için SUBİS aktiflik teyidi.",
                "Ziraat Bankası Sübvansiyonlu Kredi / IPARD / KKYDP: Teknik uygunluk, keşif ve proje inceleme raporları düzenlenir.",
            ],
            "law": "1380 s. Kanun m. 13 (m. 36/c) • Su Ürünleri Yetiştiriciliği Yönetmeliği • ÇED Yönetmeliği.",
        },
        {
            "type": "content",
            "badge": f"BÖLÜM 8–9 • KAYNAK, BARINAK & IUU",
            "title": "Avlak Kiralama, İmar/HES, Balık Ölümleri, Barınak ve IUU",
            "bullets": [
                "Avlak Kiralama & İmar/HES Görüşü: Göl/barajlar kooperatiflere kiralanır (m. 4); marina/HES/imar projelerinde teknik görüş yazılır.",
                f"Toplu Balık Ölümü: Aynı gün intikal + O2/pH/sıcaklık + su/balık numunesi soğuk zincirle Enstitüye. Kirlilik (m. 20): {f['kirlilik_20']}.",
                f"Barınaklar & Soğuk Hava Stok Sayımı: Yılda 2 kez barınak denetimi; 15 Nisan öncesi depo stok sayımı (belgesiz satış: {f['nakil_satis_25']}).",
                f"IUU, CITES, Hayalet Ağ & Bilimsel İzin (m. 29): İhracat Av Sertifikası doğrulaması; bilimsel izin ihlali: {f['bilimsel_29']}.",
            ],
            "law": "Balıkçı Barınakları Yönetmeliği • Kanun m. 4, m. 20 (m. 36/e), m. 25 (m. 36/j), m. 29 (m. 36/m).",
        },
        {
            "type": "content",
            "badge": "BÖLÜM 10 • 14 RESMİ FORM & TUTANAK",
            "title": "Şube İşlemlerinde Düzenlenen Resmi Formlar ve Tutanaklar",
            "bullets": [
                "Denetim & İPC (BSÜSY): 1) Denetim Formu • 2) Tespit/Zapt • 3) El Koyma/Yediemin • 4) İPC Kararı • 5) 7201 Tebligat • 6) Tasfiye/İmha/İade.",
                "Adli & Ruhsat: 7) C. Savcılığı Suç Duyurusu • 8) Ruhsat/Vize Formları • 9) Nakil/Menşe Belgesi (50 kg+).",
                "Saha & Tesis: 10) Soğuk Hava Stok Tespit • 11) Yetiştiricilik Saha/Denetim/Hasat • 12) Balıkçı Barınağı Denetim Formu.",
                "Acil & Özel: 13) Balık Ölümü/Kirlilik Numune Tutanağı • 14) Balıklandırma & IUU Av Sertifikası Doğrulama Formu.",
            ],
            "law": "İmza İmtina Kuralı: İhlali yapan imzadan kaçınırsa 'İmzadan imtina etmiştir' şerhi yazılıp en az 2 görevli imzalar.",
        },
        {
            "type": "content",
            "badge": "BÖLÜM 11 • DÖNER SERMAYE & YILLIK TAKVİM",
            "title": "Kurum Koordinasyonu ve Ay Ay Yıllık Şube İş Takvimi",
            "bullets": [
                "Döner Sermaye & Yazışmalar: Güncel birim fiyat makbuzları, SUBİS/SÜBS, TÜİK istatistikleri, CİMER/EBYS (süresinde yanıt).",
                "Ocak–Nisan: YDO İPC güncellemesi • 1 Nisan Sinop içsu yasağı • 15 Nisan gırgır/trol/kalkan yasağı & soğuk hava stok sayımı.",
                "Mayıs–Ağustos: 1 Mayıs algarna yasağı • 15 Haz kalkan / 30 Haz içsu açılışı • Balıklandırma • 15 Ağu palamut çapari.",
                "Eylül–Aralık: 1 Eylül deniz av sezonu açılışı • 1 Eki doğal alabalık yasağı • Destekleme icmalleri & yıl sonu SUBİS kapanışı.",
            ],
            "law": "Bu sunum ve el kitabı sistemdeki Kanun, Yönetmelik, Tebliğ ve YDO İPC verileriyle otomatik güncellenir.",
        },
        {
            "type": "closing",
            "title": "TEŞEKKÜR EDERİZ",
            "org1": "Sinop İl Tarım ve Orman Müdürlüğü",
            "org2": "Balıkçılık ve Su Ürünleri Şube Müdürlüğü",
            "credits": ["HAZIRLAYAN VE DERLEYEN", "Balıkçılık ve Su Ürünleri Şube Müdürü – Ümit YILDIRIM", "Su Ürünleri Mühendisi – Bahadır ŞENOĞLU"],
            "footer": f"T.C. SİNOP VALİLİĞİ • İL TARIM VE ORMAN MÜDÜRLÜĞÜ • {yr}",
        },
    ]


def build_presentation(ctx: dict):
    os.makedirs(DOCS_DIR, exist_ok=True)
    slides_data = build_slides_data(ctx)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    C_NAVY = RGBColor(13, 59, 102)
    C_RED = RGBColor(185, 28, 28)
    C_DARK = RGBColor(15, 23, 42)
    C_MUTED = RGBColor(71, 85, 105)
    C_BLUE_BG = RGBColor(239, 246, 255)
    C_BLUE_TX = RGBColor(30, 58, 138)
    C_LIGHT = RGBColor(248, 250, 252)
    C_WHITE = RGBColor(255, 255, 255)

    def add_rect(slide, x, y, w, h, fill_rgb, line_rgb=None):
        sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill_rgb
        if line_rgb:
            sh.line.color.rgb = line_rgb
            sh.line.width = Pt(1)
        else:
            sh.line.fill.background()
        return sh

    def add_text(slide, x, y, w, h, text, size=18, bold=False, color=C_DARK, align=PP_ALIGN.LEFT):
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = align
        r = p.add_run()
        r.text = text
        r.font.name = "Arial"
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        return tb

    total = len(slides_data)
    for idx, sd in enumerate(slides_data, 1):
        sl = prs.slides.add_slide(blank)

        if sd["type"] == "cover":
            add_rect(sl, 0, 0, 13.333, 7.5, C_NAVY)
            add_rect(sl, 0.7, 0.6, 11.933, 6.3, C_WHITE)
            add_rect(sl, 0.7, 0.6, 11.933, 1.35, C_NAVY)
            add_text(sl, 0.9, 0.78, 11.5, 0.45, sd["org1"], size=22, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
            add_text(sl, 0.9, 1.25, 11.5, 0.45, sd["org2"], size=16, bold=False, color=RGBColor(186, 230, 253), align=PP_ALIGN.CENTER)

            add_rect(sl, 3.3, 2.35, 6.733, 0.46, C_RED)
            add_text(sl, 3.3, 2.41, 6.733, 0.36, "KAPSAMLI GÖREV, FORMLAR, İPC VE MEVZUAT REHBERİ", size=12, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)

            add_text(sl, 1.0, 3.05, 11.333, 0.9, sd["title"], size=36, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
            add_text(sl, 1.0, 3.95, 11.333, 0.6, sd["subtitle"], size=15, bold=False, color=C_MUTED, align=PP_ALIGN.CENTER)

            add_rect(sl, 2.5, 4.9, 8.333, 1.55, C_LIGHT, line_rgb=C_NAVY)
            add_text(sl, 2.7, 5.05, 7.933, 0.35, sd["credits"][0], size=13, bold=True, color=C_RED, align=PP_ALIGN.CENTER)
            add_text(sl, 2.7, 5.45, 7.933, 0.4, sd["credits"][1], size=15, bold=True, color=C_DARK, align=PP_ALIGN.CENTER)
            add_text(sl, 2.7, 5.88, 7.933, 0.4, sd["credits"][2], size=15, bold=True, color=C_DARK, align=PP_ALIGN.CENTER)

        elif sd["type"] == "closing":
            add_rect(sl, 0, 0, 13.333, 7.5, C_NAVY)
            add_rect(sl, 1.4, 1.0, 10.533, 5.5, C_WHITE)
            add_text(sl, 1.6, 1.45, 10.133, 0.7, sd["title"], size=30, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
            add_text(sl, 1.6, 2.25, 10.133, 0.45, sd["org1"], size=18, bold=True, color=C_DARK, align=PP_ALIGN.CENTER)
            add_text(sl, 1.6, 2.68, 10.133, 0.45, sd["org2"], size=15, bold=False, color=C_MUTED, align=PP_ALIGN.CENTER)

            add_rect(sl, 3.8, 3.35, 5.733, 0.45, C_NAVY)
            add_text(sl, 3.8, 3.41, 5.733, 0.35, sd["credits"][0], size=13, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)

            add_text(sl, 1.8, 4.05, 9.733, 0.42, sd["credits"][1], size=17, bold=True, color=C_DARK, align=PP_ALIGN.CENTER)
            add_text(sl, 1.8, 4.52, 9.733, 0.42, sd["credits"][2], size=17, bold=True, color=C_DARK, align=PP_ALIGN.CENTER)
            add_text(sl, 1.8, 5.65, 9.733, 0.38, sd["footer"], size=12, bold=True, color=C_MUTED, align=PP_ALIGN.CENTER)

        else:
            add_rect(sl, 0, 0, 13.333, 1.25, C_NAVY)
            add_text(sl, 0.65, 0.18, 9.5, 0.32, sd["badge"], size=11, bold=True, color=RGBColor(186, 230, 253))
            add_text(sl, 0.65, 0.50, 12.0, 0.62, sd["title"], size=22, bold=True, color=C_WHITE)

            tb = sl.shapes.add_textbox(Inches(0.72), Inches(1.48), Inches(11.9), Inches(4.32))
            tf = tb.text_frame
            tf.word_wrap = True
            for b_i, b_txt in enumerate(sd["bullets"]):
                p = tf.paragraphs[0] if b_i == 0 else tf.add_paragraph()
                p.space_after = Pt(10)
                r = p.add_run()
                r.text = f"•  {b_txt}"
                r.font.name = "Arial"
                r.font.size = Pt(14.3)
                r.font.color.rgb = C_DARK

            add_rect(sl, 0.65, 5.88, 12.033, 0.95, C_BLUE_BG, line_rgb=RGBColor(147, 197, 253))
            add_rect(sl, 0.65, 5.88, 0.12, 0.95, RGBColor(29, 78, 216))
            add_text(sl, 0.92, 5.98, 11.6, 0.78, sd["law"], size=12, bold=True, color=C_BLUE_TX)

            add_text(sl, 0.65, 7.02, 9.0, 0.3, "Sinop İl Tarım ve Orman Müdürlüğü — Balıkçılık ve Su Ürünleri Şube Müdürlüğü", size=10, color=C_MUTED)
            add_text(sl, 11.2, 7.02, 1.5, 0.3, f"{idx} / {total}", size=10, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT)

    prs.save(OUT_PPTX)
    print(f"Generated {OUT_PPTX} ({total} slides)")

    # Birebir 16:9 PDF önizleme
    pdf_doc = fitz.open()
    W, H = 960.0, 540.0
    f_reg = os.path.join(FONT_DIR, "arial.ttf")
    f_bold = os.path.join(FONT_DIR, "arialbd.ttf")

    N_COL = (13 / 255, 59 / 255, 102 / 255)
    R_COL = (185 / 255, 28 / 255, 28 / 255)
    D_COL = (15 / 255, 23 / 255, 42 / 255)
    M_COL = (71 / 255, 85 / 255, 105 / 255)
    BG_BLUE = (239 / 255, 246 / 255, 255 / 255)
    TX_BLUE = (30 / 255, 58 / 255, 138 / 255)
    B_LINE = (29 / 255, 78 / 255, 216 / 255)
    W_COL = (1, 1, 1)
    L_COL = (248 / 255, 250 / 255, 252 / 255)
    SKY = (186 / 255, 230 / 255, 253 / 255)

    for idx, sd in enumerate(slides_data, 1):
        pg = pdf_doc.new_page(width=W, height=H)
        pg.insert_font(fontname="ar", fontfile=f_reg)
        pg.insert_font(fontname="arb", fontfile=f_bold)

        if sd["type"] == "cover":
            pg.draw_rect(fitz.Rect(0, 0, W, H), fill=N_COL, color=None)
            pg.draw_rect(fitz.Rect(50, 42, W - 50, H - 42), fill=W_COL, color=None)
            pg.draw_rect(fitz.Rect(50, 42, W - 50, 140), fill=N_COL, color=None)
            pg.insert_textbox(fitz.Rect(60, 56, W - 60, 92), sd["org1"], fontname="arb", fontsize=19, color=W_COL, align=1)
            pg.insert_textbox(fitz.Rect(60, 94, W - 60, 130), sd["org2"], fontname="ar", fontsize=13.5, color=SKY, align=1)

            pg.draw_rect(fitz.Rect(220, 168, W - 220, 200), fill=R_COL, color=None)
            pg.insert_textbox(fitz.Rect(220, 175, W - 220, 198), "KAPSAMLI GÖREV, FORMLAR, İPC VE MEVZUAT REHBERİ", fontname="arb", fontsize=10.2, color=W_COL, align=1)

            pg.insert_textbox(fitz.Rect(70, 218, W - 70, 278), sd["title"], fontname="arb", fontsize=30, color=N_COL, align=1)
            pg.insert_textbox(fitz.Rect(70, 280, W - 70, 326), sd["subtitle"], fontname="ar", fontsize=13, color=M_COL, align=1)

            pg.draw_rect(fitz.Rect(180, 348, W - 180, 466), fill=L_COL, color=N_COL, width=1.2)
            pg.insert_textbox(fitz.Rect(190, 360, W - 190, 386), sd["credits"][0], fontname="arb", fontsize=11.5, color=R_COL, align=1)
            pg.insert_textbox(fitz.Rect(190, 392, W - 190, 422), sd["credits"][1], fontname="arb", fontsize=13, color=D_COL, align=1)
            pg.insert_textbox(fitz.Rect(190, 424, W - 190, 454), sd["credits"][2], fontname="arb", fontsize=13, color=D_COL, align=1)

        elif sd["type"] == "closing":
            pg.draw_rect(fitz.Rect(0, 0, W, H), fill=N_COL, color=None)
            pg.draw_rect(fitz.Rect(100, 72, W - 100, H - 72), fill=W_COL, color=None)
            pg.insert_textbox(fitz.Rect(120, 108, W - 120, 158), sd["title"], fontname="arb", fontsize=26, color=N_COL, align=1)
            pg.insert_textbox(fitz.Rect(120, 168, W - 120, 200), sd["org1"], fontname="arb", fontsize=15.5, color=D_COL, align=1)
            pg.insert_textbox(fitz.Rect(120, 200, W - 120, 232), sd["org2"], fontname="ar", fontsize=13, color=M_COL, align=1)

            pg.draw_rect(fitz.Rect(275, 246, W - 275, 280), fill=N_COL, color=None)
            pg.insert_textbox(fitz.Rect(275, 254, W - 275, 278), sd["credits"][0], fontname="arb", fontsize=11.5, color=W_COL, align=1)

            pg.insert_textbox(fitz.Rect(130, 298, W - 130, 330), sd["credits"][1], fontname="arb", fontsize=14.5, color=D_COL, align=1)
            pg.insert_textbox(fitz.Rect(130, 332, W - 130, 364), sd["credits"][2], fontname="arb", fontsize=14.5, color=D_COL, align=1)
            pg.insert_textbox(fitz.Rect(130, 412, W - 130, 444), sd["footer"], fontname="arb", fontsize=10.5, color=M_COL, align=1)

        else:
            pg.draw_rect(fitz.Rect(0, 0, W, 90), fill=N_COL, color=None)
            pg.insert_textbox(fitz.Rect(46, 14, W - 46, 36), sd["badge"], fontname="arb", fontsize=10, color=SKY, align=0)
            pg.insert_textbox(fitz.Rect(46, 38, W - 46, 82), sd["title"], fontname="arb", fontsize=18.5, color=W_COL, align=0)

            y_cur = 108.0
            for b_txt in sd["bullets"]:
                rect = fitz.Rect(50, y_cur, W - 50, y_cur + 58)
                pg.insert_textbox(rect, f"•  {b_txt}", fontname="ar", fontsize=11.6, color=D_COL, align=0)
                lines_est = max(1, (len(b_txt) // 96) + 1)
                y_cur += lines_est * 17.5 + 10.0

            pg.draw_rect(fitz.Rect(46, 422, W - 46, 492), fill=BG_BLUE, color=(147 / 255, 197 / 255, 253 / 255), width=0.8)
            pg.draw_rect(fitz.Rect(46, 422, 54, 492), fill=B_LINE, color=None)
            pg.insert_textbox(fitz.Rect(66, 432, W - 56, 486), sd["law"], fontname="arb", fontsize=10.2, color=TX_BLUE, align=0)

            pg.insert_textbox(fitz.Rect(46, 506, 700, 528), "Sinop İl Tarım ve Orman Müdürlüğü — Balıkçılık ve Su Ürünleri Şube Müdürlüğü", fontname="ar", fontsize=8.8, color=M_COL, align=0)
            pg.insert_textbox(fitz.Rect(W - 140, 506, W - 46, 528), f"{idx} / {total}", fontname="arb", fontsize=9.5, color=N_COL, align=2)

    pdf_doc.set_metadata({
        "title": "Şube İşlemleri El Kitabı Sunumu — Balıkçılık ve Su Ürünleri Şube Müdürlüğü",
        "author": "Ümit YILDIRIM, Bahadır ŞENOĞLU",
    })
    pdf_doc.save(OUT_PPTX_PDF, deflate=True)
    pdf_doc.close()
    print(f"Generated {OUT_PPTX_PDF} ({total} slides preview PDF)")


def main():
    ctx = load_dynamic_context()
    html_body = build_html_body(ctx)

    # 1. Tek kaynak: A5 tek sayfa sıralı PDF (tüm bölümler 1 sayfaya sığdırılmış)
    tmp_a5 = os.path.join(DOCS_DIR, "_tmp_sube_a5.pdf")
    build_a5_single_pdf(html_body, tmp_a5, title_meta="Şube İşlemleri Kitapçığı (A5)")

    # 2. A5/2 Tel Dikişli Kitapçık (A4 Yatay 841.89 x 595.28 pt üzerine 2xA5)
    build_spread_booklet(tmp_a5, OUT_A5_2, 841.89, 595.28, title_meta="Şube İşlemleri Kitapçığı (A5/2)")

    # 3. A6 El Kitabı (%70.7 orantılı küçültme ile birebir aynı sayfa düzeni)
    scale_pdf_to_a6(tmp_a5, OUT_EL_KITABI, title_meta="Şube İşlemleri El Kitabı")

    # 4. A6/2 Tel Dikişli Cep Kitapçığı (A5 Yatay 595.28 x 419.53 pt üzerine 2xA6)
    build_spread_booklet(OUT_EL_KITABI, OUT_A6_2, 595.28, 419.53, title_meta="Şube İşlemleri Kitapçığı (A6/2)")

    if os.path.exists(tmp_a5):
        os.remove(tmp_a5)

    # 5. PowerPoint Sunum (.pptx + .pdf önizleme)
    build_presentation(ctx)


if __name__ == "__main__":
    main()
