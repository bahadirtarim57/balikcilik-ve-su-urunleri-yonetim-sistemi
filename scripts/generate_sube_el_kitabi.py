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
    body_pt = round(8.5 * scale, 2)
    h1_pt = round(10.6 * scale, 2)
    h2_pt = round(9.3 * scale, 2)
    box_pt = round(7.8 * scale, 2)
    tbl_pt = round(7.4 * scale, 2)
    cov_tc = round(11.5 * scale, 2)
    cov_il = round(10.2 * scale, 2)
    cov_sube = round(9.0 * scale, 2)
    cov_title = round(18.0 * scale, 2)
    cov_sub = round(9.0 * scale, 2)
    pad_box = max(5, int(round(7.5 * scale)))
    pad_cov = max(10, int(round(16 * scale)))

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
    line-height: 1.40;
    color: #1e293b;
    margin: 0;
    padding: 0;
}}

.cover-page {{
    text-align: center;
    padding-top: {int(10 * scale)}px;
}}
.cover-top {{
    background-color: #0d3b66;
    color: #ffffff;
    padding: {pad_cov}px {int(12 * scale)}px;
    border-radius: 6px;
    margin-bottom: {int(12 * scale)}px;
}}
.cover-top .tc {{ font-size: {cov_tc}pt; font-weight: bold; letter-spacing: 0.8px; margin-bottom: 3px; }}
.cover-top .il {{ font-size: {cov_il}pt; font-weight: bold; margin-bottom: 2px; }}
.cover-top .sube {{ font-size: {cov_sube}pt; color: #bae6fd; }}

.cover-title-box {{
    border: 1.8px solid #0d3b66;
    background-color: #f8fafc;
    border-radius: 8px;
    padding: {int(14 * scale)}px {int(12 * scale)}px;
    margin: {int(10 * scale)}px 0;
}}
.cover-badge {{
    display: inline-block;
    background-color: #b91c1c;
    color: #ffffff;
    font-size: {round(7.8 * scale, 2)}pt;
    font-weight: bold;
    padding: 4px 12px;
    border-radius: 12px;
    margin-bottom: 7px;
}}
.cover-main-title {{ font-size: {cov_title}pt; font-weight: bold; color: #0d3b66; margin: 5px 0 7px 0; line-height: 1.2; }}
.cover-sub {{ font-size: {cov_sub}pt; color: #475569; margin: 0; }}

.cover-law-box {{
    text-align: left;
    background-color: #eff6ff;
    border-left: 3.5px solid #1d4ed8;
    padding: {pad_box}px {int(10 * scale)}px;
    border-radius: 4px;
    margin: {int(10 * scale)}px 0;
}}
.cover-law-box h4 {{ margin: 0 0 4px 0; color: #1e3a8a; font-size: {round(8.4 * scale, 2)}pt; }}
.cover-law-box ul {{ margin: 0; padding-left: 14px; }}
.cover-law-box li {{ margin-bottom: 2px; font-size: {box_pt}pt; color: #1e293b; }}

.cover-credits {{
    margin-top: {int(12 * scale)}px;
    padding: {pad_box}px {int(10 * scale)}px;
    background-color: #f1f5f9;
    border-top: 2px solid #0d3b66;
    border-radius: 4px;
    font-size: {box_pt}pt;
    color: #0f172a;
}}
.cover-credits .cr-title {{ font-weight: bold; color: #b91c1c; font-size: {round(8.0 * scale, 2)}pt; margin-bottom: 3px; }}

.page-break {{ page-break-before: always; }}

h1.chapter-title {{
    background-color: #0d3b66;
    color: #ffffff;
    font-size: {h1_pt}pt;
    font-weight: bold;
    padding: {max(5, int(6.5 * scale))}px {max(7, int(10 * scale))}px;
    border-radius: 5px;
    margin: 0 0 8px 0;
}}

h2.section-title {{
    color: #0d3b66;
    font-size: {h2_pt}pt;
    font-weight: bold;
    border-bottom: 1.2px solid #cbd5e1;
    padding-bottom: 2.5px;
    margin: 9px 0 5px 0;
    page-break-after: avoid;
}}

p {{ margin: 0 0 5px 0; }}
ul, ol {{ margin: 2.5px 0 6.5px 0; padding-left: 15px; }}
li {{ margin-bottom: 2px; }}

.law-box {{
    background-color: #eff6ff;
    border-left: 3px solid #1d4ed8;
    border-top: 1px solid #dbeafe;
    border-right: 1px solid #dbeafe;
    border-bottom: 1px solid #dbeafe;
    padding: {pad_box}px {max(6, int(8.5 * scale))}px;
    margin: 5px 0 8px 0;
    border-radius: 4px;
    page-break-inside: avoid;
}}
.law-box-title {{ font-weight: bold; color: #1e3a8a; font-size: {box_pt}pt; margin-bottom: 2.5px; }}
.law-box p, .law-box li {{ font-size: {box_pt}pt; color: #1e293b; }}

.note-box {{
    background-color: #fefce8;
    border-left: 3px solid #ca8a04;
    border-top: 1px solid #fef08a;
    border-right: 1px solid #fef08a;
    border-bottom: 1px solid #fef08a;
    padding: {pad_box}px {max(6, int(8.5 * scale))}px;
    margin: 5px 0 8px 0;
    border-radius: 4px;
    page-break-inside: avoid;
}}
.note-box-title {{ font-weight: bold; color: #854d0e; font-size: {box_pt}pt; margin-bottom: 2.5px; }}
.note-box p, .note-box li {{ font-size: {box_pt}pt; color: #3f3f46; }}

.warn-box {{
    background-color: #fef2f2;
    border-left: 3px solid #dc2626;
    border-top: 1px solid #fecaca;
    border-right: 1px solid #fecaca;
    border-bottom: 1px solid #fecaca;
    padding: {pad_box}px {max(6, int(8.5 * scale))}px;
    margin: 5px 0 8px 0;
    border-radius: 4px;
    page-break-inside: avoid;
}}
.warn-box-title {{ font-weight: bold; color: #991b1b; font-size: {box_pt}pt; margin-bottom: 2.5px; }}
.warn-box p, .warn-box li {{ font-size: {box_pt}pt; color: #1e293b; }}

table.data-table {{
    width: 100%;
    border-collapse: collapse;
    margin: 5px 0 8px 0;
    font-size: {tbl_pt}pt;
}}
table.data-table th {{
    background-color: #0d3b66;
    color: #ffffff;
    font-weight: bold;
    text-align: left;
    padding: 4px 5.5px;
    border: 1px solid #0d3b66;
}}
table.data-table td {{
    padding: 3.5px 5.5px;
    border: 1px solid #cbd5e1;
    vertical-align: top;
}}
table.data-table tr:nth-child(even) td {{ background-color: #f8fafc; }}

table.toc-table {{ width: 100%; border-collapse: collapse; margin-top: 4px; }}
table.toc-table td {{ padding: 3.5px 6px; border-bottom: 1px dashed #cbd5e1; font-size: {round(body_pt * 0.96, 2)}pt; }}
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
        <div class="cover-badge">KAPSAMLI GÖREV, İŞ AKIŞI VE MEVZUAT REHBERİ</div>
        <div class="cover-main-title">ŞUBE İŞLEMLERİ<br/>EL KİTABI</div>
        <p class="cover-sub">
            Ruhsatlandırma • Amatör &amp; Ticari Avcılık (6/1 &amp; 6/2) • 1380 İPC Süreci • Yetiştiricilik •<br/>
            Desteklemeler &amp; ÖTV'siz Yakıt • Kaynak Yönetimi • Barınaklar • IUU • Yıllık İş Takvimi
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
        <tr class="toc-main"><td>BÖLÜM 1 — RUHSATLANDIRMA İŞLEMLERİ (SUBİS)</td></tr>
        <tr><td>1.1. Gerçek Kişi Ruhsatı • 1.2. Balıkçı Gemisi Ruhsatı • 1.3. Amatör Belge • 1.4. Özel İzin &amp; Nakil</td></tr>

        <tr class="toc-main"><td>BÖLÜM 2 — DENİZLERDE VE İÇSULARDA AMATÖR AVCILIK (6/2 TEBLİĞ)</td></tr>
        <tr><td>2.1. Denizlerde Olta, İğne, Çapari, Serpme, Zıpkın &amp; 5 kg Limiti • 2.2. İçsularda Amatör Kurallar &amp; Sinop Yasakları</td></tr>

        <tr class="toc-main"><td>BÖLÜM 3 — DENİZLERDE VE İÇSULARDA TİCARİ AVCILIK (6/1 TEBLİĞ)</td></tr>
        <tr><td>3.1. Karadeniz/Sinop Genel Yasaklar, Kalkan, Algarna, BAGİS • 3.2. İçsularda Ticari Avcılık Şartları</td></tr>

        <tr class="toc-main"><td>BÖLÜM 4 — AVCILIK DENETİMİ VE 1380 İPC SÜRECİ</td></tr>
        <tr><td>4.1. Saha Hazırlığı • 4.2. 6 Adımlı Evrak &amp; Tahsilat Akışı • 4.3. El Koyma &amp; Tasfiye • 4.4. Sık İhlal Maddeleri</td></tr>

        <tr class="toc-main"><td>BÖLÜM 5 — SU ÜRÜNLERİ YETİŞTİRİCİLİĞİ VE ÇED SÜREÇLERİ</td></tr>
        <tr><td>5.1. Yeni Tesis Kurulumu &amp; ÇED Eşikleri • 5.2. Kuluçkahane, Kira, Balık Sağlığı &amp; Periyodik Denetimler</td></tr>

        <tr class="toc-main"><td>BÖLÜM 6 — DESTEKLEMELER, ÖTV'SİZ YAKIT VE KREDİLER</td></tr>
        <tr><td>6.1. Küçük Ölçekli Balıkçılık &amp; Kadın Balıkçı Desteği • 6.2. Yetiştiricilik Destekleri • 6.3. ÖTV'siz Yakıt &amp; Ziraat Kredi</td></tr>

        <tr class="toc-main"><td>BÖLÜM 7 — KAYNAK YÖNETİMİ, STOK TESPİTİ VE ACİL MÜDAHALE</td></tr>
        <tr><td>7.1. Avlak Kiralama &amp; Stok Tespiti • 7.2. Balıklandırma • 7.3. Toplu Balık Ölümleri &amp; Kirlilikte Numune Alma</td></tr>

        <tr class="toc-main"><td>BÖLÜM 8 — BARINAKLAR, STOK SAYIMI, AV SERTİFİKASI (IUU) VE ÖZEL İZİNLER</td></tr>
        <tr><td>8.1. Balıkçı Barınakları &amp; Karaya Çıkış • 8.2. Soğuk Hava Stok Sayımı • 8.3. Av Sertifikası (IUU), CITES, Hayalet Ağ, Bilimsel İzin</td></tr>

        <tr class="toc-main"><td>BÖLÜM 9 — KOOPERATİFLER, DÖNER SERMAYE, SUBİS VE YAZIŞMALAR</td></tr>
        <tr><td>9.1. Su Ürünleri Kooperatifleri • 9.2. Döner Sermaye, SUBİS, İstatistik &amp; CİMER / EBYS</td></tr>

        <tr class="toc-main"><td>BÖLÜM 10 — KURUMLAR ARASI KOORDİNASYON, YILLIK TAKVİM VE İLK HAFTA LİSTESİ</td></tr>
        <tr><td>10.1. Hangi İş Hangi Kurumla? • 10.2. Ay Ay Yıllık Şube İş Takvimi • 10.3. Yeni Personel İlk Hafta Listesi</td></tr>
    </table>
</div>

<!-- BÖLÜM 1 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 1 — RUHSATLANDIRMA İŞLEMLERİ (SUBİS)</h1>
    <h2 class="section-title">1.1. Gerçek Kişiler İçin Su Ürünleri Ruhsat Tezkeresi</h2>
    <ul>
        <li><b>Kimler Alabilir?</b> T.C. vatandaşı, 18 yaşını doldurmuş (18 yaş altı noter onaylı veli muvafakati), ticari faaliyete yasal engeli olmayan kişiler. Yabancılar Türk sularında ticari avcılık yapamaz (<b>Kanun m. 21, m. 36/f</b>).</li>
        <li><b>Belgeler &amp; İşlem:</b> Dilekçe, kimlik (MERNİS), 2 vesikalık fotoğraf, Döner Sermaye dekontu. SUBİS'ten kayıt açılır, onay sonrası imza karşılığı teslim edilir.</li>
        <li><b>Geçerlilik:</b> <b>5 yıl</b> geçerlidir; süre bitiminde veya kayıpta SUBİS'ten yenilenir.</li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat — 1380 s. Kanun m. 3 &amp; Su Ürünleri Yönetmeliği m. 4–5</div>
        <p>Ruhsatsız ticari avlanan kişiye <b>m. 36/a-1</b>, ruhsatı yanında bulundurmayan/göstermeyene <b>m. 36/a-3</b> uygulanır.</p>
    </div>

    <h2 class="section-title">1.2. Balıkçı Gemisi Ruhsat Tezkeresi (Deniz &amp; İçsu)</h2>
    <ul>
        <li><b>Yeni Ruhsat Kapalıdır:</b> Denizlerde filo kapasitesini korumak için yeni gemi ruhsatı verilmez (Bakanlık yedek hak/özel izin hariç). İşlemler devir, vize ve izinli tadilatla yürür.</li>
        <li><b>Devir / Satış:</b> Yeni malik adına Bağlama Kütüğü Ruhsatnamesi, noter satış senedi, vergi yazısı, eski ruhsat aslı ve döner sermaye dekontu ile SUBİS'te devir yapılır.</li>
        <li><b>Vize:</b> Gemi ruhsatları <b>2 yılda bir</b> vize edilir; üst üste vizesi yapılmayan gemi ruhsatları <b>iptal riski</b> taşır!</li>
        <li><b>Boy / Motor Tadilatı:</b> Liman Başkanlığı ölçümü ve Bakanlık (BSGM) limitlerine uygunluk teyidi olmadan işlem yapılmaz.</li>
        <li><b>İçsu Gemisi:</b> Göl/baraj kiralama sözleşmesi veya kooperatif tahsis belgesi + tekne ölçüm belgesi aranır.</li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat — Kanun m. 3/3 (m. 36/a-2) &amp; 6/1 Tebliğ m. 46</div>
        <p>Ruhsatsız gemi avcılığına ağır İPC uygulanır. <b>12 metre ve üzeri</b> tüm balıkçı gemilerinde <b>BAGİS</b> cihazının aktif olması zorunludur.</p>
    </div>

    <h2 class="section-title">1.3. Amatör &amp; Misafir Amatör Belgesi ve 1.4. Özel İzinler / Nakil</h2>
    <ul>
        <li><b>Amatör Balıkçı Belgesi (T.C.):</b> İsteğe bağlı, <b>5 yıl</b> geçerli. <b>Misafir Amatör Belgesi (Yabancı):</b> Pasaport/ikametle <b>2 yıl</b> geçerli.</li>
        <li><b>Özel Avcılık İzinleri:</b> Gırgır, trol, algarna (deniz salyangozu), kum midyesi, orkinos ve kılıç için gemi ruhsatına ek SUBİS'ten sezonluk <b>İzin Belgesi</b> düzenlenir.</li>
        <li><b>Nakil / Menşe Belgesi:</b> Karaya çıkış noktalarından veya tesislerden sevk edilen 50 kg üzeri (veya tebliğ gereği zorunlu) ürünlerde düzenlenir.</li>
    </ul>
</div>

<!-- BÖLÜM 2 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 2 — DENİZLERDE VE İÇSULARDA AMATÖR AVCILIK (6/2 TEBLİĞ)</h1>

    <h2 class="section-title">2.1. Denizlerde Amatör Avcılık Kuralları (6/2 Tebliğ m. 16)</h2>
    <ul>
        <li><b>Olta ve İğne Sayısı:</b> Bir amatör avcı; her bir olta takımındaki iğne sayısı <b>6 adedi geçmemek şartıyla en fazla 4 olta takımı</b> ve iğne sayısı <b>15 adedi geçmemek kaydıyla 1 adet çapari</b> kullanabilir.</li>
        <li><b>Serpme Ağı:</b> Denizlerde serbesttir; ancak kapalı iken yerden yüksekliği <b>3 metreyi geçemez</b> ve göz açıklığı <b>28 mm'den küçük olamaz</b>.</li>
        <li><b>Günlük Miktar Limiti:</b> Kişi başı günlük alıkonulabilir toplam miktar en fazla <b>5 kg</b>'dır (yakalanan tek balık 5 kg'ı aşarsa sadece 1 adet alınabilir; adet sınırı olan türlerde adet sınırı esas alınır).</li>
        <li><b>Yasak Araçlar:</b> Çırpma/çarpma, bırakma olta, parakete, pinter, sepet, uzatma/trol/tırıvırı ağları, patlayıcı/zehirli maddeler kesinlikle yasaktır.</li>
        <li><b>Zıpkın / Sualtı Tüfeği:</b> Yalnızca <b>serbest dalışla (tüpsüz / nefesle)</b> yapılabilir; gün batımından gün doğumuna kadar <b>gece avı ve ışık kaynağı</b> kullanımı, balıkçı barınakları/limanlar ve plajlarda atış yasaktır.</li>
        <li><b>Satış Yasağı:</b> Amatör avcılıkla yakalanan hiçbir su ürünü satılamaz, ticari amaçla nakledilemez.</li>
    </ul>

    <table class="data-table">
        <thead>
            <tr>
                <th style="width:28%;">Deniz Türü</th>
                <th style="width:22%;">Asgari Boy</th>
                <th style="width:24%;">Günlük Limit</th>
                <th style="width:26%;">Özel Not</th>
            </tr>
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

    <h2 class="section-title">2.2. İçsularda Amatör Avcılık Kuralları (6/2 Tebliğ m. 13)</h2>
    <ul>
        <li><b>Olta ve İğne Sayısı:</b> Bir amatör balıkçı en fazla <b>4 olta takımı</b>, olta başına en fazla <b>3 iğne</b> kullanabilir. <b>Alabalık avında</b> ise en fazla <b>2 olta takımı</b> ve her oltada en fazla <b>2 iğne</b> kullanılabilir!</li>
        <li><b>Alabalıkta Yem Kuralı:</b> Akarsularda her türlü <b>doğal yem yasaktır</b>, sadece <b>yapay yem</b> (meps/kaşık/sineklik) kullanılabilir.</li>
        <li><b>İçsularda Kesin Yasak Araçlar:</b> Tırıvırı/paraşüt, germe/uzatma/serpme ağ (yemlik uzatma ağı hariç), <b>zıpkın/sualtı tüfeği</b>, parakete, pinter, sepet, çökertme, bırakma olta, çırpma ve birden fazla iğneli küspe avlakta <b>bulundurulamaz ve kullanılamaz</b>.</li>
        <li><b>Yer Yasakları:</b> Ek-4 (tam yasak) ve Ek-5 (kısmi yasak) içsular ile balık geçitleri, bent ve regülatörlerin belirlenen mesafelerinde avcılık yasaktır.</li>
    </ul>

    <table class="data-table">
        <thead>
            <tr>
                <th style="width:26%;">İçsu Türü</th>
                <th style="width:18%;">Asgari Boy</th>
                <th style="width:20%;">Günlük Limit</th>
                <th style="width:36%;">Sinop İli Yasak Dönemi (6/2)</th>
            </tr>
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

    <div class="law-box">
        <div class="law-box-title">Mevzuat — 1380 s. Kanun m. 3/7 &amp; m. 36/a-5 (6/2 Amatör Tebliğ)</div>
        <p>Amatör avcılık kurallarına aykırılıkta <b>m. 36/a-5</b> uygulanır; tırıvırı, elektrik veya patlayıcı kullanımında ağır cezai ve adli yaptırım devreye girer.</p>
    </div>
</div>

<!-- BÖLÜM 3 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 3 — DENİZLERDE VE İÇSULARDA TİCARİ AVCILIK (6/1 TEBLİĞ)</h1>

    <h2 class="section-title">3.1. Denizlerde Ticari Avcılık ve Karadeniz / Sinop Kuralları</h2>
    <ul>
        <li><b>Genel Av Yasağı (Gırgır &amp; Dip Trolü):</b> Karadeniz'de <b>15 Nisan – 31 Ağustos</b> tarihleri arasında gırgır ve dip trolü ile avcılık yasaktır (1 Eylül'de sezon açılır). Küçük ölçekli uzatma ağları ve olta/parakete tür yasaklarına uymak şartıyla devam edebilir.</li>
        <li><b>Derinlik ve Kıyı Mesafesi:</b> Gırgır ağları <b>24 metreden sığ sularda</b> atılamaz. Dip trolü karasularımızda kıyıdan itibaren <b>3 mil</b> mesafe içerisinde ve <b>6/1 Tebliğ m. 7 &amp; m. 9</b>'da koordinatları verilen Sinop/Karadeniz özel yasak sahalarında tamamen yasaktır!</li>
        <li><b>Kalkan Avcılığı:</b> <b>15 Nisan – 15 Haziran</b> arasında her türlü av aracıyla yasaktır. Kalkan uzatma ağlarında göz açıklığı <b>400 mm'den küçük olamaz</b>; asgari boy <b>45 cm</b>'dir.</li>
        <li><b>Algarna (Deniz Salyangozu):</b> <b>1 Mayıs – 31 Ağustos</b> tarihleri arasında algarna ile avcılık yasaktır (dalış/sepet kuralları ayrıdır). Kıyıdan <b>500 metre</b> mesafe ve gece avı yasaklarına dikkat edilir.</li>
        <li><b>Işıkla Avcılık &amp; Hamsi Kotası:</b> Karadeniz'de ışıkla avcılık yasaktır. Hamsi avcılığında Bakanlıkça belirlenen <b>yıllık kota ve nakil/karaya çıkış</b> kuralları uygulanır.</li>
        <li><b>BAGİS ve e-Seyir Defteri:</b> 12 m üzeri gemilerde BAGİS sürekli açık olmalı (arıza halinde derhal İl Müdürlüğüne bildirim + 48 saat kuralı), e-Seyir Defteri günlük doldurulmalıdır.</li>
    </ul>

    <table class="data-table">
        <thead>
            <tr>
                <th style="width:32%;">Karadeniz Ticari Tür</th>
                <th style="width:18%;">Asgari Boy</th>
                <th style="width:50%;">Kritik Tebliğ Kuralı (6/1)</th>
            </tr>
        </thead>
        <tbody>
            <tr><td><b>Hamsi</b></td><td>9 cm</td><td>Kota + boy altı oran kontrolü (%15 tolerans sınırı)</td></tr>
            <tr><td><b>İstavrit / Mezgit / Barbun / Tekir</b></td><td>13 cm</td><td>Trol/uzatma göz açıklığı ve boy denetimi</td></tr>
            <tr><td><b>Lüfer</b></td><td>18 cm</td><td>18 cm altı (defne yaprağı/çinekop) kesin yasak</td></tr>
            <tr><td><b>Palamut</b></td><td>25 cm</td><td>15 Nisan–14 Ağustos arası yasak (15 Ağustos'ta çapari açılır)</td></tr>
            <tr><td><b>Kalkan / Pisi</b></td><td>45 cm / 20 cm</td><td>Kalkan: 15 Nis–15 Haz yasak, min. 400 mm ağ</td></tr>
            <tr><td><b>Kefal (Has / Altınbaş / Rus)</b></td><td>30 / 20 / 20 cm</td><td>Türe göre boy kontrolü</td></tr>
        </tbody>
    </table>

    <h2 class="section-title">3.2. İçsularda Ticari Avcılık Şartları (6/1 Tebliğ m. 35–42)</h2>
    <ul>
        <li><b>Kiralama &amp; Ruhsat Şartı:</b> İçsularda ticari avcılık yalnızca <b>kiralanmış avlak sahalarında</b>, kiracı kooperatif/kişinin bildirdiği ruhsatlı balıkçılar ve içsu balıkçı gemileriyle yapılabilir.</li>
        <li><b>Sinop İli İçsu Ticari Zaman Yasağı (m. 37/1-c):</b> Sazangiller için <b>1 Nisan – 30 Haziran</b> tarihleri arasında tüm içsularda ticari avcılık yasaktır!</li>
        <li><b>Ağ Göz Açıklığı ve Misina Yasağı:</b> İçsularda <b>monofilament (tek katlı misina) ağların</b> bulundurulması ve kullanımı tamamen yasaktır. Uzatma/fanyalı ağ göz açıklıkları ve pinter kuralları 6/1 Tebliğ'deki tür limitlerine uygun olmalıdır.</li>
        <li><b>Kerevit / Kurbağa / Sülük:</b> Kerevit avcılığı <b>1 Kasım – 30 Haziran</b> arası yasaktır (asgari boy 10 cm). Kurbağa ve sülük toplama için Bakanlık izin/kota ve menşe şartı aranır.</li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat — Kanun m. 23/a–b (m. 36/h) &amp; m. 24/a–b (m. 36/i)</div>
        <p>Yer, zaman, boy ve av aracı ihlallerinde <b>m. 36/h</b> (12–22 m gemide <b>x2</b>, &gt;22 m ve gırgırda <b>x3</b> katı); yasak dip trolünde <b>m. 36/i</b> uygulanır.</p>
    </div>
</div>

<!-- BÖLÜM 4 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 4 — AVCILIK DENETİMİ VE 1380 İPC SÜRECİ</h1>

    <h2 class="section-title">4.1. Denetim Yetkisi ve Saha Hazırlığı</h2>
    <ul>
        <li><b>Yetkililer:</b> İl/İlçe Tarım Kontrol Görevlileri, Sahil Güvenlik, Jandarma, Emniyet ve Belediye Zabıtası (satış yerleri).</li>
        <li><b>Denetim Çantası:</b> Kontrol Görevlisi Kimlik Kartı, müteselsil numaralı Tespit/Zapt Tutanağı, El Koyma Tutanağı, İPC Karar Formu, kumpas/cetvel, terazi, mühür, güncel <b>İPC El Kitabı</b> ve kamera.</li>
    </ul>

    <h2 class="section-title">4.2. İhlal Tespiti Halinde 6 Adımlı Evrak ve Tahsilat Akışı</h2>
    <ol>
        <li><b>Tespit / Zapt Tutanağı:</b> Koordinat/mevki, tarih/saat, kimlik-adres, gemi adı/ruhsat no, tür, boy ölçümü, miktar ve ihlal edilen <b>Kanun + Yönetmelik + Tebliğ</b> maddesi açıkça yazılır (imzadan kaçınırsa <i>"İmzadan imtina etmiştir"</i> şerhi).</li>
        <li><b>El Koyma Tutanağı:</b> Su ürünleri ve/veya istihsal vasıtasının cinsi, adedi, göz açıklığı ve yediemin kaydı yazılır.</li>
        <li><b>İPC Kararı:</b> Kanun m. 36 bendi, gemi boy/gırgır katsayısı ve <b>son 2 yılda tekerrür</b> (SUBİS'ten kontrol!) dikkate alınarak hazırlanır, İl/İlçe Müdürü onayına sunulur.</li>
        <li><b>Tebligat (7201 s. Kanun):</b> Elden imza veya PTT iadeli taahhütlü / e-Tebligat. <b>Tüm yasal süreler tebliğ tarihinde başlar.</b></li>
        <li><b>İtiraz, %25 Peşin İndirim ve Tahsilat (5326 s. K. m. 17 &amp; m. 27):</b> Tebliğden itibaren <b>15 gün</b> içinde Sulh Ceza Hakimliğine itiraz edilebilir; 15 gün içinde peşin ödemede <b>%25 (1/4) indirim</b> uygulanır. Ödenmeyen kesinleşmiş cezalar <b>Vergi Dairesine / Malmüdürlüğüne</b> bildirilir.</li>
        <li><b>SUBİS Kaydı:</b> 2 yıl içinde tekerrürde <b>2 kat ceza</b> takibi için SUBİS'e işlenir.</li>
    </ol>

    <h2 class="section-title">4.3. El Konulan Ürünler, Mülkiyetin Kamuya Geçirilmesi ve Tasfiye</h2>
    <ul>
        <li><b>Canlı Ürünler:</b> Yaşama şansı olanlar tutanakla derhal <b>suya iade edilir</b>.</li>
        <li><b>Ölü – Tüketime Uygun:</b> Muayene sonrası <b>satılır</b> (geliri hazineye) veya sosyal yardım/askeri birliklere <b>bağışlanır</b>; bozulmuş olanlar <b>imha edilir</b>.</li>
        <li><b>Tasfiye / İmha Komisyonu:</b> Mülkiyeti kamuya geçirilen yasak av araçları (misina ağ, elektroşok vb.) kesinleşince komisyon tutanağıyla <b>imha edilir</b>; yasal kullanıma uygun vasıtalar <b>Milli Emlak / Defterdarlık</b> aracılığıyla tasfiye edilir.</li>
    </ul>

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
            <tr><td><b>m. 36/j</b></td><td>m. 25</td><td>Yasak ürün nakli, satışı, imalatta kullanım</td><td>Ürünlere el konulur</td></tr>
            <tr><td><b>m. 36/l</b></td><td>m. 28</td><td>Bilgi/belge vermeme, denetimi engelleme</td><td>Kolluk desteği</td></tr>
        </tbody>
    </table>
</div>

<!-- BÖLÜM 5 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 5 — SU ÜRÜNLERİ YETİŞTİRİCİLİĞİ VE ÇED SÜREÇLERİ</h1>

    <h2 class="section-title">5.1. Yeni Yetiştiricilik Tesisi Kurulumu ve ÇED Eşikleri</h2>
    <ol>
        <li><b>Ön İzin Başvurusu:</b> Dilekçe, saha koordinatları (UTM/Coğrafi), tür ve yıllık kapasite (ton/yıl) ile başvurulur.</li>
        <li><b>Saha İncelemesi ve Kurum Görüşleri:</b> Teknik ekip sahayı inceler; <b>DSİ, Çevre Şehircilik (ÇED), Liman Başkanlığı, Kültür ve Turizm, Milli Emlak / Orman</b> görüşleri toplanır.</li>
        <li><b>ÇED Yönetmeliği Kapasite Eşikleri:</b>
            <ul>
                <li><b>30 ton/yıl altı:</b> ÇED Kapsam Dışı / Muafiyet görüşü.</li>
                <li><b>30 – 1.000 ton/yıl arası:</b> Seçme-Eleme Kriterleri (EK-2 — <i>ÇED Gerekli Değildir</i> kararı).</li>
                <li><b>1.000 ton/yıl ve üzeri:</b> EK-1 kapsamı (<i>ÇED Olumlu</i> kararı zorunlu).</li>
            </ul>
        </li>
        <li><b>Ön İzin → Kesin Proje → Kira Sözleşmesi → Yetiştiricilik Belgesi:</b> Onaylı proje ile su/kara alanı kiralanır; tesis projeye uygun kurulunca <b>Yetiştiricilik Belgesi</b> düzenlenip SÜBS'e işlenir.</li>
    </ol>

    <h2 class="section-title">5.2. Kuluçkahane, Kira Takibi, Balık Sağlığı ve Denetimler</h2>
    <ul>
        <li><b>Kuluçkahane (Yavru Üretim) İzni:</b> Yavru balık/yumurta üretimi için ayrı kuluçkahane projesi ve biyogüvenlik şartları onaylanır.</li>
        <li><b>Kapasite Artışı / Tür Değişikliği / Devir:</b> Revize proje ve Bakanlık/İl Müdürlüğü onayı olmadan tesis devredilemez veya büyütülemez.</li>
        <li><b>Yıllık Kira &amp; Pasif Tesis Takibi:</b> Su alanı kira tahakkuklarının zamanında ödenmesi ve üretim yapmayan pasif tesislerin iptal süreci takip edilir.</li>
        <li><b>Balık Sağlığı, İlaç ve Çevresel İzleme:</b> Salgın balık hastalığı şüphesinde <b>Hayvan Sağlığı Şubesi</b> ve <b>Veteriner Kontrol Enstitüsü</b> ile ortak numune alınır; antibiyotik/ilaç kalıntı süreleri (arınma süresi) ve deniz kafeslerinde su kalitesi izleme raporları denetlenir.</li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat — 1380 s. Kanun m. 13 &amp; Su Ürünleri Yetiştiriciliği Yönetmeliği</div>
        <p>İzinsiz tesis kuranlara veya Yetiştiricilik Yönetmeliğine aykırı hareket edenlere <b>Kanun m. 36/c</b> uygulanır.</p>
    </div>
</div>

<!-- BÖLÜM 6 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 6 — DESTEKLEMELER, ÖTV'SİZ YAKIT VE KREDİLER</h1>

    <h2 class="section-title">6.1. Küçük Ölçekli Balıkçılık Desteklemesi (12 m Altı &amp; İçsu)</h2>
    <ul>
        <li><b>Kapsam:</b> Denizlerde <b>12 metreden küçük</b> (11,99 m dahil) ve <b>içsulardaki tüm</b> geçerli ruhsatlı balıkçı gemileri yararlanır.</li>
        <li><b>Kadın Balıkçı Ek Desteği:</b> Geminin sahibi veya ortağı <b>kadın balıkçı</b> ise destekleme tutarı mevzuatta belirlenen oranda (%25–35) <b>artırımlı</b> ödenir.</li>
        <li><b>Şartlar:</b> Güncel SUBİS ruhsatı ve <b>vizesinin geçerli</b> olması, başvuru döneminde dilekçe ve <b>Balıkçı Anketi</b> doldurulması zorunludur. İcmal-1 askısı sonrası ödeme listesi Bakanlığa gönderilir.</li>
    </ul>

    <h2 class="section-title">6.2. Su Ürünleri Yetiştiriciliği Desteklemeleri</h2>
    <ul>
        <li>Her yıl yayımlanan Tebliğ kapsamında e-Fatura/müstahsil makbuzu, sevk irsaliyesi, SÜBS stok/hasat kayıtları ve <b>yerinde hasat tespiti</b> tutanakları incelenerek İcmal-1/2/3 süreçleri yürütülür.</li>
    </ul>

    <h2 class="section-title">6.3. ÖTV'siz Yakıt ve Ziraat Bankası Sübvansiyonlu Krediler</h2>
    <ul>
        <li><b>ÖTV'siz Yakıt (Akaryakıt):</b> Balıkçı gemilerinin ÖTV'siz yakıt alım defteri / alım izni için geminin SUBİS'te <b>aktif ruhsatlı ve vizeli</b> olduğunun teyidi ve Liman Başkanlığı koordinasyonu sağlanır.</li>
        <li><b>Ziraat Bankası Sübvansiyonlu Kredi / IPARD / KKYDP:</b> Balıkçı ve yetiştiricilerin düşük faizli yatırım/işletme kredisi veya hibe başvurularında şube teknik personelince <b>uygunluk / keşif ve proje inceleme raporu</b> düzenlenir.</li>
    </ul>
</div>

<!-- BÖLÜM 7 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 7 — KAYNAK YÖNETİMİ, STOK TESPİTİ VE ACİL MÜDAHALE</h1>

    <h2 class="section-title">7.1. İçsu Avlak Sahası Kiralama ve Stok Tespiti</h2>
    <ul>
        <li>Göl, baraj ve akarsuların avcılık hakkı öncelikle bölge <b>Su Ürünleri Kooperatiflerine</b> pazarlık usulüyle, yoksa ihale ile kiralanır (<b>Kanun m. 4 &amp; Kiralama Yönetmeliği</b>).</li>
        <li>Enstitü/Bakanlık koordinasyonunda örnekleme ağlarıyla <b>Stok Tespiti</b> yapılarak yıllık avlanabilir kota (ton) ve muhammen kira bedeli belirlenir.</li>
    </ul>

    <h2 class="section-title">7.2. Balıklandırma (Yavru Balık Salımı)</h2>
    <p>Bakanlık üretim istasyonlarından tahsis edilen yavru balıklar (sazan, kalkan, alabalık vb.) su sıcaklığı adaptasyonuyla kaynaklara bırakılır; koordinat, adet ve sıcaklık bilgileriyle <b>Balıklandırma Tutanağı</b> tutulup SUBİS'e işlenir.</p>

    <h2 class="section-title">7.3. Toplu Balık Ölümleri ve Su Kirliliğinde Acil Müdahale</h2>
    <ol>
        <li><b>Aynı Gün İntikal:</b> Kirlilik dalgası hızla uzaklaşır; gecikmeden olay yerine gidilir, deşarj/renk/koku fotoğraflanır.</li>
        <li><b>Anlık Ölçüm:</b> Sahada Çözünmüş Oksijen (mg/L), Sıcaklık (°C), pH ve İletkenlik ölçülüp tutanağa yazılır.</li>
        <li><b>Su Numunesi:</b> Deşarjın <b>memba (üst), deşarj noktası ve mansap (alt)</b> kısmından ayrı numuneler alınır, mühürlenir ve soğuk zincirle laboratuvara gönderilir.</li>
        <li><b>Balık Numunesi:</b> <b>Yeni ölmüş veya can çekişen</b> (kokuşmamış) balıklar buz aküsüyle <b>Veteriner Kontrol Enstitüsüne</b> sevk edilir.</li>
        <li><b>Bildirim:</b> Çevre İl Müdürlüğü, DSİ ve gerekirse Savcılığa bildirilir; fail tespitinde <b>Kanun m. 20 &amp; m. 36/e</b> uygulanır.</li>
    </ol>
</div>

<!-- BÖLÜM 8 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 8 — BARINAKLAR, STOK SAYIMI, IUU VE ÖZEL İZİNLER</h1>

    <h2 class="section-title">8.1. Balıkçı Barınakları ve Karaya Çıkış Noktaları</h2>
    <ul>
        <li><b>Barınak Kiralama &amp; Denetim:</b> Öncelik kooperatiflerdedir. Yılda en az 2 kez amaç dışı kullanım (yat işgali), hijyen/buzhane, atık yağ/çöp ve güvenlik kontrolü yapılıp <b>Barınak Denetim Formu</b> düzenlenir (<b>Balıkçı Barınakları Yönetmeliği</b>).</li>
        <li><b>Karaya Çıkış Noktaları:</b> Ticari ürünler yalnızca ilan edilmiş noktalardan karaya çıkarılır; tezgah/hal/nakilde asgari boy ve belge kontrolü yapılır.</li>
    </ul>

    <h2 class="section-title">8.2. Yasak Sezon Öncesi Soğuk Hava Deposu Stok Sayımı</h2>
    <p><b>15 Nisan</b> av yasağı başlamadan hemen önce (genellikle Nisan ortasında) soğuk hava depoları ve işleme tesislerindeki avlanmış su ürünleri şube personelince yerinde tartılıp <b>Stok Tespit Tutanağı</b> düzenlenir. Yasak dönemde bu belge olmadan yapılan satış ve nakillerde ürünlere el konulur (<b>m. 25 &amp; m. 36/j</b>).</p>

    <h2 class="section-title">8.3. Av Sertifikası (IUU), CITES, Hayalet Ağ ve Bilimsel İzinler</h2>
    <ul>
        <li><b>Av Sertifikası (IUU):</b> İhracatçı firmaların AB ve üçüncü ülkelere su ürünleri ihraç ederken talep ettiği <b>Yasal Avcılık (Av) Sertifikası</b>, SUBİS, e-Seyir Defteri ve karaya çıkış kayıtları doğrulanarak onaylanır.</li>
        <li><b>CITES (Nesli Tehlike Altındaki Türler):</b> Mersin balığı havyarı, tıbbi sülük, deniz atı vb. türlerin ticaret ve naklinde CITES belgeleri kontrol edilir.</li>
        <li><b>Hayalet Ağ Temizliği &amp; İstilacı Türler:</b> Deniz/içsularda terkedilmiş hayalet ağların dalgıç/tekne koordinasyonuyla çıkarılıp tutanakla geri dönüşüme gönderilmesi ve istilacı tür (ör. balon balığı/yabancı türler) bildirimleri yürütülür.</li>
        <li><b>Bilimsel Amaçlı Avcılık İzinleri (Kanun m. 29):</b> Üniversiteler ve araştırma enstitülerinin yasak dönem/araçla numune toplama izni Bakanlık onayıyla takip edilir; izin şartına uymayana <b>m. 36/m</b> uygulanır.</li>
    </ul>
</div>

<!-- BÖLÜM 9 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 9 — KOOPERATİFLER, DÖNER SERMAYE, SUBİS VE YAZIŞMALAR</h1>

    <h2 class="section-title">9.1. Su Ürünleri Kooperatifleri</h2>
    <ul>
        <li>1163 s. Kooperatifler Kanunu kapsamında kuruluş, anasözleşme değişikliği ve KOOPBİS kayıtları takip edilir.</li>
        <li>Genel kurullara Şubemizden <b>Bakanlık Temsilcisi</b> görevlendirilir; nisap, gündem, yönetim/denetim seçimi ve tutanaklar kontrol edilir.</li>
    </ul>

    <h2 class="section-title">9.2. Döner Sermaye, SUBİS, İstatistik ve CİMER / EBYS</h2>
    <ul>
        <li><b>Döner Sermaye:</b> Ruhsat, vize, amatör belge, kiralama ve proje onaylarında güncel yıl Döner Sermaye birim fiyat tarifesi uygulanır, dekontlar dosyalanır.</li>
        <li><b>SUBİS &amp; SÜBS:</b> Ruhsat, ihlal/İPC, izin, balıklandırma, denetim sayıları ve yetiştiricilik verileri düzenli girilir.</li>
        <li><b>İstatistik &amp; Brifing:</b> Aylık/yıllık avcılık ve yetiştiricilik üretim verileri TÜİK ve BSGM'ye bildirilir; il brifingi güncel tutulur.</li>
        <li><b>CİMER / EBYS:</b> İhbar ve dilekçeler yasal süresi içinde (acil ihbarlarda aynı gün) sahada incelenip mevzuat dayanaklı yanıtlanır.</li>
    </ul>
</div>

<!-- BÖLÜM 10 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 10 — KOORDİNASYON, YILLIK TAKVİM VE İLK HAFTA LİSTESİ</h1>

    <h2 class="section-title">10.1. Hangi İş Hangi Kurumla Yapılır?</h2>
    <table class="data-table">
        <thead>
            <tr>
                <th style="width:32%;">Kurum</th>
                <th style="width:68%;">Koordinasyon Konusu</th>
            </tr>
        </thead>
        <tbody>
            <tr><td><b>Sahil Güvenlik / Jandarma</b></td><td>Deniz ve içsu ortak denetimleri, el koyma güvenliği, adli ihbarlar</td></tr>
            <tr><td><b>Liman Başkanlığı</b></td><td>Bağlama kütüğü, gemi boy/motor ölçümü, ÖTV'siz yakıt, kafes seyir görüşü</td></tr>
            <tr><td><b>DSİ &amp; Milli Emlak / Orman</b></td><td>İçsu/kara alanı kiralama, su tahsisi, baraj/göl avlak sahası görüşleri</td></tr>
            <tr><td><b>Çevre, Şehircilik İl Müd.</b></td><td>Yetiştiricilik ÇED kararları, su kirliliği ve deşarj denetimleri</td></tr>
            <tr><td><b>Vergi Dairesi / Defterdarlık</b></td><td>Ödenmeyen İPC tahsilatı, mülkiyeti kamuya geçirilen vasıta tasfiyesi</td></tr>
            <tr><td><b>Veteriner Kontrol Enst. / SUMAE</b></td><td>Balık hastalıkları, toplu ölüm analizi, stok tespiti ve balıklandırma</td></tr>
            <tr><td><b>Belediye Zabıtası</b></td><td>Balık hali, pazar ve perakende tezgah denetimleri</td></tr>
        </tbody>
    </table>

    <h2 class="section-title">10.2. Ay Ay Yıllık Şube İş Takvimi (Sinop / Karadeniz)</h2>
    <table class="data-table">
        <thead>
            <tr>
                <th style="width:24%;">Dönem</th>
                <th style="width:76%;">Öne Çıkan Şube İşlemleri</th>
            </tr>
        </thead>
        <tbody>
            <tr><td><b>Ocak – Şubat</b></td><td>Yeni yıl İPC tarifesi (YDO) güncellemesi, yıllık istatistik/brifing, tesis denetimleri</td></tr>
            <tr><td><b>Mart – Nisan</b></td><td><b>1 Nisan</b> Sinop içsu sazan/yayın yasağı başlar • <b>15 Nisan</b> gırgır/trol/kalkan yasağı &amp; <b>soğuk hava stok sayımı</b></td></tr>
            <tr><td><b>Mayıs – Haziran</b></td><td><b>1 Mayıs</b> algarna yasağı • İçsu ve barınak denetimleri • <b>15 Haziran</b> kalkan, <b>30 Haziran</b> içsu yasağı biter</td></tr>
            <tr><td><b>Temmuz – Ağustos</b></td><td>Balıklandırma (yavru salımı) • <b>15 Ağustos</b> palamut çapari açılır • Sezon öncesi gemi vize/izin yoğunluğu</td></tr>
            <tr><td><b>Eylül – Ekim</b></td><td><b>1 Eylül</b> deniz av sezonu (gırgır/trol) açılır • Karaya çıkış/boy/BAGİS/e-Seyir yoğun denetimleri • <b>1 Ekim</b> doğal alabalık yasağı</td></tr>
            <tr><td><b>Kasım – Aralık</b></td><td>Küçük ölçekli balıkçılık &amp; yetiştiricilik destekleme icmalleri • Yıl sonu kira/tahsilat/SUBİS kapanışı</td></tr>
        </tbody>
    </table>

    <h2 class="section-title">10.3. Yeni Başlayan Personel İlk Hafta Kontrol Listesi</h2>
    <ol>
        <li><b>EBYS, SUBİS &amp; SÜBS Yetkileri:</b> Şube Müdürü onayıyla kullanıcı hesapları açtırılır.</li>
        <li><b>Kontrol Görevlisi Kimliği:</b> 1380 s. Kanun denetim kimlik kartı başvurusu yapılır.</li>
        <li><b>Mevzuat &amp; El Kitabı:</b> 1380 Kanun (m. 3, 13, 19–25, 33, 36), 6/1 &amp; 6/2 Tebliğ ve güncel <b>İPC El Kitabı</b> incelenir.</li>
        <li><b>Saha Tanıma &amp; BSÜSY:</b> Deneyimli ekiple barınaklar, karaya çıkış noktaları ve tesisler gezilir; BSÜSY yetkileri tanımlanır.</li>
    </ol>
</div>
"""


def build_booklet_pdf(out_path: str, width_pt: float, height_pt: float, scale: float, title_meta: str):
    os.makedirs(DOCS_DIR, exist_ok=True)
    raw_pdf = out_path + ".raw"
    archive = fitz.Archive(FONT_DIR)
    story = fitz.Story(html=HTML_BODY, user_css=make_css(scale), archive=archive)
    mediabox = fitz.Rect(0, 0, width_pt, height_pt)

    mx = round(22 * scale)
    mt = round(26 * scale)
    mb = round(26 * scale)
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

    # Tertemiz Arka Kapak / Künye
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

        y_top = round(16 * scale)
        page.draw_line(fitz.Point(mx, y_top + 3), fitz.Point(width_pt - mx, y_top + 3), color=(0.8, 0.84, 0.88), width=0.5)
        page.insert_text(fitz.Point(mx, y_top), "Sinop İl Tarım ve Orman Müdürlüğü", fontname="ar", fontsize=hdr_fs, color=(0.39, 0.45, 0.55))
        right_txt = "Şube İşlemleri El Kitabı"
        rw = font_bold.text_length(right_txt, fontsize=hdr_fs)
        page.insert_text(fitz.Point(width_pt - mx - rw, y_top), right_txt, fontname="arb", fontsize=hdr_fs, color=(0.05, 0.23, 0.4))

        y_bot = height_pt - round(12 * scale)
        page.draw_line(fitz.Point(mx, y_bot - 8), fitz.Point(width_pt - mx, y_bot - 8), color=(0.8, 0.84, 0.88), width=0.5)
        p_txt = f"{i + 1} / {total_pages}"
        pw = font_reg.text_length(p_txt, fontsize=ftr_fs)
        page.insert_text(fitz.Point((width_pt - pw) / 2, y_bot), p_txt, fontname="ar", fontsize=ftr_fs, color=(0.39, 0.45, 0.55))

    doc.set_metadata({
        "title": title_meta,
        "author": "Ümit YILDIRIM, Bahadır ŞENOĞLU — Sinop İl Tarım ve Orman Müdürlüğü",
        "subject": "Balıkçılık ve Su Ürünleri Şube Müdürlüğü Kapsamlı Görev ve Mevzuat Rehberi",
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
        "subtitle": "Balıkçılık ve Su Ürünleri Şube Müdürlüğü Kapsamlı Görev, İş Akışı ve Mevzuat Eğitimi",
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
        "badge": "EĞİTİM KAPSAMI",
        "title": "Şube Müdürlüğünün 10 Temel İşleyiş Başlığı",
        "bullets": [
            "1. Ruhsatlandırma (SUBİS) — Gerçek kişi, balıkçı gemisi, amatör belge, özel izinler ve nakil",
            "2. Denizlerde & İçsularda Amatör Avcılık (6/2 Tebliğ) — Olta, iğne, çapari, zıpkın, boy ve Sinop yasakları",
            "3. Denizlerde & İçsularda Ticari Avcılık (6/1 Tebliğ) — Gırgır, trol, kalkan, algarna, BAGİS, içsu ağ kuralları",
            "4. Avcılık Denetimi & 1380 İPC Süreci — Tutanak, el koyma, %25 indirim, 15 gün itiraz, tasfiye",
            "5. Yetiştiricilik & ÇED • 6. Desteklemeler, ÖTV'siz Yakıt & Kredi • 7. Kaynak Yönetimi & Balık Ölümleri",
            "8. Barınaklar, Stok Sayımı, IUU, CITES, Hayalet Ağ • 9. Kooperatifler • 10. Koordinasyon & Yıllık Takvim",
        ],
        "law": "Dayanak: 1380 s. Kanun • Su Ürünleri & Yetiştiricilik Yönetmelikleri • 6/1 Ticari & 6/2 Amatör Tebliğ • 5326 s. Kabahatler Kanunu",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 1 • RUHSATLANDIRMA",
        "title": "Gerçek Kişi & Balıkçı Gemisi Ruhsat İşlemleri (SUBİS)",
        "bullets": [
            "Gerçek Kişi Ruhsatı: T.C. vatandaşı, 18 yaş+ (küçükler noter veli muvafakati), 5 yıl geçerli. Yabancılar ticari avcılık yapamaz (m. 21).",
            "Balıkçı Gemisi: Denizlerde yeni ruhsat kapalıdır (yedek hak/özel izin hariç). Devirde Bağlama Kütüğü, noter satışı ve eski ruhsat aslı gerekir.",
            "Vize: Gemi ruhsatları 2 yılda bir vize edilir; üst üste vizesi yapılmayan gemi ruhsatları iptal riski taşır!",
            "Amatör / Misafir Belge: T.C. vatandaşına 5 yıl, yabancıya 2 yıl. Özel izinler (gırgır, trol, algarna, kum midyesi, orkinos) SUBİS'ten düzenlenir.",
            "BAGİS: 12 m ve üzeri tüm gemilerde BAGİS cihazı aktif olmalıdır (6/1 Tebliğ m. 46).",
        ],
        "law": "1380 s. Kanun m. 3 (m. 36/a-1, 2, 3) & m. 21 (m. 36/f) • Su Ürünleri Yönetmeliği m. 4–6.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 2 • AMATÖR AVCILIK (DENİZ)",
        "title": "Denizlerde Amatör Avcılık Kuralları (6/2 Tebliğ m. 16)",
        "bullets": [
            "Olta & İğne Limiti: Her oltada en fazla 6 iğne olmak üzere en fazla 4 olta takımı + en fazla 15 iğneli 1 adet çapari.",
            "Serpme Ağı: Denizlerde serbest; kapalı yerden yüksekliği max 3 m, göz açıklığı min. 28 mm olmalıdır.",
            "Günlük Limit: Kişi başı toplam max 5 kg (tek balık 5 kg'ı geçerse 1 adet). Kalkan: max 1 adet (45 cm, 15 Nis–15 Haz yasak).",
            "Asgari Boylar: Hamsi 9, İstavrit/Mezgit/Barbun 13, Lüfer 18, Çipura 20, Palamut/Levrek 25, Kalkan 45 cm.",
            "Zıpkın (Sualtı Tüfeği): Yalnızca tüpsüz serbest dalış! Gece avı, ışık kaynağı ve liman/barınak/plaj içi yasaktır. Satış kesinlikle yasaktır.",
        ],
        "law": "6/2 Amatör Tebliğ m. 16 & Kanun m. 3/7 (m. 36/a-5) • Mersin, Orfoz, Lahoz, Fok, Yunus avı YIL BOYU YASAKTIR.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 2 • AMATÖR AVCILIK (İÇSU)",
        "title": "İçsularda Amatör Avcılık & Sinop Yasak Dönemleri (6/2 m. 13)",
        "bullets": [
            "Olta & İğne: En fazla 4 olta takımı, olta başına en fazla 3 iğne. Alabalıkta en fazla 2 olta, her oltada en fazla 2 iğne!",
            "Alabalıkta Yem: Akarsularda doğal yem yasaktır, yalnızca yapay yem kullanılabilir.",
            "Kesin Yasak Araçlar: Tırıvırı/paraşüt, her türlü ağ (yemlik hariç), zıpkın/sualtı tüfeği, parakete, pinter, sepet, çökertme ve çok iğneli küspe.",
            "Sinop İçsu Yasakları: Sazan (40 cm, 5 ad.), Yayın (90 cm, 1 ad.), Tatlısu Kefali (20 cm) → 1 Nisan – 30 Haziran yasak!",
            "Diğer Türler: Turna (40 cm, 5 ad.): 15 Ara–31 Mar • Sudak (26 cm, 10 ad.): 15 Mar–30 Nis • Doğal Alabalık (25 cm, 3 ad.): 1 Eki–28 Şub.",
        ],
        "law": "6/2 Amatör Tebliğ m. 13 & Ek-4 / Ek-5 Yasak İçsular • Bent, regülatör ve balık geçitlerinde avcılık yasaktır.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 3 • TİCARİ AVCILIK (DENİZ)",
        "title": "Karadeniz & Sinop Deniz Ticari Avcılık Kuralları (6/1 Tebliğ)",
        "bullets": [
            "Genel Av Yasağı: 15 Nisan – 31 Ağustos arası gırgır ve dip trolü yasaktır (1 Eylül'de açılır).",
            "Derinlik & Kıyı Mesafesi: Gırgır 24 metreden sığ sularda atılamaz; dip trolü kıyıdan 3 mil içinde ve Sinop özel sahalarında yasaktır.",
            "Kalkan: 15 Nisan – 15 Haziran yasak; min. 400 mm göz açıklığı, asgari boy 45 cm.",
            "Algarna (Deniz Salyangozu): 1 Mayıs – 31 Ağustos yasak; kıyıdan 500 m ve gece avı yasak.",
            "Karadeniz Boy Limitleri: Hamsi 9 (kota), İstavrit/Mezgit/Barbun 13, Lüfer 18, Palamut 25 (15 Ağu çapari), Kalkan 45 cm. Işıkla avcılık yasaktır.",
        ],
        "law": "1380 s. Kanun m. 23/a–b (m. 36/h: 12-22m x2, >22m/Gırgır x3) & m. 24/a–b (m. 36/i Dip Trolü) • 6/1 Tebliğ m. 7, 9, 10, 29, 46.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 3 • TİCARİ AVCILIK (İÇSU)",
        "title": "İçsularda Ticari Avcılık Şartları (6/1 Tebliğ m. 35–42)",
        "bullets": [
            "Kiralama & Ruhsat: Yalnızca kiralanmış avlak sahalarında, kiracının bildirdiği ruhsatlı balıkçı ve içsu tekneleri avlanabilir.",
            "Sinop İçsu Ticari Zaman Yasağı (m. 37/1-c): Sazangillerde 1 Nisan – 30 Haziran arası ticari avcılık yasaktır.",
            "Misina Ağ Yasağı: İçsularda monofilament (tek katlı misina) ağların bulundurulması ve kullanımı tamamen yasaktır.",
            "Kerevit, Kurbağa, Sülük: Kerevit 1 Kasım – 30 Haziran arası yasak (min. 10 cm); kurbağa ve sülük toplama özel izin/kota şartına tabidir.",
            "Nakil Belgesi: Kiralanan avlaklardan sevk edilen ürünlerde Menşe / Nakil Belgesi düzenlenmesi zorunludur.",
        ],
        "law": "6/1 Ticari Tebliğ m. 35–44 & Kanun m. 4 (Kiralama), m. 23 (m. 36/h), m. 25 (m. 36/j).",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 4 • DENETİM & 1380 İPC",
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
        "badge": "BÖLÜM 5 • YETİŞTİRİCİLİK & ÇED",
        "title": "Yetiştiricilik Tesisi Kurulumu, ÇED Eşikleri ve Denetim",
        "bullets": [
            "Kurulum: Ön İzin → Saha İncelemesi & Kurum Görüşleri (DSİ, ÇED, Liman, Milli Emlak) → Kesin Proje → Kiralama → Yetiştiricilik Belgesi.",
            "ÇED Kapasite Eşikleri: 30 ton/yıl altı Muafiyet • 30–1.000 ton/yıl EK-2 (ÇED Gerekli Değildir) • 1.000 ton/yıl+ EK-1 (ÇED Olumlu).",
            "Kuluçkahane & Devir: Yavru üretimi ayrı kuluçkahane iznine tabidir; tesis onaysız devredilemez veya büyütülemez.",
            "Sağlık & Çevre: Salgın şüphesinde Hayvan Sağlığı + Veteriner Kontrol Enstitüsü ortak numune; ilaç arınma süresi ve su kalitesi izlenir.",
            "Kira & Pasif Takip: Yıllık su alanı kiraları ve üretim yapmayan pasif tesislerin iptal süreçleri takip edilir.",
        ],
        "law": "1380 s. Kanun m. 13 (m. 36/c) • Su Ürünleri Yetiştiriciliği Yönetmeliği • ÇED Yönetmeliği.",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 6 • DESTEKLEMELER & YAKIT",
        "title": "Desteklemeler, ÖTV'siz Yakıt ve Kredi İşlemleri",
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
        "badge": "BÖLÜM 7 • KAYNAK YÖNETİMİ",
        "title": "Avlak Kiralama, Stok Tespiti, Balıklandırma ve Balık Ölümleri",
        "bullets": [
            "Avlak Kiralama: Göl, baraj ve akarsular öncelikle bölge Su Ürünleri Kooperatiflerine pazarlık usulüyle kiralanır (Kanun m. 4).",
            "Stok Tespiti & Balıklandırma: Örnekleme ağlarıyla yıllık kota/kira belirlenir; yavru balık salımları tutanakla SUBİS'e işlenir.",
            "Toplu Balık Ölümü — 1. Aynı gün intikal + fotoğraf/video + sahada Çözünmüş Oksijen, Sıcaklık, pH, İletkenlik ölçümü.",
            "Toplu Balık Ölümü — 2. Memba (üst), deşarj ve mansap (alt) su numunesi + yeni ölmüş balık numunesi soğuk zincirle Enstitüye sevk.",
            "Resmi Bildirim: Çevre İl Müdürlüğü, DSİ ve gerekirse Cumhuriyet Başsavcılığına bildirilir (Kanun m. 20 & m. 36/e).",
        ],
        "law": "1380 s. Kanun m. 4 (Kiralama) & m. 20 (m. 36/e Kirlilik) • Kokuşmuş balıktan sonuç alınamaz, aynı gün müdahale şarttır!",
    },
    {
        "type": "content",
        "badge": "BÖLÜM 8 • BARINAKLAR, STOK SAYIMI & IUU",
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
        "badge": "BÖLÜM 9–10 • KOORDİNASYON & TAKVİM",
        "title": "Kurumlar Arası Koordinasyon ve Ay Ay Yıllık Şube Takvimi",
        "bullets": [
            "Kooperatifler & Döner Sermaye: Genel kurullarda Bakanlık Temsilcisi, KOOPBİS, yıllık tarife makbuzları, CİMER/EBYS (süresinde yanıt).",
            "Kurum Koordinasyonu: Sahil Güvenlik/Jandarma (denetim), Liman Bşk. (gemi/yakıt), DSİ/Milli Emlak (kira), Çevre (ÇED/kirlilik), Vergi D. (İPC).",
            "Ocak–Nisan: YDO İPC güncellemesi • 1 Nisan Sinop içsu yasağı • 15 Nisan gırgır/trol/kalkan yasağı & soğuk hava stok sayımı.",
            "Mayıs–Ağustos: 1 Mayıs algarna yasağı • 15 Haz kalkan / 30 Haz içsu açılışı • Balıklandırma • 15 Ağu palamut çapari.",
            "Eylül–Aralık: 1 Eylül deniz av sezonu açılışı • 1 Eki doğal alabalık yasağı • Destekleme icmalleri & yıl sonu SUBİS kapanışı.",
        ],
        "law": "İlk Hafta Kontrol Listesi: EBYS/SUBİS yetkisi → Kontrol Kimliği → 1380 & 6/1–6/2 okuması → İPC El Kitabı → Saha & tesis gezisi → BSÜSY yetkisi.",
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

            add_rect(sl, 3.6, 2.35, 6.133, 0.46, C_RED)
            add_text(sl, 3.6, 2.41, 6.133, 0.36, "KAPSAMLI GÖREV, İŞ AKIŞI VE MEVZUAT REHBERİ", size=12, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)

            add_text(sl, 1.0, 3.05, 11.333, 0.9, sd["title"], size=36, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
            add_text(sl, 1.0, 3.95, 11.333, 0.6, sd["subtitle"], size=15.5, bold=False, color=C_MUTED, align=PP_ALIGN.CENTER)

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
            add_text(sl, 0.65, 0.50, 12.0, 0.62, sd["title"], size=22.5, bold=True, color=C_WHITE)

            tb = sl.shapes.add_textbox(Inches(0.72), Inches(1.48), Inches(11.9), Inches(4.32))
            tf = tb.text_frame
            tf.word_wrap = True
            for b_i, b_txt in enumerate(sd["bullets"]):
                p = tf.paragraphs[0] if b_i == 0 else tf.add_paragraph()
                p.space_after = Pt(10)
                r = p.add_run()
                r.text = f"•  {b_txt}"
                r.font.name = "Arial"
                r.font.size = Pt(14.5)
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

            pg.draw_rect(fitz.Rect(245, 168, W - 245, 200), fill=R_COL, color=None)
            pg.insert_textbox(fitz.Rect(245, 175, W - 245, 198), "KAPSAMLI GÖREV, İŞ AKIŞI VE MEVZUAT REHBERİ", fontname="arb", fontsize=10.5, color=W_COL, align=1)

            pg.insert_textbox(fitz.Rect(70, 218, W - 70, 278), sd["title"], fontname="arb", fontsize=30, color=N_COL, align=1)
            pg.insert_textbox(fitz.Rect(70, 280, W - 70, 326), sd["subtitle"], fontname="ar", fontsize=13.5, color=M_COL, align=1)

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
            pg.insert_textbox(fitz.Rect(46, 38, W - 46, 82), sd["title"], fontname="arb", fontsize=19, color=W_COL, align=0)

            y_cur = 108.0
            for b_txt in sd["bullets"]:
                rect = fitz.Rect(50, y_cur, W - 50, y_cur + 58)
                pg.insert_textbox(rect, f"•  {b_txt}", fontname="ar", fontsize=11.8, color=D_COL, align=0)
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
    build_booklet_pdf(OUT_A6, 298.08, 420.96, scale=0.78, title_meta="Şube İşlemleri El Kitabı (A5/2)")
    build_booklet_pdf(OUT_A5, 420.0, 595.0, scale=1.0, title_meta="Şube İşlemleri Kitapçığı (A5)")
    build_presentation()
