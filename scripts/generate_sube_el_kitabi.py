import os
import subprocess
import fitz  # PyMuPDF
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(BASE_DIR, "public", "dokumanlar")

OUT_EL_KITABI = os.path.join(DOCS_DIR, "Sube_Islemleri_El_Kitabi.pdf")            # A6 tek sayfa sıralı (ekranda okuma)
OUT_A5_2 = os.path.join(DOCS_DIR, "Sube_Islemleri_Kitapcigi.pdf")                 # A5/2: A4 Yatay 2xA5 tel dikişli
OUT_A6_2 = os.path.join(DOCS_DIR, "Sube_Islemleri_Kitapcigi_A6_2.pdf")            # A6/2: A5 Yatay 2xA6 tel dikişli
OUT_PPTX = os.path.join(DOCS_DIR, "Sube_Islemleri_Sunumu.pptx")                   # PowerPoint sunum
OUT_PPTX_PDF = os.path.join(DOCS_DIR, "Sube_Islemleri_Sunumu.pdf")                # Ekranda önizleme PDF

FONT_DIR = r"C:\Windows\Fonts"


def make_css(scale: float) -> str:
    body_pt = round(8.5 * scale, 2)
    h1_pt = round(10.6 * scale, 2)
    h2_pt = round(9.3 * scale, 2)
    box_pt = round(7.8 * scale, 2)
    tbl_pt = round(7.4 * scale, 2)
    cov_tc = round(11.6 * scale, 2)
    cov_il = round(10.2 * scale, 2)
    cov_sube = round(9.0 * scale, 2)
    cov_title = round(18.5 * scale, 2)
    cov_sub = round(8.9 * scale, 2)
    pad_box = max(5, int(round(7 * scale)))
    pad_cov = max(10, int(round(16 * scale)))

    return f"""
@page {{
    size: 148mm 210mm;
    margin: 12mm 9mm 11mm 9mm;
}}
* {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
}}
body {{
    font-family: Arial, Helvetica, sans-serif;
    font-size: {body_pt}pt;
    line-height: 1.40;
    color: #1e293b;
    margin: 0;
    padding: 0;
}}

.cover-page {{ text-align: center; padding-top: {int(8 * scale)}px; }}
.cover-top {{
    background-color: #0d3b66; color: #ffffff;
    padding: {pad_cov}px {int(12 * scale)}px;
    border-radius: 6px; margin-bottom: {int(10 * scale)}px;
}}
.cover-top .tc {{ font-size: {cov_tc}pt; font-weight: bold; letter-spacing: 0.8px; margin-bottom: 3px; }}
.cover-top .il {{ font-size: {cov_il}pt; font-weight: bold; margin-bottom: 2px; }}
.cover-top .sube {{ font-size: {cov_sube}pt; color: #bae6fd; }}

.cover-title-box {{
    border: 1.8px solid #0d3b66; background-color: #f8fafc;
    border-radius: 8px; padding: {int(13 * scale)}px {int(11 * scale)}px; margin: {int(9 * scale)}px 0;
}}
.cover-badge {{
    display: inline-block; background-color: #b91c1c; color: #ffffff;
    font-size: {round(7.6 * scale, 2)}pt; font-weight: bold;
    padding: 4px 12px; border-radius: 12px; margin-bottom: 6px;
}}
.cover-main-title {{ font-size: {cov_title}pt; font-weight: bold; color: #0d3b66; margin: 4px 0 6px 0; line-height: 1.18; }}
.cover-sub {{ font-size: {cov_sub}pt; color: #475569; margin: 0; }}

.cover-law-box {{
    text-align: left; background-color: #eff6ff; border-left: 3.5px solid #1d4ed8;
    padding: {pad_box}px {int(10 * scale)}px; border-radius: 4px; margin: {int(9 * scale)}px 0;
}}
.cover-law-box h4 {{ margin: 0 0 4px 0; color: #1e3a8a; font-size: {round(8.3 * scale, 2)}pt; }}
.cover-law-box ul {{ margin: 0; padding-left: 14px; }}
.cover-law-box li {{ margin-bottom: 2px; font-size: {box_pt}pt; color: #1e293b; }}

.cover-credits {{
    margin-top: {int(10 * scale)}px; padding: {pad_box}px {int(10 * scale)}px;
    background-color: #f1f5f9; border-top: 2px solid #0d3b66; border-radius: 4px;
    font-size: {box_pt}pt; color: #0f172a;
}}
.cover-credits .cr-title {{ font-weight: bold; color: #b91c1c; font-size: {round(7.9 * scale, 2)}pt; margin-bottom: 3px; }}

.page-break {{ page-break-before: always; }}

h1.chapter-title {{
    background-color: #0d3b66; color: #ffffff;
    font-size: {h1_pt}pt; font-weight: bold;
    padding: {max(5, int(6 * scale))}px {max(7, int(9 * scale))}px;
    border-radius: 5px; margin: 0 0 7px 0;
}}

h2.section-title {{
    color: #0d3b66; font-size: {h2_pt}pt; font-weight: bold;
    border-bottom: 1.2px solid #cbd5e1; padding-bottom: 2px;
    margin: 8px 0 4.5px 0; page-break-after: avoid;
}}

p {{ margin: 0 0 4.5px 0; }}
ul, ol {{ margin: 2px 0 6px 0; padding-left: 14px; }}
li {{ margin-bottom: 1.8px; }}

.law-box {{
    background-color: #eff6ff; border-left: 3px solid #1d4ed8;
    border-top: 1px solid #dbeafe; border-right: 1px solid #dbeafe; border-bottom: 1px solid #dbeafe;
    padding: {pad_box}px {max(6, int(8 * scale))}px; margin: 4.5px 0 7px 0;
    border-radius: 4px; page-break-inside: avoid;
}}
.law-box-title {{ font-weight: bold; color: #1e3a8a; font-size: {box_pt}pt; margin-bottom: 2px; }}
.law-box p, .law-box li {{ font-size: {box_pt}pt; color: #1e293b; }}

.note-box {{
    background-color: #fefce8; border-left: 3px solid #ca8a04;
    border-top: 1px solid #fef08a; border-right: 1px solid #fef08a; border-bottom: 1px solid #fef08a;
    padding: {pad_box}px {max(6, int(8 * scale))}px; margin: 4.5px 0 7px 0;
    border-radius: 4px; page-break-inside: avoid;
}}
.note-box-title {{ font-weight: bold; color: #854d0e; font-size: {box_pt}pt; margin-bottom: 2px; }}
.note-box p, .note-box li {{ font-size: {box_pt}pt; color: #3f3f46; }}

.warn-box {{
    background-color: #fef2f2; border-left: 3px solid #dc2626;
    border-top: 1px solid #fecaca; border-right: 1px solid #fecaca; border-bottom: 1px solid #fecaca;
    padding: {pad_box}px {max(6, int(8 * scale))}px; margin: 4.5px 0 7px 0;
    border-radius: 4px; page-break-inside: avoid;
}}
.warn-box-title {{ font-weight: bold; color: #991b1b; font-size: {box_pt}pt; margin-bottom: 2px; }}
.warn-box p, .warn-box li {{ font-size: {box_pt}pt; color: #1e293b; }}

table.data-table {{
    width: 100%; border-collapse: collapse; margin: 4.5px 0 7px 0; font-size: {tbl_pt}pt;
}}
table.data-table th {{
    background-color: #0d3b66; color: #ffffff; font-weight: bold;
    text-align: left; padding: 3.8px 5px; border: 1px solid #0d3b66;
}}
table.data-table td {{
    padding: 3.2px 5px; border: 1px solid #cbd5e1; vertical-align: top;
}}
table.data-table tr:nth-child(even) td {{ background-color: #f8fafc; }}

table.toc-table {{ width: 100%; border-collapse: collapse; margin-top: 3px; }}
table.toc-table td {{ padding: 3px 5.5px; border-bottom: 1px dashed #cbd5e1; font-size: {round(body_pt * 0.94, 2)}pt; }}
table.toc-table tr.toc-main td {{ font-weight: bold; color: #0d3b66; background-color: #f1f5f9; border-bottom: 1px solid #cbd5e1; }}
"""


