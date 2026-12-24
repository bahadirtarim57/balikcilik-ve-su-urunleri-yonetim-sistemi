import os
import fitz  # PyMuPDF
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(BASE_DIR, "public", "dokumanlar")

OUT_A6 = os.path.join(DOCS_DIR, "Sube_Islemleri_El_Kitabi.pdf")      # A5/2 (A6 cep boyutu)
OUT_A5 = os.path.join(DOCS_DIR, "Sube_Islemleri_Kitapcigi.pdf")      # A5 baskı boyutu
OUT_PPTX = os.path.join(DOCS_DIR, "Sube_Islemleri_Sunumu.pptx")      # PowerPoint sunum
OUT_PPTX_PDF = os.path.join(DOCS_DIR, "Sube_Islemleri_Sunumu.pdf")   # Ekranda önizleme PDF

FONT_DIR = r"C:\Windows\Fonts"


def make_css(scale: float) -> str:
    """scale=1.0 for A5, scale=0.80 for A6 (A5/2)"""
    body_pt = round(8.6 * scale, 2)
    h1_pt = round(10.8 * scale, 2)
    h2_pt = round(9.4 * scale, 2)
    box_pt = round(7.9 * scale, 2)
    tbl_pt = round(7.6 * scale, 2)
    cov_tc = round(11.5 * scale, 2)
    cov_il = round(10.2 * scale, 2)
    cov_sube = round(9.0 * scale, 2)
    cov_title = round(18.5 * scale, 2)
    cov_sub = round(9.2 * scale, 2)
    pad_box = max(5, int(round(8 * scale)))
    pad_cov = max(10, int(round(18 * scale)))

    return f"""
@font-face {{
    font-family: 'ArialTR';
    src: url('arial.ttf');
    font-weight: normal;
    font-style: normal;
}}
@font-face {{
    font-family: 'ArialTR';
    src: url('arialbd.ttf');
    font-weight: bold;
    font-style: normal;
}}
@font-face {{
    font-family: 'ArialTR';
    src: url('ariali.ttf');
    font-weight: normal;
    font-style: italic;
}}

body {{
    font-family: 'ArialTR', sans-serif;
    font-size: {body_pt}pt;
    line-height: 1.42;
    color: #1e293b;
    margin: 0;
    padding: 0;
}}

.cover-page {{
    text-align: center;
    padding-top: {int(12 * scale)}px;
}}
.cover-top {{
    background-color: #0d3b66;
    color: #ffffff;
    padding: {pad_cov}px {int(12 * scale)}px;
    border-radius: 6px;
    margin-bottom: {int(14 * scale)}px;
}}
.cover-top .tc {{
    font-size: {cov_tc}pt;
    font-weight: bold;
    letter-spacing: 0.8px;
    margin-bottom: 3px;
}}
.cover-top .il {{
    font-size: {cov_il}pt;
    font-weight: bold;
    margin-bottom: 2px;
}}
.cover-top .sube {{
    font-size: {cov_sube}pt;
    color: #bae6fd;
}}

.cover-title-box {{
    border: 1.8px solid #0d3b66;
    background-color: #f8fafc;
    border-radius: 8px;
    padding: {int(16 * scale)}px {int(12 * scale)}px;
    margin: {int(12 * scale)}px 0;
}}
.cover-badge {{
    display: inline-block;
    background-color: #b91c1c;
    color: #ffffff;
    font-size: {round(8.0 * scale, 2)}pt;
    font-weight: bold;
    padding: 4px 12px;
    border-radius: 12px;
    margin-bottom: 8px;
}}
.cover-main-title {{
    font-size: {cov_title}pt;
    font-weight: bold;
    color: #0d3b66;
    margin: 6px 0 8px 0;
    line-height: 1.22;
}}
.cover-sub {{
    font-size: {cov_sub}pt;
    color: #475569;
    margin: 0;
}}

.cover-law-box {{
    text-align: left;
    background-color: #eff6ff;
    border-left: 3.5px solid #1d4ed8;
    padding: {pad_box}px {int(10 * scale)}px;
    border-radius: 4px;
    margin: {int(12 * scale)}px 0;
}}
.cover-law-box h4 {{
    margin: 0 0 5px 0;
    color: #1e3a8a;
    font-size: {round(8.6 * scale, 2)}pt;
}}
.cover-law-box ul {{
    margin: 0;
    padding-left: 14px;
}}
.cover-law-box li {{
    margin-bottom: 2.5px;
    font-size: {box_pt}pt;
    color: #1e293b;
}}

.cover-credits {{
    margin-top: {int(14 * scale)}px;
    padding: {pad_box}px {int(10 * scale)}px;
    background-color: #f1f5f9;
    border-top: 2px solid #0d3b66;
    border-radius: 4px;
    font-size: {box_pt}pt;
    color: #0f172a;
}}
.cover-credits .cr-title {{
    font-weight: bold;
    color: #b91c1c;
    font-size: {round(8.2 * scale, 2)}pt;
    margin-bottom: 3px;
}}

.back-cover {{
    text-align: center;
    padding-top: {int(60 * scale)}px;
}}
.back-box {{
    border: 2px solid #0d3b66;
    background-color: #f8fafc;
    border-radius: 8px;
    padding: {int(22 * scale)}px {int(14 * scale)}px;
    margin: 0 auto;
}}
.back-inst {{
    font-size: {cov_il}pt;
    font-weight: bold;
    color: #0d3b66;
    margin-bottom: 4px;
}}
.back-sube {{
    font-size: {cov_sube}pt;
    color: #334155;
    margin-bottom: {int(18 * scale)}px;
}}
.back-label {{
    display: inline-block;
    background-color: #0d3b66;
    color: #ffffff;
    font-weight: bold;
    font-size: {round(8.8 * scale, 2)}pt;
    padding: 5px 14px;
    border-radius: 4px;
    margin-bottom: {int(12 * scale)}px;
    letter-spacing: 0.5px;
}}
.back-person {{
    font-size: {round(9.4 * scale, 2)}pt;
    color: #0f172a;
    margin: 5px 0;
}}
.back-foot {{
    margin-top: {int(24 * scale)}px;
    padding-top: 8px;
    border-top: 1px solid #cbd5e1;
    font-size: {box_pt}pt;
    font-weight: bold;
    color: #475569;
}}

.page-break {{
    page-break-before: always;
}}

h1.chapter-title {{
    background-color: #0d3b66;
    color: #ffffff;
    font-size: {h1_pt}pt;
    font-weight: bold;
    padding: {max(5, int(7 * scale))}px {max(7, int(10 * scale))}px;
    border-radius: 5px;
    margin: 0 0 9px 0;
}}

h2.section-title {{
    color: #0d3b66;
    font-size: {h2_pt}pt;
    font-weight: bold;
    border-bottom: 1.2px solid #cbd5e1;
    padding-bottom: 3px;
    margin: 10px 0 6px 0;
    page-break-after: avoid;
}}

p {{
    margin: 0 0 5.5px 0;
}}

ul, ol {{
    margin: 3px 0 7px 0;
    padding-left: 15px;
}}
li {{
    margin-bottom: 2.5px;
}}

.law-box {{
    background-color: #eff6ff;
    border-left: 3px solid #1d4ed8;
    border-top: 1px solid #dbeafe;
    border-right: 1px solid #dbeafe;
    border-bottom: 1px solid #dbeafe;
    padding: {pad_box}px {max(6, int(9 * scale))}px;
    margin: 6px 0 9px 0;
    border-radius: 4px;
    page-break-inside: avoid;
}}
.law-box-title {{
    font-weight: bold;
    color: #1e3a8a;
    font-size: {box_pt}pt;
    margin-bottom: 3px;
}}
.law-box p, .law-box li {{
    font-size: {box_pt}pt;
    color: #1e293b;
}}

.note-box {{
    background-color: #fefce8;
    border-left: 3px solid #ca8a04;
    border-top: 1px solid #fef08a;
    border-right: 1px solid #fef08a;
    border-bottom: 1px solid #fef08a;
    padding: {pad_box}px {max(6, int(9 * scale))}px;
    margin: 6px 0 9px 0;
    border-radius: 4px;
    page-break-inside: avoid;
}}
.note-box-title {{
    font-weight: bold;
    color: #854d0e;
    font-size: {box_pt}pt;
    margin-bottom: 3px;
}}
.note-box p, .note-box li {{
    font-size: {box_pt}pt;
    color: #3f3f46;
}}

.warn-box {{
    background-color: #fef2f2;
    border-left: 3px solid #dc2626;
    border-top: 1px solid #fecaca;
    border-right: 1px solid #fecaca;
    border-bottom: 1px solid #fecaca;
    padding: {pad_box}px {max(6, int(9 * scale))}px;
    margin: 6px 0 9px 0;
    border-radius: 4px;
    page-break-inside: avoid;
}}
.warn-box-title {{
    font-weight: bold;
    color: #991b1b;
    font-size: {box_pt}pt;
    margin-bottom: 3px;
}}
.warn-box p, .warn-box li {{
    font-size: {box_pt}pt;
    color: #1e293b;
}}

table.data-table {{
    width: 100%;
    border-collapse: collapse;
    margin: 6px 0 9px 0;
    font-size: {tbl_pt}pt;
}}
table.data-table th {{
    background-color: #0d3b66;
    color: #ffffff;
    font-weight: bold;
    text-align: left;
    padding: 4.5px 6px;
    border: 1px solid #0d3b66;
}}
table.data-table td {{
    padding: 4px 6px;
    border: 1px solid #cbd5e1;
    vertical-align: top;
}}
table.data-table tr:nth-child(even) td {{
    background-color: #f8fafc;
}}

table.toc-table {{
    width: 100%;
    border-collapse: collapse;
    margin-top: 6px;
}}
table.toc-table td {{
    padding: 4.5px 7px;
    border-bottom: 1px dashed #cbd5e1;
    font-size: {body_pt}pt;
}}
table.toc-table tr.toc-main td {{
    font-weight: bold;
    color: #0d3b66;
    background-color: #f1f5f9;
    border-bottom: 1px solid #cbd5e1;
}}
"""


HTML_BODY = """
<div class="cover-page">
    <div class="cover-top">
        <div class="tc">T.C. SİNOP VALİLİĞİ</div>
        <div class="il">İl Tarım ve Orman Müdürlüğü</div>
        <div class="sube">Balıkçılık ve Su Ürünleri Şube Müdürlüğü</div>
    </div>

    <div class="cover-title-box">
        <div class="cover-badge">YENİ PERSONEL GÖREV VE MEVZUAT REHBERİ</div>
        <div class="cover-main-title">ŞUBE İŞLEMLERİ<br/>EL KİTABI</div>
        <p class="cover-sub">
            Ruhsatlandırma, Avcılık Denetimi, 1380 İPC Süreci, Yetiştiricilik,<br/>
            Kaynak Yönetimi, Balıkçı Barınakları ve Şube İş Akışları
        </p>
    </div>

    <div class="cover-law-box">
        <h4>Dayanak Mevzuat</h4>
        <ul>
            <li><b>1380 Sayılı Su Ürünleri Kanunu</b> (7191 s. Kanun ile güncel)</li>
            <li><b>Su Ürünleri Yönetmeliği</b> &amp; <b>Yetiştiricilik Yönetmeliği</b></li>
            <li><b>6/1 Ticari</b> ve <b>6/2 Amatör</b> Amaçlı Su Ürünleri Tebliğleri</li>
            <li><b>5326 s. Kabahatler Kanunu</b> &amp; <b>7201 s. Tebligat Kanunu</b></li>
            <li><b>Kiralama Yönetmeliği</b> &amp; <b>Balıkçı Barınakları Yönetmeliği</b></li>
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
        <tr class="toc-main"><td>BÖLÜM 1 — RUHSATLANDIRMA İŞLEMLERİ (SUBİS)</td></tr>
        <tr><td>1.1. Gerçek Kişiler İçin Su Ürünleri Ruhsat Tezkeresi</td></tr>
        <tr><td>1.2. Balıkçı Gemisi Ruhsat Tezkeresi (Deniz &amp; İçsu)</td></tr>
        <tr><td>1.3. Amatör ve Misafir Amatör Balıkçı Belgesi</td></tr>
        <tr><td>1.4. Özel Avcılık İzinleri ve Nakil / Menşe Belgeleri</td></tr>

        <tr class="toc-main"><td>BÖLÜM 2 — AVCILIK DENETİMİ VE 1380 İPC SÜRECİ</td></tr>
        <tr><td>2.1. Denetim Yetkisi, Saha Hazırlığı ve Kontrol Noktaları</td></tr>
        <tr><td>2.2. İhlal Tespiti Halinde Adım Adım Evrak Akışı</td></tr>
        <tr><td>2.3. El Konulan Su Ürünleri ve İstihsal Vasıtaları</td></tr>
        <tr><td>2.4. En Sık Uygulanan 1380 İhlal Maddeleri Tablosu</td></tr>

        <tr class="toc-main"><td>BÖLÜM 3 — SU ÜRÜNLERİ YETİŞTİRİCİLİĞİ İŞLEMLERİ</td></tr>
        <tr><td>3.1. Yeni Yetiştiricilik Tesisi Kurma Süreci</td></tr>
        <tr><td>3.2. Mevcut Tesis İşlemleri ve Periyodik Denetimler</td></tr>
        <tr><td>3.3. Su Ürünleri Yetiştiriciliği Desteklemeleri</td></tr>

        <tr class="toc-main"><td>BÖLÜM 4 — KAYNAK YÖNETİMİ VE ACİL MÜDAHALE</td></tr>
        <tr><td>4.1. İçsu Avlak Sahası Kiralama ve Stok Tespiti</td></tr>
        <tr><td>4.2. Balıklandırma (Yavru Balık Salımı) Programları</td></tr>
        <tr><td>4.3. Toplu Balık Ölümleri ve Su Kirliliğinde Numune Alma</td></tr>

        <tr class="toc-main"><td>BÖLÜM 5 — BALIKÇI BARINAKLARI VE KARAYA ÇIKIŞ</td></tr>
        <tr><td>5.1. Balıkçı Barınakları Kiralama ve Denetimi</td></tr>
        <tr><td>5.2. Karaya Çıkış Noktaları ve Satış Yeri Kontrolleri</td></tr>

        <tr class="toc-main"><td>BÖLÜM 6 — KOOPERATİFLER, SUBİS VE KONTROL LİSTESİ</td></tr>
        <tr><td>6.1. Su Ürünleri Kooperatifleri &amp; Bakanlık Temsilcisi</td></tr>
        <tr><td>6.2. SUBİS, İstatistik, CİMER / EBYS &amp; İlk Hafta Listesi</td></tr>
    </table>
</div>

<!-- BÖLÜM 1 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 1 — RUHSATLANDIRMA İŞLEMLERİ (SUBİS)</h1>
    <p>
        Ticari amaçla su ürünleri avcılığı yapacak <b>gerçek kişiler</b> ile avcılıkta kullanılacak <b>balıkçı gemilerinin</b>
        Bakanlığımız <b>Su Ürünleri Bilgi Sistemi (SUBİS)</b> üzerinden ruhsatlandırılması Şubemizin en temel görevlerindendir.
    </p>

    <h2 class="section-title">1.1. Gerçek Kişiler İçin Su Ürünleri Ruhsat Tezkeresi</h2>
    <p><b>Kimler Alabilir?</b></p>
    <ul>
        <li><b>Türkiye Cumhuriyeti vatandaşı</b> olmak (Yabancılar Türk sularında ticari avcılık yapamaz).</li>
        <li><b>18 yaşını doldurmuş</b> olmak (18 yaş altı için kanuni velinin noter onaylı muvafakatnamesi).</li>
        <li>Ticari faaliyet yürütmesine yasal engel bulunan kamu görevlisi olmamak.</li>
    </ul>

    <p><b>Gerekli Belgeler ve Yapılacak İşlemler:</b></p>
    <ol>
        <li>Başvuru dilekçesi ve T.C. Kimlik Kartı fotokopisi (SUBİS MERNİS sorgusu).</li>
        <li>Son 6 ay içinde çekilmiş 2 adet vesikalık fotoğraf ve Döner Sermaye dekontu.</li>
        <li>SUBİS &rarr; <i>Gerçek Kişi Ruhsat İşlemleri</i> ekranından kayıt açılır, ruhsat seri no tanımlanır, İl/İlçe Müdürü onayına sunulur ve imza karşılığı teslim edilir.</li>
    </ol>

    <div class="law-box">
        <div class="law-box-title">Mevzuat Dayanağı — 1380 s. Kanun m. 3, m. 21 &amp; Yönetmelik m. 4–5</div>
        <p>
            <b>Kanun m. 3:</b> Ticari amaçla avcılık yapacak gerçek/tüzel kişiler kendileri ve istihsal vasıtaları için ruhsat tezkeresi almak zorundadır.
            Ruhsatsız avlanan kişiye <b>m. 36/a-1</b>, ruhsatı göstermeyene <b>m. 36/a-3</b> uygulanır.<br/>
            <b>Kanun m. 21:</b> Türk vatandaşı olmayanların ticari avcılık yapması yasaktır (<b>m. 36/f</b>).
        </p>
    </div>

    <div class="note-box">
        <div class="note-box-title">Pratik Not — Geçerlilik Süresi</div>
        <p>Gerçek kişi ruhsat tezkereleri <b>5 yıl</b> geçerlidir. Süre dolumunda veya kayıp halinde dilekçe ve döner sermaye bedeli ile SUBİS'ten yenilenir.</p>
    </div>

    <h2 class="section-title">1.2. Balıkçı Gemisi Ruhsat Tezkeresi (Deniz &amp; İçsu)</h2>
    <p><b>Temel İlke:</b> Denizlerde filo kapasitesini korumak için <b>yeni gemi ruhsatı verilmesi kapalıdır</b> (Bakanlık yedek hak/özel izin hariç). İşlemler mevcut ruhsatların devri, vizesi ve izinli tadilatı üzerinden yürür.</p>
    <ul>
        <li><b>Devir / Satış:</b> Yeni malik adına Bağlama Kütüğü Ruhsatnamesi, noter satış senedi, vergi mükellefiyet yazısı, eski ruhsat aslı ve döner sermaye dekontu ile SUBİS'te devir yapılır.</li>
        <li><b>Vize İşlemleri:</b> Gemi ruhsatları <b>2 yılda bir</b> vize edilir. Üst üste vizesi yaptırılmayan gemi ruhsatları <b>iptal riski</b> taşır!</li>
        <li><b>Boy / Motor Tadilatı:</b> Liman Başkanlığı teknik ölçüm belgesi ve Bakanlık (BSGM) boy/motor limitlerine uygunluk teyidi olmadan SUBİS güncellemesi yapılmaz.</li>
        <li><b>İçsu Gemisi:</b> Göl/baraj kiralama sözleşmesi veya kooperatif tahsis yazısı + tekne ölçüm belgesi aranır.</li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat Dayanağı — 1380 s. Kanun m. 3/3 &amp; 6/1 Tebliğ m. 46</div>
        <p>
            <b>Kanun m. 36/a-2:</b> Ruhsatsız ticari avcılık yapan geminin sahibine/donatanına ağır İPC uygulanır.<br/>
            <b>6/1 Tebliğ m. 46:</b> 12 metre ve üzeri tüm balıkçı gemilerinde <b>BAGİS</b> cihazının aktif ve çalışır durumda olması zorunludur.
        </p>
    </div>

    <h2 class="section-title">1.3. Amatör ve Misafir Amatör Balıkçı Belgesi</h2>
    <ul>
        <li><b>Amatör Balıkçı Belgesi (T.C.):</b> İsteğe bağlı olarak <b>5 yıl</b> süreyle verilir (dilekçe, kimlik, 1 fotoğraf, döner sermaye).</li>
        <li><b>Misafir Amatör Belgesi (Yabancılar):</b> Pasaport/ikamet izni ile <b>2 yıl</b> süreyle verilir.</li>
        <li><b>Yasak:</b> Amatör balıkçılar yakaladıkları ürünü <b>satamaz</b>, ticari av aracı (ağ, parakete vb.) kullanamaz.</li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat Dayanağı — 1380 s. Kanun m. 3/7 &amp; 6/2 Amatör Tebliğ m. 4–7</div>
        <p>Amatör avcılık olta/iğne sayısı, günlük kg/adet ve asgari boy kurallarına aykırılıkta <b>Kanun m. 36/a-5</b> uygulanır.</p>
    </div>

    <h2 class="section-title">1.4. Özel Avcılık İzinleri ve Nakil / Menşe Belgeleri</h2>
    <ul>
        <li><b>Özel İzinler:</b> Gırgır, trol, algarna (deniz salyangozu), beyaz kum midyesi, orkinos ve kılıç avcılığı için gemi ruhsatına ek olarak SUBİS'ten sezonluk <b>İzin Belgesi</b> düzenlenir.</li>
        <li><b>Nakil / Menşe Belgesi:</b> Karaya çıkış noktalarından veya tesislerden sevk edilen 50 kg üzeri (veya tebliğ gereği zorunlu) ürünlerde <b>Nakil / Menşe Belgesi</b> düzenlenir.</li>
    </ul>
</div>

<!-- BÖLÜM 2 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 2 — AVCILIK DENETİMİ VE 1380 İPC SÜRECİ</h1>

    <h2 class="section-title">2.1. Denetim Yetkisi ve Saha Hazırlığı</h2>
    <ul>
        <li><b>Yetkili Birimler:</b> İl/İlçe Tarım Kontrol Görevlileri, Sahil Güvenlik, Jandarma, Emniyet ve Belediye Zabıtası (satış yerleri).</li>
        <li><b>Denetim Çantası:</b> Kontrol Görevlisi Kimlik Kartı, müteselsil numaralı Tespit/Zapt Tutanağı, El Koyma Tutanağı, İPC Karar Formu, kumpas/cetvel, terazi, mühür, güncel <b>İPC El Kitabı</b> ve kamera.</li>
        <li><b>Kontrol Noktaları:</b> Deniz/içsu, balıkçı barınakları, karaya çıkış noktaları, yol/nakil araçları, haller, soğuk depolar ve perakende satış yerleri.</li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat Dayanağı — 1380 s. Kanun m. 33–34</div>
        <p>
            Kontrol görevlileri ve kolluk kuvvetleri denetim yapmaya, tutanak düzenlemeye ve yasak ürün/vasıtalara el koymaya yetkilidir.
            Bilgi/belge vermeyene veya denetimi engelleyene <b>Madde 36/l</b> uygulanır.
        </p>
    </div>

    <h2 class="section-title">2.2. İhlal Tespiti Halinde Adım Adım Evrak Akışı</h2>
    <ol>
        <li><b>Tespit / Zapt Tutanağı:</b> Yer/koordinat, tarih/saat, failin kimlik-adres bilgileri, gemi adı/ruhsat no, tür, boy ölçümü, miktar ve ihlal edilen <b>Kanun + Yönetmelik + Tebliğ</b> maddesi açıkça yazılır. En az iki görevli ve failce imzalanır (imzalamazsa <i>"İmzadan imtina etmiştir"</i> şerhi).</li>
        <li><b>El Koyma Tutanağı:</b> El konulan su ürünleri ve/veya istihsal vasıtasının cinsi, adedi, göz açıklığı ve yediemin kaydı yazılır.</li>
        <li><b>İPC Kararı:</b> Kanun m. 36 ilgili bendi, gemi boy/gırgır katsayısı ve <b>son 2 yılda tekerrür</b> (SUBİS'ten kontrol!) dikkate alınarak hazırlanır ve İl/İlçe Müdürü onayına sunulur.</li>
        <li><b>Tebligat (7201 s. Kanun):</b> Elden imza karşılığı veya PTT iadeli taahhütlü / e-Tebligat ile yapılır. <b>Tüm süreler tebliğ tarihinde başlar.</b></li>
        <li><b>Ödeme, %25 İndirim ve İtiraz (5326 s. Kabahatler K. m. 17 &amp; m. 27):</b>
            <ul>
                <li>Tebliğden itibaren <b>15 gün</b> içinde Sulh Ceza Hakimliğine itiraz edilebilir.</li>
                <li><b>15 gün içinde</b> peşin ödemede <b>1/4 (%25) indirim</b> uygulanır (m. 17/6).</li>
                <li>Ödenmeyen kesinleşmiş cezalar tahsilat için <b>Vergi Dairesine / Malmüdürlüğüne</b> bildirilir.</li>
            </ul>
        </li>
        <li><b>SUBİS Kaydı:</b> Tekerrür takibi (2 yıl içinde tekrarda <b>2 kat ceza</b>!) için mutlaka SUBİS'e işlenir.</li>
    </ol>

    <h2 class="section-title">2.3. El Konulan Su Ürünleri ve İstihsal Vasıtaları</h2>
    <ul>
        <li><b>Canlı Ürünler:</b> Yaşama şansı olanlar tutanakla derhal <b>doğal ortamına (suya) iade edilir</b>.</li>
        <li><b>Ölü – Tüketime Uygun Ürünler:</b> Muayene sonrası değer kaybetmeden <b>satılır</b> veya sosyal yardım kurumlarına/askeri birliklere <b>bağışlanır</b>.</li>
        <li><b>Bozulmuş Ürünler:</b> Tutanakla <b>imha edilir</b>.</li>
        <li><b>İstihsal Vasıtaları:</b> Mülkiyeti kamuya geçirilen yasak araçlar (misina ağ, elektroşok vb.) kesinleşmeden sonra komisyonca <b>imha edilir</b>; kullanılabilir olanlar Milli Emlakça tasfiye edilir.</li>
    </ul>

    <div class="warn-box">
        <div class="warn-box-title">Kritik Uyarı — Gemiye El Koyma</div>
        <p>Her ihlalde gemiye el konulmaz! Yalnızca Kanun m. 36'da açıkça öngörülen ağır hallerde (yasak sahada trol, tekerrür vb.) uygulanır. Daima <b>İPC El Kitabı</b> kontrol edilmelidir.</p>
    </div>

    <h2 class="section-title">2.4. En Sık Uygulanan 1380 İhlal Maddeleri Özeti</h2>
    <table class="data-table">
        <thead>
            <tr>
                <th style="width:20%;">Ceza Mad.</th>
                <th style="width:15%;">Kanun</th>
                <th style="width:41%;">İhlal Konusu</th>
                <th style="width:24%;">Önemli Not</th>
            </tr>
        </thead>
        <tbody>
            <tr><td><b>m. 36/a-1,2,3</b></td><td>m. 3</td><td>Ruhsatsız kişi/gemi veya ruhsat göstermeme</td><td>Gemi ruhsatsızsa ağır İPC</td></tr>
            <tr><td><b>m. 36/a-5</b></td><td>m. 3/7</td><td>Amatör avcılık kurallarına aykırılık (6/2)</td><td>Satış yasağı &amp; boy/miktar</td></tr>
            <tr><td><b>m. 36/d</b></td><td>m. 19</td><td>Patlayıcı, zehirli madde, elektrikle avcılık</td><td>Ağır İPC + Adli ihbar</td></tr>
            <tr><td><b>m. 36/e</b></td><td>m. 20</td><td>Sulara zararlı/kirletici madde dökülmesi</td><td>Numune + Çevre İl Müd.</td></tr>
            <tr><td><b>m. 36/h</b></td><td>m. 23/a,b</td><td>Yasak yer, zaman, tür, boy, av aracı</td><td>12-22m (x2), &gt;22m/Gırgır (x3)</td></tr>
            <tr><td><b>m. 36/i</b></td><td>m. 24/a,b</td><td>Dip trolü yasakları</td><td>Yüksek İPC + El koyma</td></tr>
            <tr><td><b>m. 36/j</b></td><td>m. 25</td><td>Yasak ürün nakli, satışı ve imalatta kullanım</td><td>Ürünlere el konulur</td></tr>
            <tr><td><b>m. 36/l</b></td><td>m. 28</td><td>Bilgi/belge vermeme, denetimi engelleme</td><td>Kolluk desteği</td></tr>
        </tbody>
    </table>
</div>

<!-- BÖLÜM 3 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 3 — SU ÜRÜNLERİ YETİŞTİRİCİLİĞİ İŞLEMLERİ</h1>

    <h2 class="section-title">3.1. Yeni Yetiştiricilik Tesisi Kurma Süreci</h2>
    <ol>
        <li><b>Ön İzin Başvurusu:</b> Dilekçe, saha koordinatları, kurulacak tür ve kapasite bilgisiyle başvuru alınır.</li>
        <li><b>Saha İncelemesi ve Kurum Görüşleri:</b> Teknik ekip sahayı inceler; <b>DSİ, ÇED (Çevre İl Müd.), Liman Başkanlığı, Kültür ve Turizm, Milli Emlak / Orman</b> uygun görüşleri toplanır.</li>
        <li><b>Ön İzin ve Kesin Proje Onayı:</b> Görüşler tamamlanınca Ön İzin verilir; yetkili mühendisçe hazırlanan <b>Kesin Proje</b> onaylanır.</li>
        <li><b>Su Alanı / Hazine Kiralama:</b> Onaylı proje ile ilgili idareyle <b>Kira Sözleşmesi</b> imzalanır.</li>
        <li><b>Yetiştiricilik Belgesi:</b> Tesisin projeye uygun kurulduğu yerinde tespit edilince belge düzenlenir ve SÜBS'e işlenir.</li>
    </ol>

    <div class="law-box">
        <div class="law-box-title">Mevzuat Dayanağı — 1380 s. Kanun m. 13 &amp; Yetiştiricilik Yönetmeliği</div>
        <p>
            İzinsiz yetiştiricilik tesisi kuranlara veya Yetiştiricilik Yönetmeliğine aykırı hareket edenlere <b>Kanun m. 36/c</b> uyarınca İPC uygulanır ve faaliyet durdurulabilir.
        </p>
    </div>

    <h2 class="section-title">3.2. Mevcut Tesis İşlemleri ve Denetimler</h2>
    <ul>
        <li><b>Kapasite Artışı / Tür Değişikliği:</b> Revize proje ve ilgili kurum/ÇED görüşleri ile onaylanır.</li>
        <li><b>Devir / Kiralama:</b> Bakanlık/İl Müdürlüğü onayı olmadan tesis ve kiralanan alan devredilemez.</li>
        <li><b>Pasif / İptal Takibi:</b> Belirlenen sürede üretime geçmeyen tesisler tutanakla tespit edilerek belge iptali başlatılır.</li>
        <li><b>Tesis Denetimleri:</b> Kapasite aşımı, koordinat dışına taşma, çevre temizliği ve balık sağlığı düzenli kontrol edilir.</li>
    </ul>

    <h2 class="section-title">3.3. Su Ürünleri Desteklemeleri</h2>
    <ul>
        <li>Başvuru dilekçesi, e-Fatura/müstahsil makbuzu, sevk irsaliyesi ve SÜBS hasat/stok kayıtları kontrol edilir.</li>
        <li>Hasat öncesi/sırasında yerinde tespitler yapılır; <b>İcmal-1</b> askıya çıkarılır, kesinleşen <b>İcmal-2 / İcmal-3</b> ödeme için Bakanlığa iletilir.</li>
    </ul>
</div>

<!-- BÖLÜM 4 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 4 — KAYNAK YÖNETİMİ VE ACİL MÜDAHALE</h1>

    <h2 class="section-title">4.1. İçsu Avlak Sahası Kiralama ve Stok Tespiti</h2>
    <ul>
        <li><b>Kiralama Önceliği:</b> Göl, baraj ve akarsuların avcılık hakkı öncelikle bölge <b>Su Ürünleri Kooperatiflerine</b> pazarlık usulüyle, yoksa ihale ile kiralanır.</li>
        <li><b>Stok Tespiti:</b> Bakanlık/Enstitü koordinasyonunda örnekleme ağlarıyla yıllık avlanabilir kota (ton) ve kira bedeli belirlenir.</li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat Dayanağı — 1380 s. Kanun m. 4 &amp; Kiralama Yönetmeliği</div>
        <p>Devletin hüküm ve tasarrufu altındaki su ürünleri istihsal yerleri Bakanlık uygun görüşüyle öncelikle bölge su ürünleri kooperatiflerine kiralanır.</p>
    </div>

    <h2 class="section-title">4.2. Balıklandırma (Yavru Balık Salımı)</h2>
    <p>Tahsis edilen yavru balıklar (sazan, kalkan, alabalık vb.) su sıcaklığı adaptasyonu yapılarak belirlenen kaynaklara bırakılır; koordinat, adet ve sıcaklık bilgileriyle <b>Balıklandırma Tutanağı</b> tutulup SUBİS'e işlenir.</p>

    <h2 class="section-title">4.3. Toplu Balık Ölümleri ve Su Kirliliğinde Acil Müdahale</h2>
    <ol>
        <li><b>Hızlı İntikal:</b> Aynı gün olay yerine gidilir; su rengi, koku, deşarj noktası fotoğraflanır.</li>
        <li><b>Anlık Ölçüm:</b> Çözünmüş Oksijen (mg/L), Sıcaklık (°C), pH ve İletkenlik sahada ölçülüp tutanağa yazılır.</li>
        <li><b>Su Numunesi:</b> Deşarjın <b>memba (üst), deşarj noktası ve mansap (alt)</b> kısmından ayrı numuneler alınır, mühürlenir ve soğuk zincirle laboratuvara gönderilir.</li>
        <li><b>Balık Numunesi:</b> <b>Yeni ölmüş veya can çekişen</b> (kokuşmamış) balıklar buz aküsüyle <b>Veteriner Kontrol Enstitüsüne</b> sevk edilir.</li>
        <li><b>Resmi Bildirim:</b> Çevre İl Müdürlüğü, DSİ ve gerekirse Savcılığa bildirilir; fail tespitinde <b>Kanun m. 20 &amp; m. 36/e</b> uygulanır.</li>
    </ol>
</div>

<!-- BÖLÜM 5 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 5 — BALIKÇI BARINAKLARI VE KARAYA ÇIKIŞ</h1>

    <h2 class="section-title">5.1. Balıkçı Barınakları Kiralama ve Denetimi</h2>
    <ul>
        <li>Barınak kiralamalarında öncelik bölge <b>Su Ürünleri Kooperatiflerindedir</b>.</li>
        <li>Yılda en az iki kez yapılan denetimlerde; amaç dışı kullanım (yat işgali vb.), hijyen/buzhane şartları, atık toplama, güvenlik ve sözleşme uyumu kontrol edilip <b>Barınak Denetim Formu</b> düzenlenir.</li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat Dayanağı — Balıkçı Barınakları Yönetmeliği</div>
        <p>Sözleşmeye ve yönetmeliğe aykırı işletme tespitinde kiracıya süre verilerek ihtar yapılır; giderilmezse fesih süreci başlatılır.</p>
    </div>

    <h2 class="section-title">5.2. Karaya Çıkış Noktaları ve Satış Yeri Kontrolleri</h2>
    <ul>
        <li>Ticari ürünler yalnızca ilan edilmiş <b>Karaya Çıkış Noktalarından</b> karaya çıkarılabilir.</li>
        <li>Tezgah/hal/nakil denetimlerinde <b>asgari boy limitleri</b> (6/1 Tebliğ: Hamsi 9 cm, İstavrit 13 cm, Palamut 25 cm, Lüfer 18 cm, Kalkan 45 cm) ölçülür.</li>
        <li>Yasak dönemde <b>Stok Tespit</b> ve <b>Nakil/Menşe Belgesi</b> olmayan ürünlere el konulur (<b>m. 25 &amp; m. 36/j</b>).</li>
        <li>12 m üzeri gemilerin <b>e-Seyir Defteri</b> bildirimleri SUBİS'ten kontrol edilir.</li>
    </ul>
</div>

<!-- BÖLÜM 6 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 6 — KOOPERATİFLER, SUBİS VE KONTROL LİSTESİ</h1>

    <h2 class="section-title">6.1. Su Ürünleri Kooperatifleri İşlemleri</h2>
    <ul>
        <li>1163 s. Kooperatifler Kanunu kapsamında kuruluş, anasözleşme değişikliği ve KOOPBİS kayıtları takip edilir.</li>
        <li>Genel kurullara Şubemizden <b>Bakanlık Temsilcisi</b> görevlendirilir; nisap, gündem ve seçim tutanakları denetlenir.</li>
    </ul>

    <h2 class="section-title">6.2. SUBİS, İstatistikler, CİMER / EBYS ve Brifing</h2>
    <ul>
        <li><b>SUBİS:</b> Ruhsat, ihlal/İPC, izin, balıklandırma ve denetim verileri düzenli işlenir.</li>
        <li><b>İstatistik &amp; Brifing:</b> Aylık/yıllık avcılık ve yetiştiricilik verileri TÜİK/BSGM'ye bildirilir, il brifingi güncel tutulur.</li>
        <li><b>CİMER / EBYS:</b> İhbar ve dilekçeler yasal süresinde sahada incelenip mevzuat dayanaklı yanıtlanır.</li>
    </ul>

    <h2 class="section-title">6.3. Yeni Başlayan Personel İlk Hafta Kontrol Listesi</h2>
    <table class="data-table">
        <thead>
            <tr>
                <th style="width:10%;">No</th>
                <th style="width:32%;">Yapılacak İş</th>
                <th style="width:58%;">Açıklama</th>
            </tr>
        </thead>
        <tbody>
            <tr><td><b>1</b></td><td><b>EBYS &amp; SUBİS</b></td><td>Şube Müdürü onayıyla EBYS, SUBİS ve SÜBS kullanıcı yetkileri açtırılır.</td></tr>
            <tr><td><b>2</b></td><td><b>Kontrol Kimliği</b></td><td>1380 s. Kanun Kontrol Görevlisi Kimlik Kartı başvurusu yapılır.</td></tr>
            <tr><td><b>3</b></td><td><b>Temel Mevzuat</b></td><td>1380 s. Kanun (m. 3, 13, 19–25, 33, 36), 6/1 ve 6/2 Tebliğler okunur.</td></tr>
            <tr><td><b>4</b></td><td><b>İPC El Kitabı</b></td><td>BSÜSY'den güncel yıl <b>İPC El Kitabı</b> indirilir.</td></tr>
            <tr><td><b>5</b></td><td><b>Saha Tanıma</b></td><td>Deneyimli ekiple barınaklar, karaya çıkış noktaları ve tesisler gezilir.</td></tr>
            <tr><td><b>6</b></td><td><b>BSÜSY Yetkisi</b></td><td>Görev alanına göre BSÜSY modül yetkileri tanımlanır.</td></tr>
        </tbody>
    </table>
</div>
"""