HTML_BODY = """
<div class="cover-page">
    <div class="cover-top">
        <div class="tc">T.C. SİNOP VALİLİĞİ</div>
        <div class="il">İl Tarım ve Orman Müdürlüğü</div>
        <div class="sube">Balıkçılık ve Su Ürünleri Şube Müdürlüğü</div>
    </div>

    <div class="cover-title-box">
        <div class="cover-badge">KAPSAMLI GÖREV, FORMLAR VE MEVZUAT REHBERİ</div>
        <div class="cover-main-title">ŞUBE İŞLEMLERİ<br/>EL KİTABI</div>
        <p class="cover-sub">
            BSGM Yapısı • Ruhsatlandırma • Amatör &amp; Ticari Avcılık (6/1 &amp; 6/2)<br/>
            1380 İPC &amp; 14 Form • Yetiştiricilik &amp; ÇED • Desteklemeler &amp; Yakıt<br/>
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

<!-- İÇİNDEKİLER -->
<div class="page-break">
    <h1 class="chapter-title">İÇİNDEKİLER</h1>
    <table class="toc-table">
        <tr class="toc-main"><td>BÖLÜM 1 — BSGM TEŞKİLAT YAPISI VE BAKANLIK KESİŞİMLERİ</td></tr>
        <tr><td>1.1. BSGM 5 Daire Başkanlığı (Merkez–Taşra) • 1.2. GKGM, TRGM, DKMP, TAGEM, SYGM/DSİ Kesişim Matrisi</td></tr>

        <tr class="toc-main"><td>BÖLÜM 2 — RUHSATLANDIRMA İŞLEMLERİ (SUBİS)</td></tr>
        <tr><td>2.1. Gerçek Kişi Ruhsatı • 2.2. Balıkçı Gemisi Ruhsatı • 2.3. Amatör Belge • 2.4. Özel/Uluslararası İzinler</td></tr>

        <tr class="toc-main"><td>BÖLÜM 3 — DENİZLERDE VE İÇSULARDA AMATÖR AVCILIK (6/2 TEBLİĞ)</td></tr>
        <tr><td>3.1. Denizlerde Olta, İğne, Çapari, Serpme, Zıpkın &amp; 5 kg Limiti • 3.2. İçsularda Kurallar &amp; Sinop Yasakları</td></tr>

        <tr class="toc-main"><td>BÖLÜM 4 — DENİZLERDE VE İÇSULARDA TİCARİ AVCILIK (6/1 TEBLİĞ)</td></tr>
        <tr><td>4.1. Karadeniz/Sinop Genel Yasaklar, Kalkan, Algarna, BAGİS • 4.2. İçsularda Ticari Avcılık Şartları</td></tr>

        <tr class="toc-main"><td>BÖLÜM 5 — AVCILIK DENETİMİ VE 1380 İPC SÜRECİ</td></tr>
        <tr><td>5.1. Saha Hazırlığı • 5.2. 6 Adımlı Evrak &amp; Tahsilat Akışı • 5.3. El Koyma &amp; Tasfiye • 5.4. Sık İhlaller</td></tr>

        <tr class="toc-main"><td>BÖLÜM 6 — SU ÜRÜNLERİ YETİŞTİRİCİLİĞİ, ÇED VE TEKNİK ELEMAN</td></tr>
        <tr><td>6.1. Yeni Tesis Kurulumu &amp; ÇED Eşikleri • 6.2. Teknik Eleman İstihdamı, Canlı Materyal İthalatı, Sağlık</td></tr>

        <tr class="toc-main"><td>BÖLÜM 7 — DESTEKLEMELER, ÖTV'SİZ YAKIT VE KREDİLER</td></tr>
        <tr><td>7.1. Küçük Ölçekli Balıkçılık &amp; Kadın Balıkçı Desteği • 7.2. Yetiştiricilik Destekleri • 7.3. ÖTV'siz Yakıt &amp; Kredi</td></tr>

        <tr class="toc-main"><td>BÖLÜM 8 — KAYNAK YÖNETİMİ, İMAR/HES GÖRÜŞÜ VE ACİL MÜDAHALE</td></tr>
        <tr><td>8.1. Avlak Kiralama &amp; Stok Tespiti • 8.2. Balıklandırma &amp; İmar/HES Görüşü • 8.3. Toplu Balık Ölümleri</td></tr>

        <tr class="toc-main"><td>BÖLÜM 9 — BARINAKLAR, STOK SAYIMI, IUU, CITES VE BİLİMSEL İZİNLER</td></tr>
        <tr><td>9.1. Barınaklar &amp; Karaya Çıkış • 9.2. Soğuk Hava Stok Sayımı • 9.3. IUU, CITES, Hayalet Ağ, Bilimsel İzinler</td></tr>

        <tr class="toc-main"><td>BÖLÜM 10 — RESMİ FORMLAR, TUTANAKLAR VE EKLERİ REHBERİ (14 FORM)</td></tr>
        <tr><td>10.1. Denetim &amp; 1380 İPC Formları (BSÜSY) • 10.2. Ruhsat, Yetiştiricilik, Barınak &amp; Saha Tutanakları</td></tr>

        <tr class="toc-main"><td>BÖLÜM 11 — KOOPERATİFLER, KOORDİNASYON, YILLIK TAKVİM &amp; İLK HAFTA</td></tr>
        <tr><td>11.1. Kooperatifler, Döner Sermaye, SUBİS • 11.2. Dış Kurumlar • 11.3. Yıllık Takvim • 11.4. İlk Hafta Listesi</td></tr>
    </table>
</div>

<!-- BÖLÜM 1 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 1 — BSGM TEŞKİLAT YAPISI VE BAKANLIK KESİŞİMLERİ</h1>

    <h2 class="section-title">1.1. BSGM 5 Daire Başkanlığı (Merkez – Taşra Yazışma Rehberi)</h2>
    <p>Tarım ve Orman Bakanlığı <b>Balıkçılık ve Su Ürünleri Genel Müdürlüğü (BSGM)</b> 5 ana daire başkanlığından oluşur. Şube yazışmalarında konunun muhatabı olan daire:</p>
    <table class="data-table">
        <thead>
            <tr><th style="width:34%;">BSGM Daire Başkanlığı</th><th style="width:66%;">Taşra (Şube) İle Ortak İş Konuları</th></tr>
        </thead>
        <tbody>
            <tr><td><b>1. Avcılık ve Kontrol Dairesi</b></td><td>6/1 &amp; 6/2 Tebliğler, kota, denetim, IUU Av Sertifikası, karaya çıkış, bilimsel izinler (m. 29), uluslararası sularda avcılık</td></tr>
            <tr><td><b>2. Yetiştiricilik Dairesi</b></td><td>Ön izin, proje onayı, kiralama, canlı materyal (yumurta/yavru/damızlık) ithalatı, desteklemeler, teknik eleman istihdamı</td></tr>
            <tr><td><b>3. Kaynak Yönetimi ve Balıkçılık Yapıları Dairesi</b></td><td>Balıkçı filosu yönetimi, gemi/kişi ruhsat &amp; tahsis, içsu balıklandırma, balıkçı barınakları kiralama ve denetimi</td></tr>
            <tr><td><b>4. İstatistik ve Bilgi Sistemleri Dairesi</b></td><td>SUBİS, SÜBS, e-Seyir, BAGİS, e-Devlet entegrasyonu, yıllık avcılık ve yetiştiricilik üretim istatistikleri</td></tr>
            <tr><td><b>5. İdari İşler ve Koordinasyon Dairesi</b></td><td>Bütçe, denetim teknesi/araç lojistiği, personel eğitimi ve kurum içi/dışı koordinasyon</td></tr>
        </tbody>
    </table>

    <h2 class="section-title">1.2. Bakanlığın Diğer Genel Müdürlükleri ile Görev Kesişim Matrisi</h2>
    <table class="data-table">
        <thead>
            <tr><th style="width:24%;">Genel Müdürlük</th><th style="width:76%;">Balıkçılık ve Su Ürünleri Şubesi ile Kesişen İş ve İşlemler</th></tr>
        </thead>
        <tbody>
            <tr><td><b>GKGM</b><br/>(Gıda ve Kontrol)</td><td>İşleme/satış hijyeni (5996 SK), su ürünleri yem denetimi, balık hastalıkları, <b>Ulusal Kalıntı İzleme (NKİP)</b>, canlı materyal karantina ve <b>ihracat sağlık sertifikası</b>.</td></tr>
            <tr><td><b>TRGM</b><br/>(Tarım Reformu)</td><td>Su ürünleri kooperatifleri &amp; üretici birlikleri mevzuatı, ulusal tarımsal desteklemeler, <b>KKYDP / IPARD</b> hibe projeleri, sulama göletleri.</td></tr>
            <tr><td><b>DKMP</b><br/>(Doğa Koruma ve Milli Parklar)</td><td>Milli park, tabiat parkı ve <b>sulak alan</b> koruma statüleri (ör. <b>Sinop Sarıkum Gölü</b>), endemik ve koruma altındaki tür izinleri, yaban hayatı.</td></tr>
            <tr><td><b>TAGEM</b><br/>(Tarımsal Araştırmalar)</td><td>Su Ürünleri Araştırma Enstitüleri (Trabzon <b>SUMAE</b>, Eğirdir <b>SAREM</b>) ile ortak stok tespiti, balıklandırma, iklim/hastalık bilimsel raporları.</td></tr>
            <tr><td><b>SYGM / DSİ</b><br/>(Su Yönetimi / DSİ)</td><td>Havza koruma planları, içsu/baraj su tahsisi, gölet avlak sahası kiralama uygunluk görüşleri ve su kalitesi izleme.</td></tr>
        </tbody>
    </table>
</div>

<!-- BÖLÜM 2 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 2 — RUHSATLANDIRMA İŞLEMLERİ (SUBİS)</h1>
    <h2 class="section-title">2.1. Gerçek Kişiler İçin Su Ürünleri Ruhsat Tezkeresi</h2>
    <ul>
        <li><b>Kimler Alabilir?</b> T.C. vatandaşı, 18 yaşını doldurmuş (18 yaş altı noter onaylı veli muvafakati), ticari faaliyete yasal engeli olmayan kişiler. Yabancılar Türk sularında ticari avcılık yapamaz (<b>Kanun m. 21, m. 36/f</b>).</li>
        <li><b>Belgeler &amp; İşlem:</b> Dilekçe, kimlik (MERNİS), 2 vesikalık fotoğraf, Döner Sermaye dekontu. SUBİS'ten kayıt açılır, onay sonrası imza karşılığı teslim edilir. <b>5 yıl</b> geçerlidir.</li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat — 1380 s. Kanun m. 3 &amp; Su Ürünleri Yönetmeliği m. 4–5</div>
        <p>Ruhsatsız ticari avlanan kişiye <b>m. 36/a-1</b>, ruhsatı yanında bulundurmayan/göstermeyene <b>m. 36/a-3</b> uygulanır.</p>
    </div>

    <h2 class="section-title">2.2. Balıkçı Gemisi Ruhsat Tezkeresi (Deniz &amp; İçsu)</h2>
    <ul>
        <li><b>Yeni Ruhsat Kapalıdır:</b> Denizlerde filo kapasitesini korumak için yeni gemi ruhsatı verilmez (Bakanlık yedek hak/özel izin hariç). İşlemler devir, vize ve izinli tadilatla yürür.</li>
        <li><b>Devir / Satış:</b> Yeni malik adına Bağlama Kütüğü Ruhsatnamesi, noter satış senedi, vergi yazısı, eski ruhsat aslı ve döner sermaye dekontu ile SUBİS'te devir yapılır.</li>
        <li><b>Vize:</b> Gemi ruhsatları <b>2 yılda bir</b> vize edilir; üst üste vizesi yapılmayan gemi ruhsatları <b>iptal riski</b> taşır!</li>
        <li><b>Boy / Motor Tadilatı:</b> Liman Başkanlığı ölçümü ve Bakanlık (BSGM) limitlerine uygunluk teyidi olmadan işlem yapılmaz. <b>12 m ve üzeri</b> tüm gemilerde <b>BAGİS</b> zorunludur (<b>6/1 m. 46</b>).</li>
        <li><b>İçsu Gemisi:</b> Göl/baraj kiralama sözleşmesi veya kooperatif tahsis belgesi + tekne ölçüm belgesi aranır.</li>
    </ul>

    <h2 class="section-title">2.3. Amatör Belge &amp; 2.4. Özel / Uluslararası Avcılık İzinleri</h2>
    <ul>
        <li><b>Amatör Balıkçı Belgesi (T.C.):</b> İsteğe bağlı, <b>5 yıl</b> geçerli. <b>Misafir Amatör Belgesi (Yabancı):</b> Pasaport/ikametle <b>2 yıl</b> geçerli.</li>
        <li><b>Özel Avcılık İzinleri:</b> Gırgır, trol, algarna (deniz salyangozu), kum midyesi, orkinos ve kılıç için gemi ruhsatına ek SUBİS'ten sezonluk <b>İzin Belgesi</b> düzenlenir.</li>
        <li><b>Uluslararası Sularda Avcılık İzni:</b> Açık denizde veya yabancı ülke karasularında avlanacak balıkçı gemilerinin (gırgır/trol/orkinos) izin dosyaları BSGM Avcılık ve Kontrol Dairesi onayına sunulur.</li>
        <li><b>Nakil / Menşe Belgesi:</b> Karaya çıkış noktalarından veya tesislerden sevk edilen 50 kg üzeri (veya tebliğ gereği zorunlu) ürünlerde düzenlenir.</li>
    </ul>
</div>

<!-- BÖLÜM 3 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 3 — DENİZLERDE VE İÇSULARDA AMATÖR AVCILIK (6/2 TEBLİĞ)</h1>

    <h2 class="section-title">3.1. Denizlerde Amatör Avcılık Kuralları (6/2 Tebliğ m. 16)</h2>
    <ul>
        <li><b>Olta ve İğne Sayısı:</b> Her bir olta takımındaki iğne sayısı <b>6 adedi geçmemek şartıyla en fazla 4 olta takımı</b> ve iğne sayısı <b>15 adedi geçmemek kaydıyla 1 adet çapari</b> kullanılabilir.</li>
        <li><b>Serpme Ağı:</b> Denizlerde serbesttir; kapalı iken yerden yüksekliği <b>3 m'yi geçemez</b> ve göz açıklığı <b>28 mm'den küçük olamaz</b>.</li>
        <li><b>Günlük Limit:</b> Kişi başı toplam <b>5 kg</b> (tek balık 5 kg'ı aşarsa 1 adet; adet sınırı olan türlerde adet esastır).</li>
        <li><b>Yasak Araçlar:</b> Çırpma/çarpma, bırakma olta, parakete, pinter, sepet, uzatma/trol/tırıvırı ağları, patlayıcı/zehirli maddeler yasaktır.</li>
        <li><b>Zıpkın / Sualtı Tüfeği:</b> Yalnızca <b>serbest dalışla (tüpsüz)</b>; gün batımından gün doğumuna <b>gece avı ve ışık</b> kullanımı, liman/barınak/plaj içi yasaktır. Amatör ürün <b>satılamaz</b>.</li>
    </ul>

    <table class="data-table">
        <thead>
            <tr><th style="width:28%;">Deniz Türü</th><th style="width:22%;">Asgari Boy</th><th style="width:22%;">Günlük Limit</th><th style="width:28%;">Özel Not</th></tr>
        </thead>
        <tbody>
            <tr><td><b>Hamsi / Sardalya</b></td><td>9 cm / 11 cm</td><td>5 kg</td><td>Boy altı yasak</td></tr>
            <tr><td><b>İstavrit / Mezgit / Barbun</b></td><td>13 cm</td><td>5 kg</td><td>Boy altı yasak</td></tr>
            <tr><td><b>Lüfer (Çinekop/Sarıkanat)</b></td><td>18 cm</td><td>5 kg</td><td>18 cm altı kesin yasak</td></tr>
            <tr><td><b>Palamut</b></td><td>25 cm</td><td>5 kg</td><td>15 Nis–15 Ağu dönemi dikkat</td></tr>
            <tr><td><b>Levrek / Çipura</b></td><td>25 cm / 20 cm</td><td>5 kg</td><td>Doğal stok koruması</td></tr>
            <tr><td><b>Kalkan</b></td><td>45 cm</td><td><b>1 adet</b></td><td><b>15 Nisan–15 Haziran yasak</b></td></tr>
            <tr><td><b>Mersin, Orfoz, Lahoz, Fok, Yunus</b></td><td colspan="3"><b>Avlanması ve alıkonulması YIL BOYU YASAK koruma türleri!</b></td></tr>
        </tbody>
    </table>

    <h2 class="section-title">3.2. İçsularda Amatör Avcılık Kuralları (6/2 Tebliğ m. 13)</h2>
    <ul>
        <li><b>Olta ve İğne Sayısı:</b> En fazla <b>4 olta takımı</b>, olta başına en fazla <b>3 iğne</b>. <b>Alabalık avında</b> en fazla <b>2 olta takımı</b> ve her oltada en fazla <b>2 iğne</b>! Akarsularda doğal yem yasak, sadece <b>yapay yem</b>.</li>
        <li><b>İçsularda Kesin Yasaklar:</b> Tırıvırı/paraşüt, her türlü ağ (yemlik uzatma hariç), <b>zıpkın/sualtı tüfeği</b>, parakete, pinter, sepet, çökertme, bırakma olta, çırpma ve çok iğneli küspe avlakta bulundurulamaz/kullanılamaz.</li>
    </ul>

    <table class="data-table">
        <thead>
            <tr><th style="width:26%;">İçsu Türü</th><th style="width:18%;">Asgari Boy</th><th style="width:20%;">Günlük Limit</th><th style="width:36%;">Sinop İli Yasak Dönemi (6/2)</th></tr>
        </thead>
        <tbody>
            <tr><td><b>Sazan</b></td><td>40 cm</td><td>5 adet</td><td><b>1 Nisan – 30 Haziran</b></td></tr>
            <tr><td><b>Yayın</b></td><td>90 cm</td><td>1 adet</td><td><b>1 Nisan – 30 Haziran</b></td></tr>
            <tr><td><b>Turna</b></td><td>40 cm</td><td>5 adet</td><td><b>15 Aralık – 31 Mart</b></td></tr>
            <tr><td><b>Sudak / Tatlısu Levreği</b></td><td>26 cm / 18 cm</td><td>10 adet / 5 kg</td><td><b>15 Mart – 30 Nisan</b></td></tr>
            <tr><td><b>Tatlısu Kefali (Kasna)</b></td><td>20 cm</td><td>5 kg</td><td><b>1 Nisan – 30 Haziran</b></td></tr>
            <tr><td><b>Doğal Alabalık</b></td><td>25 cm</td><td>3 adet</td><td><b>1 Ekim – 28 Şubat</b></td></tr>
            <tr><td><b>Gökkuşağı Alabalığı</b></td><td>Boy limiti yok</td><td>10 adet</td><td>Orman içi sular hariç serbest</td></tr>
        </tbody>
    </table>
</div>

<!-- BÖLÜM 4 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 4 — DENİZLERDE VE İÇSULARDA TİCARİ AVCILIK (6/1 TEBLİĞ)</h1>

    <h2 class="section-title">4.1. Denizlerde Ticari Avcılık ve Karadeniz / Sinop Kuralları</h2>
    <ul>
        <li><b>Genel Av Yasağı (Gırgır &amp; Dip Trolü):</b> Karadeniz'de <b>15 Nisan – 31 Ağustos</b> arası yasaktır (1 Eylül'de açılır).</li>
        <li><b>Derinlik &amp; Kıyı Mesafesi:</b> Gırgır <b>24 metreden sığ sularda</b> atılamaz; dip trolü kıyıdan <b>3 mil</b> içinde ve Sinop özel yasak sahalarında (<b>6/1 m. 7 &amp; m. 9</b>) tamamen yasaktır.</li>
        <li><b>Kalkan:</b> <b>15 Nisan – 15 Haziran</b> yasak; göz açıklığı en az <b>400 mm</b>, asgari boy <b>45 cm</b>.</li>
        <li><b>Algarna (Deniz Salyangozu):</b> <b>1 Mayıs – 31 Ağustos</b> yasak; kıyıdan 500 m ve gece avı yasak.</li>
        <li><b>Işıkla Avcılık, Hamsi Kotası &amp; BAGİS:</b> Karadeniz'de ışıkla avcılık yasaktır. Hamsi kotası, 12 m+ gemilerde aktif BAGİS ve günlük e-Seyir Defteri zorunludur.</li>
    </ul>

    <table class="data-table">
        <thead>
            <tr><th style="width:32%;">Karadeniz Ticari Tür</th><th style="width:18%;">Asgari Boy</th><th style="width:50%;">Kritik Tebliğ Kuralı (6/1)</th></tr>
        </thead>
        <tbody>
            <tr><td><b>Hamsi</b></td><td>9 cm</td><td>Kota + boy altı oran kontrolü (%15 tolerans)</td></tr>
            <tr><td><b>İstavrit / Mezgit / Barbun / Tekir</b></td><td>13 cm</td><td>Trol/uzatma göz açıklığı ve boy denetimi</td></tr>
            <tr><td><b>Lüfer / Palamut</b></td><td>18 cm / 25 cm</td><td>Palamut 15 Nis–14 Ağu yasak (15 Ağu çapari)</td></tr>
            <tr><td><b>Kalkan / Pisi</b></td><td>45 cm / 20 cm</td><td>Kalkan 15 Nis–15 Haz yasak, min. 400 mm ağ</td></tr>
            <tr><td><b>Kefal (Has / Altınbaş / Rus)</b></td><td>30 / 20 / 20 cm</td><td>Türe göre boy kontrolü</td></tr>
        </tbody>
    </table>

    <h2 class="section-title">4.2. İçsularda Ticari Avcılık Şartları (6/1 Tebliğ m. 35–44)</h2>
    <ul>
        <li><b>Kiralama &amp; Ruhsat:</b> Yalnızca kiralanmış avlak sahalarında, kiracı kooperatif/kişinin bildirdiği ruhsatlı balıkçılar ve içsu tekneleriyle yapılır.</li>
        <li><b>Sinop İçsu Ticari Yasağı (m. 37/1-c):</b> Sazangiller için <b>1 Nisan – 30 Haziran</b> arası tüm içsularda yasaktır.</li>
        <li><b>Misina Ağ Yasağı:</b> İçsularda <b>monofilament (tek katlı misina) ağların</b> bulundurulması ve kullanımı tamamen yasaktır.</li>
        <li><b>Kerevit / Kurbağa / Sülük:</b> Kerevit <b>1 Kasım – 30 Haziran</b> yasak (min. 10 cm); kurbağa/sülük özel izin ve kota şartına tabidir.</li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat — Kanun m. 23/a–b (m. 36/h) &amp; m. 24/a–b (m. 36/i)</div>
        <p>Yer, zaman, boy ve av aracı ihlallerinde <b>m. 36/h</b> (12–22 m gemide <b>x2</b>, &gt;22 m ve gırgırda <b>x3</b> katı); yasak dip trolünde <b>m. 36/i</b> uygulanır.</p>
    </div>
</div>

<!-- BÖLÜM 5 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 5 — AVCILIK DENETİMİ VE 1380 İPC SÜRECİ</h1>

    <h2 class="section-title">5.1. Denetim Yetkisi &amp; 5.2. 6 Adımlı Evrak ve Tahsilat Akışı</h2>
    <p><b>Yetkililer (Kanun m. 33–34):</b> İl/İlçe Tarım Kontrol Görevlileri, Sahil Güvenlik, Jandarma, Emniyet ve Belediye Zabıtası.</p>
    <ol>
        <li><b>Tespit / Zapt Tutanağı:</b> Koordinat, tarih/saat, kimlik-adres, gemi no, tür, boy ölçümü, miktar ve ihlal edilen <b>Kanun + Yönetmelik + Tebliğ</b> maddesi yazılır (imzalamazsa <i>"İmzadan imtina etmiştir"</i> şerhi).</li>
        <li><b>El Koyma Tutanağı:</b> Su ürünleri ve/veya istihsal vasıtasının cinsi, adedi, göz açıklığı ve yediemin kaydı yazılır.</li>
        <li><b>İPC Kararı:</b> Kanun m. 36 bendi, gemi boy/gırgır katsayısı ve <b>son 2 yılda tekerrür</b> (SUBİS'ten!) kontrol edilerek İl/İlçe Müdürü onayına sunulur.</li>
        <li><b>Tebligat (7201 s. Kanun):</b> Elden imza veya PTT iadeli taahhütlü / e-Tebligat. <b>Tüm süreler tebliğle başlar.</b></li>
        <li><b>İtiraz, %25 Peşin İndirim &amp; Tahsilat (5326 s. K. m. 17 &amp; m. 27):</b> <b>15 gün</b> içinde Sulh Ceza Hakimliğine itiraz; 15 gün içinde peşin ödemede <b>%25 (1/4) indirim</b>. Ödenmeyen kesinleşmiş cezalar <b>Vergi Dairesine</b> bildirilir.</li>
        <li><b>SUBİS Kaydı:</b> 2 yıl içinde tekerrürde <b>2 kat ceza</b> takibi için SUBİS'e işlenir.</li>
    </ol>

    <h2 class="section-title">5.3. El Konulan Ürünler &amp; 5.4. Sık Uygulanan İhlal Maddeleri</h2>
    <ul>
        <li><b>Canlı Ürünler:</b> Tutanakla derhal <b>suya iade</b>. <b>Ölü–Tüketime Uygun:</b> Muayene sonrası <b>satış/bağış</b>. <b>Bozulmuş:</b> Tutanakla <b>imha</b>.</li>
        <li><b>Yasak Av Araçları (Misina ağ, elektroşok):</b> Mülkiyeti kamuya geçirilip kesinleşince komisyonca <b>imha</b>; diğerleri <b>Milli Emlakça</b> tasfiye edilir.</li>
    </ul>

    <table class="data-table">
        <thead>
            <tr><th style="width:20%;">Ceza Mad.</th><th style="width:14%;">Kanun</th><th style="width:42%;">İhlal Konusu</th><th style="width:24%;">Önemli Not</th></tr>
        </thead>
        <tbody>
            <tr><td><b>m. 36/a-1,2,3</b></td><td>m. 3</td><td>Ruhsatsız kişi/gemi veya ruhsat göstermeme</td><td>Gemi ruhsatsızsa ağır İPC</td></tr>
            <tr><td><b>m. 36/a-5</b></td><td>m. 3/7</td><td>Amatör avcılık kurallarına aykırılık (6/2)</td><td>Satış yasağı &amp; boy/miktar</td></tr>
            <tr><td><b>m. 36/d / e</b></td><td>m. 19 / 20</td><td>Patlayıcı/elektrikle avcılık • Sulara kirlilik</td><td>Ağır İPC + Adli ihbar</td></tr>
            <tr><td><b>m. 36/h / i</b></td><td>m. 23 / 24</td><td>Yasak yer/zaman/boy/araç • Dip trolü</td><td>12-22m (x2), &gt;22m (x3)</td></tr>
            <tr><td><b>m. 36/j / l</b></td><td>m. 25 / 28</td><td>Yasak ürün nakil/satış • Denetimi engelleme</td><td>Ürünlere el konulur</td></tr>
        </tbody>
    </table>
</div>

<!-- BÖLÜM 6 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 6 — SU ÜRÜNLERİ YETİŞTİRİCİLİĞİ, ÇED VE TEKNİK ELEMAN</h1>

    <h2 class="section-title">6.1. Yeni Tesis Kurulumu ve ÇED Kapasite Eşikleri</h2>
    <ol>
        <li><b>Ön İzin → Saha İncelemesi &amp; Kurum Görüşleri:</b> DSİ, Çevre Şehircilik (ÇED), Liman Başkanlığı, Kültür ve Turizm, Milli Emlak / Orman uygun görüşleri toplanır.</li>
        <li><b>ÇED Yönetmeliği Kapasite Eşikleri:</b>
            <ul>
                <li><b>30 ton/yıl altı:</b> ÇED Kapsam Dışı / Muafiyet.</li>
                <li><b>30 – 1.000 ton/yıl arası:</b> EK-2 (<i>ÇED Gerekli Değildir</i> kararı).</li>
                <li><b>1.000 ton/yıl ve üzeri:</b> EK-1 (<i>ÇED Olumlu</i> kararı zorunlu).</li>
            </ul>
        </li>
        <li><b>Kesin Proje → Kira Sözleşmesi → Yetiştiricilik Belgesi:</b> Onaylı proje ile su/kara alanı kiralanır; tesis projeye uygun kurulunca belge düzenlenip SÜBS'e işlenir.</li>
    </ol>

    <h2 class="section-title">6.2. Teknik Eleman İstihdamı, Canlı Materyal İthalatı &amp; Denetim</h2>
    <ul>
        <li><b>Teknik Eleman İstihdamı Denetimi:</b> Yetiştiricilik Yönetmeliği gereği belirlenen kapasite üzerindeki tesislerde <b>Su Ürünleri Mühendisi / Ziraat Mühendisi (Su Ürünleri) / Veteriner Hekim</b> istihdamı zorunludur; sözleşme ve SGK hizmet dökümleri denetlenir!</li>
        <li><b>Canlı Materyal (Yumurta / Yavru / Damızlık) İthalat &amp; Nakil İzni:</b> BSGM Yetiştiricilik Dairesi ön izni + GKGM Veteriner Sağlık Sertifikası ve karantina kontrolü birlikte yürütülür.</li>
        <li><b>Kuluçkahane, Devir, Kira &amp; Sağlık:</b> Onaysız devir/kapasite artışı yapılamaz; yıllık kira tahakkukları, pasif tesis iptalleri, balık hastalıkları (Hayvan Sağlığı Şubesi koord.) ve ilaç arınma süreleri (NKİP) denetlenir (<b>Kanun m. 13 &amp; m. 36/c</b>).</li>
    </ul>
</div>

<!-- BÖLÜM 7 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 7 — DESTEKLEMELER, ÖTV'SİZ YAKIT VE KREDİLER</h1>

    <h2 class="section-title">7.1. Küçük Ölçekli Balıkçılık &amp; Kadın Balıkçı Ek Desteği</h2>
    <ul>
        <li><b>Kapsam:</b> Denizlerde <b>12 m altı</b> (11,99 m dahil) ve <b>içsulardaki tüm</b> aktif/vizeli balıkçı gemileri yararlanır.</li>
        <li><b>Kadın Balıkçı Ek Desteği:</b> Geminin sahibi/ortağı kadın balıkçı ise destekleme tutarı mevzuat oranında (<b>%25–35</b>) artırımlı ödenir.</li>
        <li><b>Şartlar:</b> Güncel SUBİS ruhsatı &amp; vizesi, başvuru dilekçesi ve <b>Balıkçı Anketi</b> doldurulması zorunludur.</li>
    </ul>

    <h2 class="section-title">7.2. Yetiştiricilik Destekleri &amp; 7.3. ÖTV'siz Yakıt / Ziraat Kredileri</h2>
    <ul>
        <li><b>Yetiştiricilik Desteklemeleri:</b> e-Fatura/müstahsil, sevk irsaliyesi, SÜBS hasat kayıtları ve <b>yerinde hasat tespit tutanağı</b> ile İcmal-1/2/3 süreçleri yürütülür.</li>
        <li><b>ÖTV'siz Yakıt:</b> Balıkçı gemilerinin ÖTV'siz akaryakıt alabilmesi için SUBİS'te aktif ruhsat/vize teyidi ve Liman Başkanlığı koordinasyonu sağlanır.</li>
        <li><b>Ziraat Bankası Sübvansiyonlu Kredi / IPARD / KKYDP:</b> Yatırım/işletme kredisi veya hibe başvurularında şube teknik personelince <b>uygunluk / keşif ve proje inceleme raporu</b> düzenlenir.</li>
    </ul>
</div>

<!-- BÖLÜM 8 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 8 — KAYNAK YÖNETİMİ, İMAR/HES GÖRÜŞÜ VE ACİL MÜDAHALE</h1>

    <h2 class="section-title">8.1. Avlak Kiralama, Stok Tespiti &amp; 8.2. Balıklandırma / İmar-HES Görüşü</h2>
    <ul>
        <li><b>Avlak Kiralama &amp; Stok Tespiti (Kanun m. 4):</b> Göl/baraj/akarsular öncelikle bölge <b>Su Ürünleri Kooperatiflerine</b> pazarlık usulüyle kiralanır; TAGEM/SUMAE koordinasyonunda stok tespitiyle yıllık kota ve kira belirlenir.</li>
        <li><b>Balıklandırma:</b> Tahsis edilen yavrular su sıcaklığı adaptasyonuyla salınır; koordinat ve adetle <b>Balıklandırma Tutanağı</b> tutulup SUBİS'e işlenir.</li>
        <li><b>İmar Planı, Kıyı Yapıları ve HES / Baraj Projelerinde Kurum Görüşü:</b> İlde yapılacak marina, kıyı dolgusu, taş ocağı, HES, regülatör veya imar planlarında su ürünleri stokları, balık geçidi ve istihsal sahalarına etkisi incelenerek resmi <b>Teknik Kurum Görüşü</b> hazırlanır.</li>
    </ul>

    <h2 class="section-title">8.3. Toplu Balık Ölümleri ve Su Kirliliğinde Acil Müdahale</h2>
    <ol>
        <li><b>Aynı Gün İntikal:</b> Gecikmeden olay yerine gidilir; deşarj, su rengi/kokusu fotoğraflanır.</li>
        <li><b>Sahada Anlık Ölçüm:</b> Çözünmüş Oksijen (mg/L), Sıcaklık (°C), pH ve İletkenlik ölçülüp tutanağa yazılır.</li>
        <li><b>Su &amp; Balık Numunesi:</b> Memba (üst), deşarj ve mansap (alt) su numuneleri + <b>yeni ölmüş/can çekişen</b> (kokuşmamış) balıklar soğuk zincirle <b>Veteriner Kontrol Enstitüsü / Laboratuvara</b> gönderilir.</li>
        <li><b>Bildirim:</b> Çevre İl Müd., DSİ ve gerekirse Savcılığa bildirilir; failde <b>Kanun m. 20 &amp; m. 36/e</b> uygulanır.</li>
    </ol>
</div>

<!-- BÖLÜM 9 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 9 — BARINAKLAR, STOK SAYIMI, IUU, CITES VE BİLİMSEL İZİNLER</h1>

    <h2 class="section-title">9.1. Balıkçı Barınakları ve Karaya Çıkış Noktaları</h2>
    <ul>
        <li>Barınak kiralamalarında öncelik kooperatiflerdedir; yılda en az 2 kez amaç dışı kullanım (yat işgali), hijyen/buzhane, atık ve güvenlik kontrolü yapılıp <b>Barınak Denetim Formu</b> düzenlenir.</li>
        <li>Ticari ürünler yalnızca ilan edilmiş <b>Karaya Çıkış Noktalarından</b> çıkarılır; satış yerlerinde asgari boy ve belge denetimi yapılır.</li>
    </ul>

    <h2 class="section-title">9.2. Soğuk Hava Deposu Stok Sayımı &amp; 9.3. IUU, CITES, Hayalet Ağ, Bilimsel İzin</h2>
    <ul>
        <li><b>Soğuk Hava Stok Sayımı:</b> <b>15 Nisan</b> yasağı öncesi soğuk hava depolarındaki balıklar yerinde tartılıp <b>Stok Tespit Tutanağı</b> düzenlenir (belgesiz yasak dönem satışına <b>m. 25 &amp; m. 36/j</b>).</li>
        <li><b>Av Sertifikası (IUU):</b> İhracat öncesi SUBİS, e-Seyir ve karaya çıkış kayıtları doğrulanarak yasal avcılık sertifikası onaylanır.</li>
        <li><b>CITES &amp; Hayalet Ağ:</b> Mersin havyarı/sülük CITES kontrolü; deniz/içsularda terkedilmiş hayalet ağ temizliği ve istilacı tür bildirimleri yürütülür.</li>
        <li><b>Bilimsel Amaçlı Avcılık İzinleri (Kanun m. 29):</b> Üniversite/Enstitü numune izinleri takip edilir; izin şartına uymayana <b>m. 36/m</b> uygulanır.</li>
    </ul>
</div>

<!-- BÖLÜM 10 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 10 — RESMİ FORMLAR, TUTANAKLAR VE EKLERİ REHBERİ</h1>
    <p>Şube personelinin sahada ve büroda düzenlediği <b>14 temel resmi form ve tutanak</b> ile zorunlu ekleri aşağıda özetlenmiştir (1–6 arası formlar doğrudan <b>BSÜSY &rarr; 1380 Sayılı Yasa İhlalleri</b> menüsünden hazırlanıp yazdırılabilir):</p>

    <table class="data-table">
        <thead>
            <tr><th style="width:30%;">Resmi Form / Tutanak</th><th style="width:42%;">Ne Zaman Düzenlenir?</th><th style="width:28%;">Zorunlu Ekler / Kayıt</th></tr>
        </thead>
        <tbody>
            <tr><td><b>1. Su Ürünleri Denetim Formu</b><br/>(BSÜSY / SUBİS)</td><td>Her rutin/ihbar deniz, içsu, barınak, karaya çıkış, nakil ve satış yeri denetiminde</td><td>Görevli imzaları, koordinat/adres, SUBİS girişi</td></tr>
            <tr><td><b>2. Tespit / Zapt Tutanağı</b><br/>(BSÜSY Formlar)</td><td>1380 SK, Yönetmelik veya 6/1–6/2 Tebliğ ihlali tespit edildiğinde (müteselsil numaralı)</td><td>Kimlik/gemi no, boy ölçümü, fotoğraf, 2 görevli imzası</td></tr>
            <tr><td><b>3. El Koyma / Yediemin Tutanağı</b><br/>(BSÜSY Formlar)</td><td>Yasak su ürününe ve/veya av aracına (ağ, zıpkın, elektroşok, tekne) el konulduğunda</td><td>Cins, adet, göz açıklığı, yediemin teslim imzası</td></tr>
            <tr><td><b>4. İdari Para Cezası (İPC) Kararı</b><br/>(BSÜSY Formlar)</td><td>Tespit edilen her 1380 m. 36 kabahatinde (gemi boy katsayısı + SUBİS tekerrür kontrollü)</td><td>Tespit tutanağı + İl/İlçe Müdürü onayı</td></tr>
            <tr><td><b>5. Tebliğ–Tebellüğ / 7201 Mazbata</b><br/>(BSÜSY Formlar)</td><td>İPC Kararının faile bildirilmesinde (15 gün itiraz ve %25 peşin indirim başlangıcı)</td><td>İmzalı tebliğ belgesi veya PTT/e-Tebligat mazbatası</td></tr>
            <tr><td><b>6. Mülkiyetin Kamuya Geçirilmesi &amp; Tasfiye/İmha/İade Tutanağı</b></td><td>El konulan canlı ürünün suya iadesi, ölü ürünün satış/bağış/imhası, av aracı tasfiyesinde</td><td>El koyma tutanağı, veteriner raporu, komisyon imzası</td></tr>
            <tr><td><b>7. C. Savcılığı Suç Duyurusu</b></td><td>Patlayıcı/elektrik (m. 19), ağır kirlilik (m. 20), görevliye mukavemet/sahtecilik</td><td>Tüm tutanaklar, numune/analiz raporu, kolluk evrakı</td></tr>
            <tr><td><b>8. Ruhsat &amp; Vize Başvuru Formları</b></td><td>Gerçek kişi, balıkçı gemisi (devir/vize/tadilat) ve amatör/misafir belge işlemlerinde</td><td>Kimlik, Bağlama Kütüğü, noter satışı, Döner Sermaye</td></tr>
            <tr><td><b>9. Nakil / Menşe Belgesi</b></td><td>Karaya çıkış noktası veya yetiştiricilik tesisinden 50 kg+ (veya zorunlu) ürün sevkinde</td><td>SUBİS kaydı, fatura/irsaliye, araç plaka bilgisi</td></tr>
            <tr><td><b>10. Soğuk Hava Stok Tespit Tutanağı</b></td><td>15 Nisan genel av yasağı öncesi soğuk hava depolarındaki balık stoklarının sayımında</td><td>Tür/kg tartım listesi, işletme yetkilisi imzası</td></tr>
            <tr><td><b>11. Yetiştiricilik Saha, Tesis Denetim &amp; Hasat Tutanağı</b></td><td>Ön izin saha keşfi, yılda 2 kez tesis denetimi ve destekleme hasat tespitlerinde</td><td>Koordinat, ÇED, teknik eleman SGK, fatura/İcmal</td></tr>
            <tr><td><b>12. Balıkçı Barınağı Denetim Formu</b></td><td>Yılda en az 2 kez barınak kiralama, hijyen, amaç dışı kullanım ve güvenlik denetiminde</td><td>Kooperatif yetkilisi imzası, fotoğraf, eksiklik ihtarı</td></tr>
            <tr><td><b>13. Balık Ölümü &amp; Numune Tutanağı</b></td><td>Toplu balık ölümü ve su kirliliği ihbarlarında sahadan su ve balık numunesi alındığında</td><td>O2/pH/sıcaklık ölçümü, mühür no, Enstitü sevk yazısı</td></tr>
            <tr><td><b>14. Balıklandırma, IUU Av Sertifikası &amp; Kooperatif Temsilci Raporu</b></td><td>Yavru balık salımı, ihracat IUU doğrulaması ve kooperatif genel kurul görevlerinde</td><td>Koordinat/adet tutanağı, e-Seyir çıktısı, genel kurul zaptı</td></tr>
        </tbody>
    </table>

    <div class="note-box">
        <div class="note-box-title">İmza İmtina ve Evrak Altın Kuralı</div>
        <p>İhlali yapan kişi tutanağı imzalamaktan kaçınırsa mutlaka <i>"İmzadan imtina etmiştir"</i> şerhi yazılarak en az <b>2 kontrol görevlisi</b> (varsa kolluk) tarafından imzalanır; karar <b>7201 s. Tebligat Kanunu</b> uyarınca tebliğ edilir.</p>
    </div>
</div>

<!-- BÖLÜM 11 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 11 — KOOPERATİFLER, YILLIK TAKVİM VE İLK HAFTA LİSTESİ</h1>

    <h2 class="section-title">11.1. Kooperatifler, Döner Sermaye, SUBİS &amp; 11.2. Dış Kurumlar</h2>
    <ul>
        <li><b>Kooperatifler:</b> 1163 s. Kanun kapsamında kuruluş, KOOPBİS ve genel kurullarda <b>Bakanlık Temsilcisi</b> görevlendirmesi.</li>
        <li><b>Döner Sermaye &amp; Yazışmalar:</b> Güncel yıl birim fiyat tarifesi makbuzları, SUBİS/SÜBS, TÜİK istatistikleri ve CİMER/EBYS (süresinde yanıt).</li>
        <li><b>Dış Kurum Koordinasyonu:</b> Sahil Güvenlik/Jandarma (denetim), Liman Bşk. (gemi/yakıt), DSİ/Milli Emlak (kira), Çevre İl Müd. (ÇED/kirlilik), Vergi Dairesi (İPC tahsilatı), Belediye Zabıtası (hal/tezgah).</li>
    </ul>

    <h2 class="section-title">11.3. Ay Ay Yıllık Şube İş Takvimi (Sinop / Karadeniz)</h2>
    <table class="data-table">
        <thead>
            <tr><th style="width:24%;">Dönem</th><th style="width:76%;">Öne Çıkan Şube İşlemleri</th></tr>
        </thead>
        <tbody>
            <tr><td><b>Ocak – Şubat</b></td><td>Yeni yıl İPC (YDO) güncellemesi, yıllık istatistik/brifing, tesis denetimleri</td></tr>
            <tr><td><b>Mart – Nisan</b></td><td><b>1 Nisan</b> Sinop içsu sazan/yayın yasağı • <b>15 Nisan</b> gırgır/trol/kalkan yasağı &amp; <b>soğuk hava stok sayımı</b></td></tr>
            <tr><td><b>Mayıs – Haziran</b></td><td><b>1 Mayıs</b> algarna yasağı • İçsu/barınak denetimleri • <b>15 Haz</b> kalkan, <b>30 Haz</b> içsu yasağı biter</td></tr>
            <tr><td><b>Temmuz – Ağustos</b></td><td>Balıklandırma (yavru salımı) • <b>15 Ağustos</b> palamut çapari • Sezon öncesi gemi vize/izin yoğunluğu</td></tr>
            <tr><td><b>Eylül – Ekim</b></td><td><b>1 Eylül</b> deniz av sezonu açılır • Karaya çıkış/boy/BAGİS/e-Seyir yoğun denetimleri • <b>1 Eki</b> doğal alabalık yasağı</td></tr>
            <tr><td><b>Kasım – Aralık</b></td><td>Küçük ölçekli balıkçılık &amp; yetiştiricilik destekleme icmalleri • Yıl sonu kira/tahsilat/SUBİS kapanışı</td></tr>
        </tbody>
    </table>

    <h2 class="section-title">11.4. Yeni Başlayan Personel İlk Hafta Kontrol Listesi</h2>
    <ol>
        <li><b>EBYS, SUBİS &amp; SÜBS Yetkileri:</b> Şube Müdürü onayıyla kullanıcı hesapları açtırılır.</li>
        <li><b>Kontrol Görevlisi Kimliği:</b> 1380 s. Kanun denetim kimlik kartı başvurusu yapılır.</li>
        <li><b>Mevzuat &amp; El Kitabı:</b> 1380 Kanun (m. 3, 13, 19–25, 29, 33, 36), 6/1 &amp; 6/2 Tebliğ ve güncel <b>İPC El Kitabı</b> incelenir.</li>
        <li><b>Saha Tanıma &amp; BSÜSY:</b> Deneyimli ekiple barınaklar, karaya çıkış noktaları ve tesisler gezilir; BSÜSY yetkileri tanımlanır.</li>
    </ol>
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
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={os.path.abspath(out_raw_pdf)}",
        file_url,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
    try:
        os.remove(html_path)
    except OSError:
        pass


def build_single_pdf(out_path: str, width_pt: float, height_pt: float, scale: float, title_meta: str, pad_multiple_of_4: bool = False):
    os.makedirs(DOCS_DIR, exist_ok=True)
    raw_pdf = out_path + ".raw.pdf"
    render_html_via_chrome(HTML_BODY, make_css(1.0), raw_pdf)

    raw_doc = fitz.open(raw_pdf)
    doc = fitz.open()
    for p_idx in range(len(raw_doc)):
        pg = doc.new_page(width=width_pt, height=height_pt)
        pg.show_pdf_page(fitz.Rect(0, 0, width_pt, height_pt), raw_doc, p_idx)
    raw_doc.close()

    mx = round(21 * scale)
    mt = round(25 * scale)
    mb = round(25 * scale)

    # Tel dikiş (saddle-stitch) için toplam sayfa sayısını 4'ün katına tamamla (arka kapak son sayfa olacak!)
    if pad_multiple_of_4:
        # Şu anki içerik + 1 arka kapak = len(doc) + 1; 4'ün katı olması için eksik kadar not sayfası ekle
        rem = (len(doc) + 1) % 4
        if rem != 0:
            needed = 4 - rem
            for _ in range(needed):
                note_pg = doc.new_page(width=width_pt, height=height_pt)
                note_pg.insert_font(fontname="arb", fontfile=os.path.join(FONT_DIR, "arialbd.ttf"))
                note_pg.insert_textbox(
                    fitz.Rect(mx, mt + 8, width_pt - mx, mt + 28),
                    "NOTLAR",
                    fontname="arb",
                    fontsize=round(10 * scale, 1),
                    color=(13 / 255, 59 / 255, 102 / 255),
                    align=0,
                )
                y_line = mt + round(34 * scale)
                step = round(22 * scale)
                while y_line < height_pt - mb - 10:
                    note_pg.draw_line(
                        fitz.Point(mx, y_line),
                        fitz.Point(width_pt - mx, y_line),
                        color=(0.82, 0.86, 0.90),
                        width=0.5,
                    )
                    y_line += step

    # Tertemiz Arka Kapak / Künye (her zaman son sayfa!)
    back = doc.new_page(width=width_pt, height=height_pt)
    back.insert_font(fontname="ar", fontfile=os.path.join(FONT_DIR, "arial.ttf"))
    back.insert_font(fontname="arb", fontfile=os.path.join(FONT_DIR, "arialbd.ttf"))
    N_COL = (13 / 255, 59 / 255, 102 / 255)
    D_COL = (15 / 255, 23 / 255, 42 / 255)
    M_COL = (71 / 255, 85 / 255, 105 / 255)
    L_BG = (248 / 255, 250 / 255, 252 / 255)
    W_COL = (1, 1, 1)

    bx = round(22 * scale)
    by1 = round(height_pt * 0.22)
    by2 = round(height_pt * 0.78)
    back.draw_rect(fitz.Rect(bx, by1, width_pt - bx, by2), fill=L_BG, color=N_COL, width=1.6)
    back.insert_textbox(fitz.Rect(bx + 10, by1 + round(22 * scale), width_pt - bx - 10, by1 + round(44 * scale)),
                        "Sinop İl Tarım ve Orman Müdürlüğü", fontname="arb", fontsize=round(10.5 * scale, 1), color=N_COL, align=1)
    back.insert_textbox(fitz.Rect(bx + 10, by1 + round(42 * scale), width_pt - bx - 10, by1 + round(62 * scale)),
                        "Balıkçılık ve Su Ürünleri Şube Müdürlüğü", fontname="ar", fontsize=round(9.2 * scale, 1), color=M_COL, align=1)

    lbl_y1 = by1 + round(78 * scale)
    lbl_y2 = lbl_y1 + round(24 * scale)
    back.draw_rect(fitz.Rect(bx + round(26 * scale), lbl_y1, width_pt - bx - round(26 * scale), lbl_y2), fill=N_COL, color=None)
    back.insert_textbox(fitz.Rect(bx + round(26 * scale), lbl_y1 + round(6 * scale), width_pt - bx - round(26 * scale), lbl_y2),
                        "HAZIRLAYAN VE DERLEYEN", fontname="arb", fontsize=round(9.0 * scale, 1), color=W_COL, align=1)

    p1_y = lbl_y2 + round(18 * scale)
    back.insert_textbox(fitz.Rect(bx + 10, p1_y, width_pt - bx - 10, p1_y + round(22 * scale)),
                        "Balıkçılık ve Su Ürünleri Şube Müdürü – Ümit YILDIRIM", fontname="arb", fontsize=round(8.8 * scale, 1), color=D_COL, align=1)
    p2_y = p1_y + round(22 * scale)
    back.insert_textbox(fitz.Rect(bx + 10, p2_y, width_pt - bx - 10, p2_y + round(22 * scale)),
                        "Su Ürünleri Mühendisi – Bahadır ŞENOĞLU", fontname="arb", fontsize=round(8.8 * scale, 1), color=D_COL, align=1)

    foot_y = by2 - round(28 * scale)
    back.draw_line(fitz.Point(bx + 18, foot_y - 6), fitz.Point(width_pt - bx - 18, foot_y - 6), color=(0.8, 0.84, 0.88), width=0.6)
    back.insert_textbox(fitz.Rect(bx + 10, foot_y, width_pt - bx - 10, foot_y + round(18 * scale)),
                        "T.C. SİNOP VALİLİĞİ • İL TARIM VE ORMAN MÜDÜRLÜĞÜ", fontname="arb", fontsize=round(7.6 * scale, 1), color=M_COL, align=1)

    total_pages = len(doc)
    font_reg = fitz.Font(fontfile=os.path.join(FONT_DIR, "arial.ttf"))
    font_bold = fitz.Font(fontfile=os.path.join(FONT_DIR, "arialbd.ttf"))
    hdr_fs = round(6.5 * scale, 1)
    ftr_fs = round(6.9 * scale, 1)

    for i, page in enumerate(doc):
        if i == 0 or i == total_pages - 1:
            continue
        page.insert_font(fontname="ar", fontfile=os.path.join(FONT_DIR, "arial.ttf"))
        page.insert_font(fontname="arb", fontfile=os.path.join(FONT_DIR, "arialbd.ttf"))

        y_top = round(15 * scale)
        page.draw_line(fitz.Point(mx, y_top + 3), fitz.Point(width_pt - mx, y_top + 3), color=(0.8, 0.84, 0.88), width=0.5)
        page.insert_text(fitz.Point(mx, y_top), "Sinop İl Tarım ve Orman Müdürlüğü", fontname="ar", fontsize=hdr_fs, color=(0.39, 0.45, 0.55))
        right_txt = "Şube İşlemleri El Kitabı"
        rw = font_bold.text_length(right_txt, fontsize=hdr_fs)
        page.insert_text(fitz.Point(width_pt - mx - rw, y_top), right_txt, fontname="arb", fontsize=hdr_fs, color=(0.05, 0.23, 0.4))

        y_bot = height_pt - round(11 * scale)
        page.draw_line(fitz.Point(mx, y_bot - 8), fitz.Point(width_pt - mx, y_bot - 8), color=(0.8, 0.84, 0.88), width=0.5)
        p_txt = f"{i + 1} / {total_pages}"
        pw = font_reg.text_length(p_txt, fontsize=ftr_fs)
        page.insert_text(fitz.Point((width_pt - pw) / 2, y_bot), p_txt, fontname="ar", fontsize=ftr_fs, color=(0.39, 0.45, 0.55))

    doc.set_metadata({
        "title": title_meta,
        "author": "Ümit YILDIRIM, Bahadır ŞENOĞLU — Sinop İl Tarım ve Orman Müdürlüğü",
        "subject": "Balıkçılık ve Su Ürünleri Şube Müdürlüğü Kapsamlı Görev, Formlar ve Mevzuat Rehberi",
    })

    doc.save(out_path, deflate=True)
    doc.close()
    if os.path.exists(raw_pdf):
        try:
            os.remove(raw_pdf)
        except Exception:
            pass
    print(f"Generated {out_path} ({total_pages} pages, {width_pt:.1f}x{height_pt:.1f} pt)")
    return total_pages


def build_spread_booklet(src_pdf_path: str, out_pdf_path: str, sheet_w: float, sheet_h: float, title_meta: str):
    """
    Tek sayfa sıralı (4'ün katı) PDF'i tel dikişli (saddle-stitch) yan yana 2 sayfa baskı kitapçığına çevirir.
    Örn: 20 sayfa → 10 yatay yaprak:
      Yaprak 1 (Ön): [20, 1], Yaprak 2 (Arka): [2, 19], Yaprak 3 (Ön): [18, 3], ...
    """
    src = fitz.open(src_pdf_path)
    n = len(src)
    assert n % 4 == 0, f"Saddle-stitch requires multiple of 4 pages, got {n}"

    out = fitz.open()
    half_w = sheet_w / 2.0

    # Saddle-stitch imposition order
    pairs = []
    left_front = n - 1
    right_front = 0
    for s in range(n // 2):
        if s % 2 == 0:
            # Ön yüz: [son, ilk]
            pairs.append((left_front, right_front))
            left_front -= 1
            right_front += 1
        else:
            # Arka yüz: [ilk, son]
            pairs.append((right_front, left_front))
            right_front += 1
            left_front -= 1

    for l_idx, r_idx in pairs:
        pg = out.new_page(width=sheet_w, height=sheet_h)
        pg.show_pdf_page(fitz.Rect(0, 0, half_w, sheet_h), src, l_idx)
        pg.show_pdf_page(fitz.Rect(half_w, 0, sheet_w, sheet_h), src, r_idx)
        # Ortadan ince katlama kılavuz çizgisi (çok hafif gri)
        pg.draw_line(fitz.Point(half_w, 0), fitz.Point(half_w, sheet_h), color=(0.88, 0.90, 0.92), width=0.4)

    out.set_metadata({
        "title": title_meta,
        "author": "Ümit YILDIRIM, Bahadır ŞENOĞLU — Sinop İl Tarım ve Orman Müdürlüğü",
        "subject": "Tel Dikişli Baskı Kitapçığı",
    })
    out.save(out_pdf_path, deflate=True)
    out.close()
    src.close()
    print(f"Generated spread booklet {out_pdf_path} ({len(pairs)} sheets, {sheet_w:.1f}x{sheet_h:.1f} pt)")


SLIDES_DATA = [
    {
        "type": "cover",
        "title": "ŞUBE İŞLEMLERİ EL KİTABI",
        "subtitle": "BSGM Yapısı • Ruhsat • 6/1 & 6/2 Avcılık • 1380 İPC & 14 Form • Yetiştiricilik • Desteklemeler",
        "org1": "T.C. SİNOP VALİLİĞİ",
        "org2": "İl Tarım ve Orman Müdürlüğü — Balıkçılık ve Su Ürünleri Şube Müdürlüğü",
        "credits": [
            "HAZIRLAYAN VE DERLEYEN",
            "Balıkçılık ve Su Ürünleri Şube Müdürü – Ümit YILDIRIM",
            "Su Ürünleri Mühendisi – Bahadır ŞENOĞLU",
        ],
    },
    {
        "type": "content",
        "badge": "BÖLÜM 1 • BSGM & BAKANLIK KESİŞİMLERİ",
        "title": "BSGM 5 Daire Başkanlığı ve Diğer Genel Müdürlükler",
        "bullets": [
            "BSGM 5 Daire: 1) Avcılık & Kontrol • 2) Yetiştiricilik • 3) Kaynak Yönetimi & Barınaklar • 4) İstatistik/SUBİS • 5) İdari İşler.",
            "GKGM (Gıda ve Kontrol): İşleme/satış hijyeni (5996), yem, balık hastalıkları, Ulusal Kalıntı İzleme (NKİP), ihracat sağlık sertifikası.",
            "TRGM (Tarım Reformu): Su ürünleri kooperatifleri/birlikleri, ulusal desteklemeler, KKYDP/IPARD, sulama göletleri.",
            "DKMP (Doğa Koruma): Milli/tabiat parkı ve sulak alan statüleri (Sinop Sarıkum Gölü!), endemik tür izinleri.",
            "TAGEM & SYGM/DSİ: SUMAE/SAREM ile stok tespiti & balıklandırma • DSİ ile su tahsisi ve baraj/gölet kiralama.",
        ],
        "law": "Dayanak: Tarım ve Orman Bakanlığı Merkez & Taşra Teşkilatı Görev Yönergesi • 1380 s. Su Ürünleri Kanunu.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 2 • RUHSATLANDIRMA (SUBİS)",
        "title": "Gerçek Kişi, Balıkçı Gemisi, Amatör ve Uluslararası İzinler",
        "bullets": [
            "Gerçek Kişi Ruhsatı: T.C. vatandaşı, 18 yaş+ (küçükler noter veli muvafakati), 5 yıl geçerli. Yabancılar ticari avcılık yapamaz (m. 21).",
            "Balıkçı Gemisi: Denizlerde yeni ruhsat kapalıdır (yedek hak hariç). Devirde Bağlama Kütüğü, noter satışı ve eski ruhsat aslı gerekir.",
            "Vize & BAGİS: Gemi ruhsatları 2 yılda bir vize edilir (iptal riski!). 12 m+ tüm gemilerde BAGİS zorunludur (6/1 m. 46).",
            "Amatör / Misafir Belge: T.C. vatandaşına 5 yıl, yabancıya 2 yıl. Özel izinler (gırgır, trol, algarna, kum midyesi) SUBİS'ten verilir.",
            "Uluslararası Sularda Avcılık: Açık deniz veya yabancı ülke sularında avlanacak gemilerin dosyaları BSGM onayına sunulur.",
        ],
        "law": "1380 s. Kanun m. 3 (m. 36/a-1, 2, 3) & m. 21 (m. 36/f) • Su Ürünleri Yönetmeliği m. 4–6.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 3 • AMATÖR AVCILIK (DENİZ)",
        "title": "Denizlerde Amatör Avcılık Kuralları (6/2 Tebliğ m. 16)",
        "bullets": [
            "Olta & İğne: Her oltada en fazla 6 iğne olmak üzere en fazla 4 olta takımı + en fazla 15 iğneli 1 adet çapari.",
            "Serpme Ağı: Denizlerde serbest; kapalı yerden yüksekliği max 3 m, göz açıklığı min. 28 mm olmalıdır.",
            "Günlük Limit: Kişi başı toplam max 5 kg (tek balık 5 kg'ı geçerse 1 adet). Kalkan: max 1 adet (45 cm, 15 Nis–15 Haz yasak).",
            "Asgari Boylar: Hamsi 9, İstavrit/Mezgit/Barbun 13, Lüfer 18, Çipura 20, Palamut/Levrek 25, Kalkan 45 cm.",
            "Zıpkın: Yalnızca tüpsüz serbest dalış! Gece avı, ışık kaynağı ve liman/barınak/plaj içi yasaktır. Satış kesinlikle yasaktır.",
        ],
        "law": "6/2 Amatör Tebliğ m. 16 & Kanun m. 3/7 (m. 36/a-5) • Mersin, Orfoz, Lahoz, Fok, Yunus avı YIL BOYU YASAKTIR.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 3 • AMATÖR AVCILIK (İÇSU)",
        "title": "İçsularda Amatör Avcılık & Sinop Yasak Dönemleri (6/2 m. 13)",
        "bullets": [
            "Olta & İğne: En fazla 4 olta takımı, olta başına en fazla 3 iğne. Alabalıkta en fazla 2 olta, her oltada en fazla 2 iğne!",
            "Alabalıkta Yem: Akarsularda doğal yem yasaktır, yalnızca yapay yem kullanılabilir.",
            "Kesin Yasak Araçlar: Tırıvırı/paraşüt, her türlü ağ (yemlik hariç), zıpkın/sualtı tüfeği, parakete, pinter, sepet, çökertme ve küspe.",
            "Sinop İçsu Yasakları: Sazan (40 cm, 5 ad.), Yayın (90 cm, 1 ad.), Tatlısu Kefali (20 cm) → 1 Nisan – 30 Haziran yasak!",
            "Diğer Türler: Turna (40 cm, 5 ad.): 15 Ara–31 Mar • Sudak (26 cm, 10 ad.): 15 Mar–30 Nis • Doğal Alabalık (25 cm, 3 ad.): 1 Eki–28 Şub.",
        ],
        "law": "6/2 Amatör Tebliğ m. 13 & Ek-4 / Ek-5 Yasak İçsular • Bent, regülatör ve balık geçitlerinde avcılık yasaktır.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 4 • TİCARİ AVCILIK (DENİZ)",
        "title": "Karadeniz & Sinop Deniz Ticari Avcılık Kuralları (6/1 Tebliğ)",
        "bullets": [
            "Genel Av Yasağı: 15 Nisan – 31 Ağustos arası gırgır ve dip trolü yasaktır (1 Eylül'de açılır).",
            "Derinlik & Kıyı Mesafesi: Gırgır 24 metreden sığ sularda atılamaz; dip trolü kıyıdan 3 mil içinde ve Sinop özel sahalarında yasaktır.",
            "Kalkan: 15 Nisan – 15 Haziran yasak; min. 400 mm göz açıklığı, asgari boy 45 cm.",
            "Algarna (Deniz Salyangozu): 1 Mayıs – 31 Ağustos yasak; kıyıdan 500 m ve gece avı yasak.",
            "Karadeniz Boyları: Hamsi 9 (kota), İstavrit/Mezgit/Barbun 13, Lüfer 18, Palamut 25 (15 Ağu çapari), Kalkan 45 cm. Işıkla av yasak.",
        ],
        "law": "1380 s. Kanun m. 23/a–b (m. 36/h: 12-22m x2, >22m/Gırgır x3) & m. 24/a–b (m. 36/i Dip Trolü) • 6/1 Tebliğ m. 7, 9, 10, 29, 46.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 4 • TİCARİ AVCILIK (İÇSU)",
        "title": "İçsularda Ticari Avcılık Şartları (6/1 Tebliğ m. 35–44)",
        "bullets": [
            "Kiralama & Ruhsat: Yalnızca kiralanmış avlak sahalarında, kiracının bildirdiği ruhsatlı balıkçı ve içsu tekneleri avlanabilir.",
            "Sinop İçsu Ticari Zaman Yasağı (m. 37/1-c): Sazangillerde 1 Nisan – 30 Haziran arası ticari avcılık yasaktır.",
            "Misina Ağ Yasağı: İçsularda monofilament (tek katlı misina) ağların bulundurulması ve kullanımı tamamen yasaktır.",
            "Kerevit, Kurbağa, Sülük: Kerevit 1 Kasım – 30 Haziran arası yasak (min. 10 cm); kurbağa ve sülük özel izin/kota şartına tabidir.",
            "Nakil Belgesi: Kiralanan avlaklardan sevk edilen ürünlerde Menşe / Nakil Belgesi düzenlenmesi zorunludur.",
        ],
        "law": "6/1 Ticari Tebliğ m. 35–44 & Kanun m. 4 (Kiralama), m. 23 (m. 36/h), m. 25 (m. 36/j).",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 5 • DENETİM & 1380 İPC",
        "title": "Saha Denetimi, 6 Adımlı Evrak Akışı ve Tasfiye",
        "bullets": [
            "1. Tespit Tutanağı (koordinat, kimlik, gemi, tür, boy, miktar, Kanun+Yönetmelik+Tebliğ) → 2. El Koyma Tutanağı.",
            "3. İPC Kararı (m. 36 bendi + gemi boy katsayısı + SUBİS'ten son 2 yılda tekerrür kontrolü) → 4. Tebligat (7201 s. K.).",
            "5. 15 Gün İtiraz / %25 Peşin İndirim (5326 s. K. m. 17/6) → Ödenmeyen cezalar Vergi Dairesine → 6. SUBİS İhlal Kaydı.",
            "El Konulan Ürün: Canlılar suya iade; ölü-tüketime uygunlar satış/bağış; bozulmuşlar imha.",
            "Tasfiye Komisyonu: Yasak araçlar (misina ağ, elektroşok) kesinleşince komisyonca imha; diğerleri Milli Emlakça tasfiye edilir.",
        ],
        "law": "1380 s. Kanun m. 33–34, m. 36 (2 yıl içinde tekerrürde 2 kat ceza) • 5326 s. Kabahatler K. m. 17 & m. 27.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 6 • YETİŞTİRİCİLİK & ÇED",
        "title": "Yetiştiricilik, ÇED Eşikleri, Teknik Eleman & Canlı Materyal",
        "bullets": [
            "Kurulum: Ön İzin → Saha & Kurum Görüşleri (DSİ, ÇED, Liman, Milli Emlak) → Kesin Proje → Kiralama → Yetiştiricilik Belgesi.",
            "ÇED Kapasite Eşikleri: <30 ton/yıl Muafiyet • 30–1.000 ton/yıl EK-2 (ÇED Gerekli Değildir) • 1.000 ton/yıl+ EK-1 (ÇED Olumlu).",
            "Teknik Eleman İstihdamı: Kapasite üzeri tesislerde yetkili teknik eleman (Su Ürünleri Müh. vb.) sözleşme & SGK kontrolü yapılır.",
            "Canlı Materyal İthalatı: Yumurta/yavru/damızlık ithalat ve naklinde BSGM ön izni + GKGM karantina/sağlık sertifikası aranır.",
            "Sağlık & Kira: Hastalıkta Hayvan Sağlığı + Enstitü ortak numune; yıllık kira tahakkukları ve pasif tesis iptalleri takip edilir.",
        ],
        "law": "1380 s. Kanun m. 13 (m. 36/c) • Su Ürünleri Yetiştiriciliği Yönetmeliği • ÇED Yönetmeliği.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 7 • DESTEKLEMELER & YAKIT",
        "title": "Desteklemeler, ÖTV'siz Yakıt ve Ziraat Bankası Kredileri",
        "bullets": [
            "Küçük Ölçekli Balıkçılık Desteği: Denizlerde 12 m altı ve içsulardaki tüm aktif/vizeli balıkçı gemileri; anket ve dilekçe şarttır.",
            "Kadın Balıkçı Ek Desteği: Geminin sahibi/ortağı kadın balıkçı ise destekleme tutarı %25–35 artırımlı ödenir.",
            "Yetiştiricilik Destekleri: e-Fatura/müstahsil, sevk irsaliyesi ve yerinde hasat tespiti ile İcmal-1/2/3 süreçleri yürütülür.",
            "ÖTV'siz Yakıt: Balıkçı gemilerinin SUBİS ruhsat/vize aktiflik teyidi ve Liman Başkanlığı koordinasyonu sağlanır.",
            "Ziraat Bankası Sübvansiyonlu Kredi / IPARD / KKYDP: Teknik uygunluk, keşif ve proje inceleme raporları hazırlanır.",
        ],
        "law": "Tarımsal Desteklemelere İlişkin Cumhurbaşkanı Kararı ve Su Ürünleri Destekleme Uygulama Tebliğleri.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 8 • KAYNAK YÖNETİMİ & İMAR/HES",
        "title": "Avlak Kiralama, İmar/HES Kurum Görüşü ve Toplu Balık Ölümleri",
        "bullets": [
            "Avlak Kiralama & Stok Tespiti: Göl/baraj/akarsular öncelikle kooperatiflere kiralanır (m. 4); SUMAE ile kota ve kira belirlenir.",
            "İmar Planı / Kıyı Yapıları / HES Görüşü: Marina, kıyı dolgusu, HES ve imar projelerinde su ürünleri stoklarına etki raporu yazılır.",
            "Toplu Balık Ölümü — 1. Aynı gün intikal + fotoğraf/video + sahada Çözünmüş Oksijen, Sıcaklık, pH, İletkenlik ölçümü.",
            "Toplu Balık Ölümü — 2. Memba (üst), deşarj ve mansap (alt) su numunesi + yeni ölmüş balık numunesi soğuk zincirle Enstitüye sevk.",
            "Resmi Bildirim: Çevre İl Müdürlüğü, DSİ ve gerekirse Cumhuriyet Başsavcılığına bildirilir (Kanun m. 20 & m. 36/e).",
        ],
        "law": "1380 s. Kanun m. 4 & m. 20 (m. 36/e Kirlilik) • Kokuşmuş balıktan sonuç alınamaz, aynı gün müdahale şarttır!",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 9 • BARINAKLAR, STOK SAYIMI & IUU",
        "title": "Barınaklar, Soğuk Hava Stok Sayımı, Av Sertifikası ve Özel İzinler",
        "bullets": [
            "Balıkçı Barınakları: Öncelik kooperatiflerde; yılda en az 2 kez amaç dışı kullanım, hijyen/buzhane, atık ve güvenlik denetimi yapılır.",
            "Soğuk Hava Stok Sayımı: 15 Nisan yasağı öncesi depolardaki balıklar tartılıp Stok Tespit Tutanağı düzenlenir (belgesiz satışa m. 36/j!).",
            "Av Sertifikası (IUU): İhracat öncesi SUBİS, e-Seyir ve karaya çıkış verileri doğrulanarak yasal avcılık sertifikası onaylanır.",
            "CITES & Hayalet Ağ: Mersin havyarı/sülük vb. CITES kontrolü; terkedilmiş hayalet ağ temizliği ve istilacı tür bildirimleri.",
            "Bilimsel İzinler (Kanun m. 29): Üniversite/Enstitü numune izinleri takip edilir; izin şartına aykırılıkta m. 36/m uygulanır.",
        ],
        "law": "Balıkçı Barınakları Yönetmeliği • Kanun m. 25 (m. 36/j), m. 29 (m. 36/m) • AB IUU & CITES Düzenlemeleri.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 10 • RESMİ FORMLAR & TUTANAKLAR (1/2)",
        "title": "Denetim ve 1380 İPC Resmi Formları (BSÜSY Form Merkezi)",
        "bullets": [
            "1. Su Ürünleri Denetim Formu: Her rutin/ihbar deniz, içsu, barınak, karaya çıkış, nakil ve satış yeri denetiminde.",
            "2. Tespit / Zapt Tutanağı: Müteselsil numaralı; koordinat, kimlik, gemi, tür/boy/miktar, Kanun+Yönetmelik+Tebliğ, 2 görevli imzası.",
            "3. El Koyma / Yediemin Tutanağı: El konulan ürün ve/veya av aracının cinsi, adedi, göz açıklığı ve yediemin teslim imzası.",
            "4. İPC Karar Formu & 5. Tebliğ–Tebellüğ / 7201 Mazbata: İl/İlçe Müdürü onaylı karar ve yasal süreleri başlatan tebligat.",
            "6. Mülkiyetin Kamuya Geçirilmesi / İade / Satış / İmha Tutanağı & 7. C. Savcılığı Suç Duyurusu (m. 19, m. 20, mukavemet).",
        ],
        "law": "1–6 arası tüm formlar doğrudan BSÜSY → 1380 Sayılı Yasa İhlalleri menüsünden otomatik doldurulup yazdırılabilir.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 10 • RESMİ FORMLAR & TUTANAKLAR (2/2)",
        "title": "Ruhsat, Yetiştiricilik, Barınak ve Saha Formları",
        "bullets": [
            "8. Ruhsat & Vize Formları (Gerçek kişi, gemi devir/vize/tadilat, amatör) + 9. Su Ürünleri Nakil / Menşe Belgesi (50 kg+).",
            "10. Soğuk Hava Deposu Stok Tespit Tutanağı (15 Nisan öncesi tartım ve stok kaydı).",
            "11. Yetiştiricilik Saha Keşif, Tesis Denetim (yılda 2 kez) & Hasat Destekleme Tespit Tutanakları (İcmal-1/2/3).",
            "12. Balıkçı Barınağı Denetim Formu (yılda 2 kez) & 13. Toplu Balık Ölümü / Kirlilik Numune Alma Tutanağı (O2, pH, mühür no).",
            "14. Balıklandırma Tutanağı, Av Sertifikası (IUU) Doğrulama Formu & Kooperatif Genel Kurul Bakanlık Temsilcisi Raporu.",
        ],
        "law": "İmza İmtina Kuralı: İhlali yapan imzadan kaçınırsa 'İmzadan imtina etmiştir' şerhi yazılıp en az 2 görevli tarafından imzalanır.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 11 • YILLIK TAKVİM & İLK HAFTA",
        "title": "Ay Ay Yıllık Şube İş Takvimi ve İlk Hafta Kontrol Listesi",
        "bullets": [
            "Ocak–Nisan: YDO İPC güncellemesi • 1 Nisan Sinop içsu yasağı • 15 Nisan gırgır/trol/kalkan yasağı & soğuk hava stok sayımı.",
            "Mayıs–Ağustos: 1 Mayıs algarna yasağı • 15 Haz kalkan / 30 Haz içsu açılışı • Balıklandırma • 15 Ağu palamut çapari.",
            "Eylül–Aralık: 1 Eylül deniz av sezonu açılışı • 1 Eki doğal alabalık yasağı • Destekleme icmalleri & yıl sonu SUBİS kapanışı.",
            "İlk Hafta 1–2: EBYS, SUBİS & SÜBS yetkileri açtırılır → 1380 s. Kanun Kontrol Görevlisi Kimlik Kartı başvurusu yapılır.",
            "İlk Hafta 3–4: 1380 Kanun + 6/1 & 6/2 Tebliğ + İPC El Kitabı okunur → Barınak/tesis saha gezisi → BSÜSY yetkileri tanımlanır.",
        ],
        "law": "Kooperatifler, Döner Sermaye, CİMER/EBYS (süresinde yanıt) ve Kurumlar Arası Koordinasyon şube işleyişinin temel direğidir.",
    },
    {
        "type": "closing",
        "title": "TEŞEKKÜR EDERİZ",
        "org1": "Sinop İl Tarım ve Orman Müdürlüğü",
        "org2": "Balıkçılık ve Su Ürünleri Şube Müdürlüğü",
        "credits": [
            "HAZIRLAYAN VE DERLEYEN",
            "Balıkçılık ve Su Ürünleri Şube Müdürü – Ümit YILDIRIM",
            "Su Ürünleri Mühendisi – Bahadır ŞENOĞLU",
        ],
        "footer": "T.C. SİNOP VALİLİĞİ • İL TARIM VE ORMAN MÜDÜRLÜĞÜ",
    },
]


def build_presentation():
    os.makedirs(DOCS_DIR, exist_ok=True)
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

    total = len(SLIDES_DATA)
    for idx, sd in enumerate(SLIDES_DATA, 1):
        sl = prs.slides.add_slide(blank)

        if sd["type"] == "cover":
            add_rect(sl, 0, 0, 13.333, 7.5, C_NAVY)
            add_rect(sl, 0.7, 0.6, 11.933, 6.3, C_WHITE)
            add_rect(sl, 0.7, 0.6, 11.933, 1.35, C_NAVY)
            add_text(sl, 0.9, 0.78, 11.5, 0.45, sd["org1"], size=22, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
            add_text(sl, 0.9, 1.25, 11.5, 0.45, sd["org2"], size=16, bold=False, color=RGBColor(186, 230, 253), align=PP_ALIGN.CENTER)

            add_rect(sl, 3.3, 2.35, 6.733, 0.46, C_RED)
            add_text(sl, 3.3, 2.41, 6.733, 0.36, "KAPSAMLI GÖREV, FORMLAR VE MEVZUAT REHBERİ", size=12, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)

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

    for idx, sd in enumerate(SLIDES_DATA, 1):
        pg = pdf_doc.new_page(width=W, height=H)
        pg.insert_font(fontname="ar", fontfile=f_reg)
        pg.insert_font(fontname="arb", fontfile=f_bold)

        if sd["type"] == "cover":
            pg.draw_rect(fitz.Rect(0, 0, W, H), fill=N_COL, color=None)
            pg.draw_rect(fitz.Rect(50, 42, W - 50, H - 42), fill=W_COL, color=None)
            pg.draw_rect(fitz.Rect(50, 42, W - 50, 140), fill=N_COL, color=None)
            pg.insert_textbox(fitz.Rect(60, 56, W - 60, 92), sd["org1"], fontname="arb", fontsize=19, color=W_COL, align=1)
            pg.insert_textbox(fitz.Rect(60, 94, W - 60, 130), sd["org2"], fontname="ar", fontsize=13.5, color=SKY, align=1)

            pg.draw_rect(fitz.Rect(230, 168, W - 230, 200), fill=R_COL, color=None)
            pg.insert_textbox(fitz.Rect(230, 175, W - 230, 198), "KAPSAMLI GÖREV, FORMLAR VE MEVZUAT REHBERİ", fontname="arb", fontsize=10.5, color=W_COL, align=1)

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


if __name__ == "__main__":
    # 1. Tek sayfa sıralı A6 (A5/2) El Kitabı (4'ün katı sayfa)
    build_single_pdf(OUT_EL_KITABI, 297.64, 419.53, scale=0.78, title_meta="Şube İşlemleri El Kitabı", pad_multiple_of_4=True)

    # 2. A5/2 Tel Dikişli Kitapçık (A4 Yatay 841.89 x 595.28 pt üzerine 2xA5)
    tmp_a5 = os.path.join(DOCS_DIR, "_tmp_sube_a5.pdf")
    build_single_pdf(tmp_a5, 420.94, 595.28, scale=1.0, title_meta="Şube İşlemleri Kitapçığı (A5)", pad_multiple_of_4=True)
    build_spread_booklet(tmp_a5, OUT_A5_2, 841.89, 595.28, title_meta="Şube İşlemleri Kitapçığı (A5/2)")
    if os.path.exists(tmp_a5):
        os.remove(tmp_a5)

    # 3. A6/2 Tel Dikişli Cep Kitapçığı (A5 Yatay 595.28 x 419.53 pt üzerine 2xA6)
    build_spread_booklet(OUT_EL_KITABI, OUT_A6_2, 595.28, 419.53, title_meta="Şube İşlemleri Kitapçığı (A6/2)")

    # 4. PowerPoint Sunum (.pptx + .pdf önizleme)
    build_presentation()