def build_booklet_pdf(out_path: str, width_pt: float, height_pt: float, scale: float, title_meta: str):
    os.makedirs(DOCS_DIR, exist_ok=True)
    raw_pdf = out_path + ".raw"
    archive = fitz.Archive(FONT_DIR)
    story = fitz.Story(html=HTML_BODY, user_css=make_css(scale), archive=archive)
    mediabox = fitz.Rect(0, 0, width_pt, height_pt)

    mx = round(24 * scale)
    mt = round(28 * scale)
    mb = round(28 * scale)
    content_rect = fitz.Rect(mx, mt, width_pt - mx, height_pt - mb)

    writer = fitz.DocumentWriter(raw_pdf)
    more = True
    while more:
        dev = writer.begin_page(mediabox)
        more, _ = story.place(content_rect)
        story.draw(dev)
        writer.end_page()
    writer.close()

    doc = fitz.open(raw_pdf)

    # Tertemiz Arka Kapak / Künye sayfasını doğrudan ekle
    back = doc.new_page(width=width_pt, height=height_pt)
    back.insert_font(fontname="ar", fontfile=os.path.join(FONT_DIR, "arial.ttf"))
    back.insert_font(fontname="arb", fontfile=os.path.join(FONT_DIR, "arialbd.ttf"))
    N_COL = (13 / 255, 59 / 255, 102 / 255)
    D_COL = (15 / 255, 23 / 255, 42 / 255)
    M_COL = (71 / 255, 85 / 255, 105 / 255)
    L_BG = (248 / 255, 250 / 255, 252 / 255)
    W_COL = (1, 1, 1)

    bx = round(24 * scale)
    by1 = round(height_pt * 0.22)
    by2 = round(height_pt * 0.78)
    back.draw_rect(fitz.Rect(bx, by1, width_pt - bx, by2), fill=L_BG, color=N_COL, width=1.6)
    back.insert_textbox(fitz.Rect(bx + 10, by1 + round(22 * scale), width_pt - bx - 10, by1 + round(44 * scale)),
                        "Sinop İl Tarım ve Orman Müdürlüğü", fontname="arb", fontsize=round(10.5 * scale, 1), color=N_COL, align=1)
    back.insert_textbox(fitz.Rect(bx + 10, by1 + round(42 * scale), width_pt - bx - 10, by1 + round(62 * scale)),
                        "Balıkçılık ve Su Ürünleri Şube Müdürlüğü", fontname="ar", fontsize=round(9.2 * scale, 1), color=M_COL, align=1)

    lbl_y1 = by1 + round(78 * scale)
    lbl_y2 = lbl_y1 + round(24 * scale)
    back.draw_rect(fitz.Rect(bx + round(28 * scale), lbl_y1, width_pt - bx - round(28 * scale), lbl_y2), fill=N_COL, color=None)
    back.insert_textbox(fitz.Rect(bx + round(28 * scale), lbl_y1 + round(6 * scale), width_pt - bx - round(28 * scale), lbl_y2),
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

    hdr_fs = round(6.6 * scale, 1)
    ftr_fs = round(7.0 * scale, 1)

    for i, page in enumerate(doc):
        if i == 0 or i == total_pages - 1:
            continue
        page.insert_font(fontname="ar", fontfile=os.path.join(FONT_DIR, "arial.ttf"))
        page.insert_font(fontname="arb", fontfile=os.path.join(FONT_DIR, "arialbd.ttf"))

        y_top = round(18 * scale)
        page.draw_line(fitz.Point(mx, y_top + 3), fitz.Point(width_pt - mx, y_top + 3), color=(0.8, 0.84, 0.88), width=0.5)
        page.insert_text(
            fitz.Point(mx, y_top),
            "Sinop İl Tarım ve Orman Müdürlüğü",
            fontname="ar",
            fontsize=hdr_fs,
            color=(0.39, 0.45, 0.55),
        )
        right_txt = "Şube İşlemleri El Kitabı"
        rw = font_bold.text_length(right_txt, fontsize=hdr_fs)
        page.insert_text(
            fitz.Point(width_pt - mx - rw, y_top),
            right_txt,
            fontname="arb",
            fontsize=hdr_fs,
            color=(0.05, 0.23, 0.4),
        )

        y_bot = height_pt - round(13 * scale)
        page.draw_line(fitz.Point(mx, y_bot - 8), fitz.Point(width_pt - mx, y_bot - 8), color=(0.8, 0.84, 0.88), width=0.5)
        p_txt = f"{i + 1} / {total_pages}"
        pw = font_reg.text_length(p_txt, fontsize=ftr_fs)
        page.insert_text(
            fitz.Point((width_pt - pw) / 2, y_bot),
            p_txt,
            fontname="ar",
            fontsize=ftr_fs,
            color=(0.39, 0.45, 0.55),
        )

    doc.set_metadata({
        "title": title_meta,
        "author": "Ümit YILDIRIM, Bahadır ŞENOĞLU — Sinop İl Tarım ve Orman Müdürlüğü",
        "subject": "Balıkçılık ve Su Ürünleri Şube Müdürlüğü Yeni Personel Görev ve Mevzuat Rehberi",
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


SLIDES_DATA = [
    {
        "type": "cover",
        "title": "ŞUBE İŞLEMLERİ EL KİTABI",
        "subtitle": "Yeni Başlayan Personel İçin Görev, İş Akışı ve Mevzuat Eğitimi",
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
        "badge": "EĞİTİM İÇERİĞİ",
        "title": "Şube Müdürlüğümüzün 6 Temel Görev Alanı",
        "bullets": [
            "1. Ruhsatlandırma İşlemleri (SUBİS): Gerçek kişi, balıkçı gemisi, amatör belge ve özel izinler",
            "2. Avcılık Denetimi ve 1380 İPC Süreci: Saha kontrolü, tutanak, el koyma, tebligat ve tahsilat",
            "3. Su Ürünleri Yetiştiriciliği: Yeni tesis kurulumu, proje, kiralama, denetim ve desteklemeler",
            "4. Kaynak Yönetimi: İçsu avlak kiralama, stok tespiti, balıklandırma ve toplu balık ölümleri",
            "5. Balıkçı Barınakları & Karaya Çıkış: Kooperatif kiralamaları, barınak ve satış yeri denetimi",
            "6. Kooperatifler, SUBİS, İstatistik, CİMER / EBYS ve İlk Hafta Kontrol Listesi",
        ],
        "law": "Temel Mevzuat: 1380 s. Su Ürünleri Kanunu • Su Ürünleri Yönetmeliği • Yetiştiricilik Yönetmeliği • 6/1 Ticari & 6/2 Amatör Tebliğ • 5326 s. Kabahatler Kanunu",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 1 • RUHSATLANDIRMA",
        "title": "Gerçek Kişi Su Ürünleri Ruhsat Tezkeresi",
        "bullets": [
            "Kimler Alabilir? T.C. vatandaşı ve 18 yaşını doldurmuş (küçükler için noter onaylı veli muvafakati), ticari faaliyete yasal engeli olmayan kişiler.",
            "Yabancı uyruklular Türk karasularında ve içsularında ticari avcılık yapamaz (Kanun m. 21).",
            "Gerekli Belgeler: Dilekçe, T.C. Kimlik fotokopisi (MERNİS), 2 vesikalık fotoğraf, Döner Sermaye dekontu.",
            "İşlem: SUBİS → Gerçek Kişi Ruhsat ekranından kayıt açılır, onay sonrası imza karşılığı teslim edilir.",
            "Geçerlilik Süresi: 5 yıldır; süre bitiminde veya kayıpta SUBİS üzerinden yenilenir.",
        ],
        "law": "1380 s. Kanun m. 3 & Yönetmelik m. 4–5: Ruhsatsız ticari avcılık (m. 36/a-1), ruhsatı göstermeme (m. 36/a-3), yabancı uyruklu avcılık (m. 36/f).",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 1 • RUHSATLANDIRMA",
        "title": "Balıkçı Gemisi Ruhsatı (Deniz & İçsu)",
        "bullets": [
            "Denizlerde yeni balıkçı gemisi ruhsatı verilmesi kapalıdır (Bakanlık yedek hak/özel izin hariç).",
            "Devir/Satış: Yeni malik adına Bağlama Kütüğü Ruhsatnamesi, noter satışı, vergi yazısı ve eski ruhsat aslı ile SUBİS'te devir yapılır.",
            "Vize: Gemi ruhsatları 2 yılda bir vize edilir; üst üste vizesi yapılmayan ruhsatlar iptal riski taşır.",
            "Boy / Motor Tadilatı: Liman Başkanlığı ölçümü ve Bakanlık limitlerine uygunluk teyidi şarttır.",
            "BAGİS: 12 metre ve üzeri tüm gemilerde BAGİS cihazının aktif ve çalışır olması zorunludur.",
        ],
        "law": "1380 s. Kanun m. 3/3 (m. 36/a-2) & 6/1 Ticari Tebliğ m. 46: Ruhsatsız gemi avcılığı ağır İPC; BAGİS ihlali ayrı yaptırıma tabidir.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 1 • RUHSATLANDIRMA",
        "title": "Amatör Belge, Özel İzinler ve Nakil / Menşe",
        "bullets": [
            "Amatör Balıkçı Belgesi (T.C.): İsteğe bağlı, 5 yıl geçerli. Misafir Amatör Belgesi (Yabancı): 2 yıl geçerli.",
            "Amatör balıkçılar yakaladıkları ürünü SATAMAZ ve ticari av aracı (ağ, parakete vb.) kullanamaz.",
            "Özel Avcılık İzinleri: Gırgır, trol, algarna (deniz salyangozu), kum midyesi, orkinos ve kılıç için SUBİS'ten sezonluk izin belgesi düzenlenir.",
            "Nakil / Menşe Belgesi: 50 kg üzeri veya tebliğ gereği zorunlu sevkiyatlarda düzenlenir; yasak dönem denetimlerinde temel kanıttır.",
        ],
        "law": "1380 s. Kanun m. 3/7 & 6/2 Amatör Tebliğ m. 4–7 (m. 36/a-5) • 6/1 Ticari Tebliğ m. 35–48.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 2 • AVCILIK DENETİMİ",
        "title": "Denetim Yetkisi ve Saha Hazırlığı",
        "bullets": [
            "Yetkililer: İl/İlçe Tarım Kontrol Görevlileri, Sahil Güvenlik, Jandarma, Emniyet ve Belediye Zabıtası.",
            "Denetim Çantası: Kontrol Kimliği, müteselsil numaralı Tespit/El Koyma tutanakları, kumpas/cetvel, terazi, mühür, güncel İPC El Kitabı ve kamera.",
            "Kontrol Noktaları: Deniz/içsu, balıkçı barınakları, karaya çıkış noktaları, yol/nakil araçları, haller, soğuk depolar ve perakende tezgahlar.",
            "Denetimi engelleyen veya bilgi/belge vermeyen kişilere doğrudan Madde 36/l uygulanır.",
        ],
        "law": "1380 s. Kanun m. 33–34 & m. 28 (m. 36/l): Kontrol görevlileri denetim, tutanak ve el koyma yetkisine sahiptir.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 2 • 1380 İPC SÜRECİ",
        "title": "İhlal Tespiti Halinde 6 Adımlı Evrak Akışı",
        "bullets": [
            "1. Tespit / Zapt Tutanağı: Koordinat, tarih/saat, kimlik, gemi no, tür, boy ölçümü, miktar ve ihlal maddesi (Kanun + Yönetmelik + Tebliğ) yazılır.",
            "2. El Koyma Tutanağı: Su ürünleri ve/veya av aracının cinsi, adedi, göz açıklığı ve yediemin belirtilir.",
            "3. İPC Kararı: Madde 36 bendi, gemi boy/gırgır katsayısı (x2 / x3) ve son 2 yılda tekerrür (SUBİS'ten!) kontrol edilerek hazırlanır.",
            "4. Tebligat (7201 s. K.): Elden imza veya PTT iadeli taahhütlü / e-Tebligat; tüm süreler tebliğle başlar.",
            "5. 15 Gün İtiraz / %25 Peşin İndirim (5326 s. K. m. 17/6) → Ödenmezse Vergi Dairesine tahsilat bildirimi.",
            "6. SUBİS İhlal Kaydı: Tekerrür (2 kat ceza) takibi için mutlaka sisteme işlenir.",
        ],
        "law": "5326 s. Kabahatler Kanunu m. 17/6 (%25 peşin indirim) & m. 27 (15 gün Sulh Ceza itiraz) • 1380 s. Kanun m. 36 (2 yıl içinde tekerrürde 2 kat ceza).",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 2 • EL KOYMA & MADDELER",
        "title": "El Konulan Ürünler ve Sık Uygulanan Maddeler",
        "bullets": [
            "Canlı Ürünler: Yaşama şansı olanlar tutanakla derhal suya iade edilir.",
            "Ölü – Tüketime Uygun: Muayene sonrası satılır veya sosyal yardım/askeri birliklere bağışlanır; bozulmuş olanlar imha edilir.",
            "Yasak Av Araçları (Misina ağ, elektroşok vb.): Mülkiyeti kamuya geçirilip kesinleşince komisyonca imha edilir.",
            "Sık Maddeler: 36/a (Ruhsat) • 36/d (Patlayıcı/Elektrik) • 36/e (Kirlilik) • 36/h (23/a-b Yasak Yer/Zaman/Boy/Araç) • 36/i (24/a-b Dip Trolü) • 36/j (25 Nakil/Satış).",
        ],
        "law": "Kritik Uyarı: Her ihlalde gemiye el konulmaz! Gemiye el koyma ve ruhsat iptali için daima güncel İPC El Kitabı kontrol edilmelidir.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 3 • YETİŞTİRİCİLİK",
        "title": "Yeni Tesis Kurulumu, Denetim ve Desteklemeler",
        "bullets": [
            "Kurulum Sırası: 1) Ön İzin Başvurusu → 2) Saha İncelemesi & Kurum Görüşleri (DSİ, ÇED, Liman, Milli Emlak) → 3) Ön İzin & Kesin Proje Onayı → 4) Kira Sözleşmesi → 5) Yetiştiricilik Belgesi.",
            "Mevcut Tesisler: Kapasite artışı, tür değişikliği ve devir işlemleri Bakanlık/İl Müdürlüğü onayı olmadan yapılamaz.",
            "Denetim: Kapasite aşımı, koordinat uyumu, çevre temizliği ve balık sağlığı düzenli kontrol edilir; pasif tesislerde belge iptali başlatılır.",
            "Desteklemeler: e-Fatura/müstahsil, sevk irsaliyesi ve yerinde hasat tespiti ile İcmal-1/2/3 süreçleri yürütülür.",
        ],
        "law": "1380 s. Kanun m. 13 & Yetiştiricilik Yönetmeliği: İzinsiz tesis kurma veya yönetmeliğe aykırılıkta Madde 36/c uygulanır.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 4 • KAYNAK YÖNETİMİ",
        "title": "Avlak Kiralama, Stok Tespiti ve Balıklandırma",
        "bullets": [
            "Avlak Kiralama: Göl, baraj ve akarsular öncelikle bölge Su Ürünleri Kooperatiflerine pazarlık usulüyle, yoksa ihale ile kiralanır.",
            "Stok Tespiti: Enstitü/Bakanlık koordinasyonunda örnekleme ağlarıyla yıllık avlanabilir kota (ton) ve kira bedeli hesaplanır.",
            "Balıklandırma: Tahsis edilen yavru balıklar su sıcaklığı adaptasyonuyla bırakılır; koordinat ve adetle Balıklandırma Tutanağı tutulup SUBİS'e işlenir.",
        ],
        "law": "1380 s. Kanun m. 4 & Su Ürünleri Üretiminde Kiralama Yönetmeliği: Kooperatif önceliği ve kota/kira takibi esastır.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 4 • ACİL MÜDAHALE",
        "title": "Toplu Balık Ölümleri ve Su Kirliliği İhbarları",
        "bullets": [
            "1. Aynı Gün İntikal: Kirlilik dalgası hızla uzaklaşır; derhal olay yerine gidilip fotoğraf/video çekilir.",
            "2. Anlık Ölçüm: Sahada Çözünmüş Oksijen (mg/L), Sıcaklık (°C), pH ve İletkenlik ölçülür.",
            "3. Su Numunesi: Deşarjın memba (üst), deşarj noktası ve mansap (alt) kısmından ayrı numuneler alınıp mühürlenir.",
            "4. Balık Numunesi: Yeni ölmüş/can çekişen (kokuşmamış) balıklar soğuk zincirle Veteriner Kontrol Enstitüsüne sevk edilir.",
            "5. Resmi Bildirim: Çevre İl Müdürlüğü, DSİ ve gerekirse Savcılığa bildirilir.",
        ],
        "law": "1380 s. Kanun m. 20 & m. 36/e: İstihsal yerlerine zararlı/kirletici madde dökülmesi ağır idari para cezasına ve adli takibata tabidir.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 5 • BARINAKLAR & SATIŞ",
        "title": "Balıkçı Barınakları ve Karaya Çıkış Kontrolleri",
        "bullets": [
            "Balıkçı Barınakları: Öncelikle kooperatiflere kiralanır; yılda en az 2 kez amaç dışı kullanım, hijyen/buzhane, atık ve güvenlik denetimi yapılır.",
            "Karaya Çıkış Noktaları: Ticari su ürünleri yalnızca ilan edilmiş noktalardan karaya çıkarılabilir.",
            "Satış Yeri / Nakil: Asgari boy limitleri (Hamsi 9 cm, İstavrit 13 cm, Palamut 25 cm, Lüfer 18 cm, Kalkan 45 cm) ölçülür.",
            "Yasak dönemde Stok Tespit / Nakil Belgesi olmayan ürünlere el konulur; 12 m+ gemilerde e-Seyir Defteri kontrol edilir.",
        ],
        "law": "Balıkçı Barınakları Yönetmeliği & 6/1 Ticari Tebliğ m. 47–49 • Yasak ürün nakil/satış: Kanun m. 25 & m. 36/j.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 6 • KOOPERATİF & İLK HAFTA",
        "title": "Kooperatifler, SUBİS ve Yeni Personel Kontrol Listesi",
        "bullets": [
            "Kooperatifler: Kuruluş, anasözleşme, KOOPBİS ve genel kurullarda Bakanlık Temsilcisi görevlendirmesi.",
            "İstatistik & Yazışmalar: Aylık/yıllık TÜİK-BSGM verileri, CİMER/EBYS (süresinde yanıt) ve kurumsal brifing.",
            "İlk Hafta 1–3: EBYS/SUBİS/SÜBS yetkileri → Kontrol Görevlisi Kimlik başvurusu → 1380 Kanun + 6/1 & 6/2 Tebliğ okuması.",
            "İlk Hafta 4–6: Güncel İPC El Kitabı indir → Saha/barınak/tesis tanıma gezisi → BSÜSY modül yetkilerinin açılması.",
        ],
        "law": "Hatırlatma: Tebliğler ve yıllık İPC tutarları dönemsel güncellenir; işlem öncesi daima BSÜSY → 1380 Mevzuat üzerinden kontrol ediniz.",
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

            add_rect(sl, 4.1, 2.35, 5.133, 0.46, C_RED)
            add_text(sl, 4.1, 2.41, 5.133, 0.36, "YENİ PERSONEL GÖREV VE MEVZUAT REHBERİ", size=12, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)

            add_text(sl, 1.0, 3.05, 11.333, 0.9, sd["title"], size=36, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
            add_text(sl, 1.2, 3.95, 10.933, 0.6, sd["subtitle"], size=17, bold=False, color=C_MUTED, align=PP_ALIGN.CENTER)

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
            add_text(sl, 0.65, 0.18, 9.0, 0.32, sd["badge"], size=11, bold=True, color=RGBColor(186, 230, 253))
            add_text(sl, 0.65, 0.50, 11.8, 0.62, sd["title"], size=24, bold=True, color=C_WHITE)

            tb = sl.shapes.add_textbox(Inches(0.75), Inches(1.55), Inches(11.85), Inches(4.25))
            tf = tb.text_frame
            tf.word_wrap = True
            for b_i, b_txt in enumerate(sd["bullets"]):
                p = tf.paragraphs[0] if b_i == 0 else tf.add_paragraph()
                p.space_after = Pt(11)
                r = p.add_run()
                r.text = f"•  {b_txt}"
                r.font.name = "Arial"
                r.font.size = Pt(15.5)
                r.font.color.rgb = C_DARK

            # Alt mevzuat kutusu
            add_rect(sl, 0.65, 5.88, 12.033, 0.95, C_BLUE_BG, line_rgb=RGBColor(147, 197, 253))
            add_rect(sl, 0.65, 5.88, 0.12, 0.95, RGBColor(29, 78, 216))
            add_text(sl, 0.92, 5.98, 11.6, 0.78, sd["law"], size=12.5, bold=True, color=C_BLUE_TX)

            # Footer
            add_text(sl, 0.65, 7.02, 9.0, 0.3, "Sinop İl Tarım ve Orman Müdürlüğü — Balıkçılık ve Su Ürünleri Şube Müdürlüğü", size=10, color=C_MUTED)
            add_text(sl, 11.2, 7.02, 1.5, 0.3, f"{idx} / {total}", size=10, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT)

    prs.save(OUT_PPTX)
    print(f"Generated {OUT_PPTX} ({total} slides)")

    # Ekranda önizleme için birebir 16:9 PDF sunum üret (PyMuPDF — sıfır dış bağımlılık)
    pdf_doc = fitz.open()
    W, H = 960.0, 540.0  # 16:9 pt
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

            pg.draw_rect(fitz.Rect(280, 168, W - 280, 200), fill=R_COL, color=None)
            pg.insert_textbox(fitz.Rect(280, 175, W - 280, 198), "YENİ PERSONEL GÖREV VE MEVZUAT REHBERİ", fontname="arb", fontsize=10.5, color=W_COL, align=1)

            pg.insert_textbox(fitz.Rect(70, 218, W - 70, 278), sd["title"], fontname="arb", fontsize=30, color=N_COL, align=1)
            pg.insert_textbox(fitz.Rect(90, 280, W - 90, 326), sd["subtitle"], fontname="ar", fontsize=14.5, color=M_COL, align=1)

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
            pg.insert_textbox(fitz.Rect(46, 38, W - 46, 82), sd["title"], fontname="arb", fontsize=20, color=W_COL, align=0)

            y_cur = 112.0
            for b_txt in sd["bullets"]:
                rect = fitz.Rect(52, y_cur, W - 52, y_cur + 56)
                rem = pg.insert_textbox(rect, f"•  {b_txt}", fontname="ar", fontsize=12.5, color=D_COL, align=0)
                lines_est = max(1, (len(b_txt) // 92) + 1)
                y_cur += lines_est * 18.5 + 11.0

            pg.draw_rect(fitz.Rect(46, 422, W - 46, 492), fill=BG_BLUE, color=(147 / 255, 197 / 255, 253 / 255), width=0.8)
            pg.draw_rect(fitz.Rect(46, 422, 54, 492), fill=B_LINE, color=None)
            pg.insert_textbox(fitz.Rect(66, 432, W - 56, 486), sd["law"], fontname="arb", fontsize=10.5, color=TX_BLUE, align=0)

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
    # 1. A5/2 (A6 — 105 x 148 mm) Cep El Kitabı
    build_booklet_pdf(OUT_A6, 298.08, 420.96, scale=0.78, title_meta="Şube İşlemleri El Kitabı (A5/2)")
    # 2. A5 (148 x 210 mm) Baskı Kitapçığı
    build_booklet_pdf(OUT_A5, 420.0, 595.0, scale=1.0, title_meta="Şube İşlemleri Kitapçığı (A5)")
    # 3. PowerPoint Sunum (.pptx + .pdf önizleme)
    build_presentation()
