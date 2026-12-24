import os
import fitz  # PyMuPDF

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(BASE_DIR, "public", "dokumanlar")
OUT_PDF = os.path.join(DOCS_DIR, "Sube_Islemleri_El_Kitabi.pdf")

FONT_DIR = r"C:\Windows\Fonts"

CSS = """
@font-face {
    font-family: 'ArialTR';
    src: url('arial.ttf');
    font-weight: normal;
    font-style: normal;
}
@font-face {
    font-family: 'ArialTR';
    src: url('arialbd.ttf');
    font-weight: bold;
    font-style: normal;
}
@font-face {
    font-family: 'ArialTR';
    src: url('ariali.ttf');
    font-weight: normal;
    font-style: italic;
}

body {
    font-family: 'ArialTR', sans-serif;
    font-size: 9.5pt;
    line-height: 1.48;
    color: #1e293b;
    margin: 0;
    padding: 0;
}

.cover-page {
    text-align: center;
    padding-top: 28px;
}
.cover-top {
    background-color: #0d3b66;
    color: #ffffff;
    padding: 20px 18px;
    border-radius: 8px;
    margin-bottom: 24px;
}
.cover-top .tc {
    font-size: 13pt;
    font-weight: bold;
    letter-spacing: 1px;
    margin-bottom: 4px;
}
.cover-top .il {
    font-size: 11.5pt;
    font-weight: bold;
    margin-bottom: 3px;
}
.cover-top .sube {
    font-size: 10pt;
    color: #bae6fd;
}

.cover-title-box {
    border: 2px solid #0d3b66;
    background-color: #f8fafc;
    border-radius: 10px;
    padding: 28px 20px;
    margin: 24px 0;
}
.cover-badge {
    display: inline-block;
    background-color: #b91c1c;
    color: #ffffff;
    font-size: 9.5pt;
    font-weight: bold;
    padding: 5px 16px;
    border-radius: 14px;
    margin-bottom: 14px;
}
.cover-main-title {
    font-size: 22pt;
    font-weight: bold;
    color: #0d3b66;
    margin: 8px 0 10px 0;
    line-height: 1.25;
}
.cover-sub {
    font-size: 11pt;
    color: #475569;
    margin: 0;
}

.cover-law-box {
    text-align: left;
    background-color: #eff6ff;
    border-left: 4px solid #1d4ed8;
    padding: 14px 16px;
    border-radius: 4px;
    margin: 24px 0;
}
.cover-law-box h4 {
    margin: 0 0 8px 0;
    color: #1e3a8a;
    font-size: 10pt;
}
.cover-law-box ul {
    margin: 0;
    padding-left: 18px;
}
.cover-law-box li {
    margin-bottom: 4px;
    font-size: 9pt;
    color: #1e293b;
}

.cover-footer {
    margin-top: 34px;
    padding-top: 12px;
    border-top: 1px solid #cbd5e1;
    font-size: 8.5pt;
    color: #64748b;
}

.page-break {
    page-break-before: always;
}

h1.chapter-title {
    background-color: #0d3b66;
    color: #ffffff;
    font-size: 12.5pt;
    font-weight: bold;
    padding: 9px 14px;
    border-radius: 6px;
    margin: 0 0 12px 0;
}

h2.section-title {
    color: #0d3b66;
    font-size: 10.8pt;
    font-weight: bold;
    border-bottom: 1.5px solid #cbd5e1;
    padding-bottom: 4px;
    margin: 14px 0 8px 0;
    page-break-after: avoid;
}

p {
    margin: 0 0 7px 0;
}

ul, ol {
    margin: 4px 0 9px 0;
    padding-left: 18px;
}
li {
    margin-bottom: 3.5px;
}

.law-box {
    background-color: #eff6ff;
    border-left: 3.5px solid #1d4ed8;
    border-top: 1px solid #dbeafe;
    border-right: 1px solid #dbeafe;
    border-bottom: 1px solid #dbeafe;
    padding: 8px 11px;
    margin: 8px 0 11px 0;
    border-radius: 4px;
    page-break-inside: avoid;
}
.law-box-title {
    font-weight: bold;
    color: #1e3a8a;
    font-size: 9pt;
    margin-bottom: 4px;
}
.law-box p, .law-box li {
    font-size: 8.7pt;
    color: #1e293b;
}

.note-box {
    background-color: #fefce8;
    border-left: 3.5px solid #ca8a04;
    border-top: 1px solid #fef08a;
    border-right: 1px solid #fef08a;
    border-bottom: 1px solid #fef08a;
    padding: 8px 11px;
    margin: 8px 0 11px 0;
    border-radius: 4px;
    page-break-inside: avoid;
}
.note-box-title {
    font-weight: bold;
    color: #854d0e;
    font-size: 9pt;
    margin-bottom: 4px;
}
.note-box p, .note-box li {
    font-size: 8.7pt;
    color: #3f3f46;
}

.warn-box {
    background-color: #fef2f2;
    border-left: 3.5px solid #dc2626;
    border-top: 1px solid #fecaca;
    border-right: 1px solid #fecaca;
    border-bottom: 1px solid #fecaca;
    padding: 8px 11px;
    margin: 8px 0 11px 0;
    border-radius: 4px;
    page-break-inside: avoid;
}
.warn-box-title {
    font-weight: bold;
    color: #991b1b;
    font-size: 9pt;
    margin-bottom: 4px;
}
.warn-box p, .warn-box li {
    font-size: 8.7pt;
    color: #1e293b;
}

table.data-table {
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 12px 0;
    font-size: 8.5pt;
}
table.data-table th {
    background-color: #0d3b66;
    color: #ffffff;
    font-weight: bold;
    text-align: left;
    padding: 6px 8px;
    border: 1px solid #0d3b66;
}
table.data-table td {
    padding: 5.5px 8px;
    border: 1px solid #cbd5e1;
    vertical-align: top;
}
table.data-table tr:nth-child(even) td {
    background-color: #f8fafc;
}

table.toc-table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 10px;
}
table.toc-table td {
    padding: 7px 10px;
    border-bottom: 1px dashed #cbd5e1;
    font-size: 9.5pt;
}
table.toc-table tr.toc-main td {
    font-weight: bold;
    color: #0d3b66;
    background-color: #f1f5f9;
    border-bottom: 1px solid #cbd5e1;
}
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
            Kaynak Yönetimi, Balıkçı Barınakları ve Şube İş Akışları Özeti
        </p>
    </div>

    <div class="cover-law-box">
        <h4>Bu El Kitabının Dayandığı Temel Mevzuat</h4>
        <ul>
            <li><b>1380 Sayılı Su Ürünleri Kanunu</b> (7191 sayılı Kanun ile güncel)</li>
            <li><b>Su Ürünleri Yönetmeliği</b> (Ruhsat, av araçları, kontrol ve el koyma esasları)</li>
            <li><b>Su Ürünleri Yetiştiriciliği Yönetmeliği</b> (Tesis kurulum, proje, kiralama ve denetim)</li>
            <li><b>6/1 Numaralı Ticari Amaçlı Su Ürünleri Avcılığının Düzenlenmesi Hakkında Tebliğ</b></li>
            <li><b>6/2 Numaralı Amatör Amaçlı Su Ürünleri Avcılığının Düzenlenmesi Hakkında Tebliğ</b></li>
            <li><b>5326 Sayılı Kabahatler Kanunu</b> &amp; <b>7201 Sayılı Tebligat Kanunu</b></li>
            <li><b>Su Ürünleri Üretiminde Kiralama Yönetmeliği</b> &amp; <b>Balıkçı Barınakları Yönetmeliği</b></li>
        </ul>
    </div>

    <div class="cover-footer">
        Bu kitapçık, Balıkçılık ve Su Ürünleri Şube Müdürlüğünde göreve yeni başlayan teknik ve idari personelin<br/>
        günlük iş ve işlemlerini ilgili mevzuat dayanaklarıyla birlikte hızlı ve hatasız yürütebilmesi için hazırlanmıştır.<br/>
        <b>Sinop İl Tarım ve Orman Müdürlüğü — Balıkçılık ve Su Ürünleri Şube Müdürlüğü</b>
    </div>
</div>

<!-- İÇİNDEKİLER -->
<div class="page-break">
    <h1 class="chapter-title">İÇİNDEKİLER</h1>
    <table class="toc-table">
        <tr class="toc-main"><td>BÖLÜM 1 — RUHSATLANDIRMA İŞLEMLERİ (SUBİS)</td></tr>
        <tr><td>1.1. Gerçek Kişiler İçin Su Ürünleri Ruhsat Tezkeresi (Kimler Alabilir, Belgeler, Vize)</td></tr>
        <tr><td>1.2. Balıkçı Gemisi Ruhsat Tezkeresi (Deniz &amp; İçsu — İlk Kayıt, Devir, Tadilat, Yedek Gemi)</td></tr>
        <tr><td>1.3. Amatör Balıkçı Belgesi ve Misafir Amatör Balıkçı Belgesi</td></tr>
        <tr><td>1.4. Özel Avcılık İzinleri ve Su Ürünleri Nakil / Menşe Belgeleri</td></tr>

        <tr class="toc-main"><td>BÖLÜM 2 — AVCILIK DENETİMİ VE 1380 İPC SÜRECİ</td></tr>
        <tr><td>2.1. Denetim Yetkisi, Saha Hazırlığı ve Kontrol Noktaları</td></tr>
        <tr><td>2.2. İhlal Tespiti Halinde Adım Adım Evrak Akışı ve Tahsilat Takibi</td></tr>
        <tr><td>2.3. El Konulan Su Ürünleri ve İstihsal Vasıtaları (Mülkiyetin Kamuya Geçirilmesi)</td></tr>
        <tr><td>2.4. En Sık Uygulanan 1380 Sayılı Kanun İhlal Maddeleri Hızlı Tablosu</td></tr>

        <tr class="toc-main"><td>BÖLÜM 3 — SU ÜRÜNLERİ YETİŞTİRİCİLİĞİ İŞLEMLERİ</td></tr>
        <tr><td>3.1. Yeni Yetiştiricilik Tesisi Kurma Süreci (Ön İzin, Proje, Kiralama, ÇED, Belge)</td></tr>
        <tr><td>3.2. Mevcut Tesis İşlemleri (Kapasite Artışı, Tür Değişikliği, Devir, Denetim)</td></tr>
        <tr><td>3.3. Su Ürünleri Desteklemeleri Başvuru ve İcmal Süreci</td></tr>

        <tr class="toc-main"><td>BÖLÜM 4 — KAYNAK YÖNETİMİ, STOK TESPİTİ VE ACİL MÜDAHALE</td></tr>
        <tr><td>4.1. İçsu Avlak Sahalarının Kiralanması ve Stok Tespit Çalışmaları</td></tr>
        <tr><td>4.2. Balıklandırma (Yavru Balık Salımı) Programları</td></tr>
        <tr><td>4.3. Toplu Balık Ölümleri ve Su Kirliliği İhbarlarında Numune Alma Usulü</td></tr>

        <tr class="toc-main"><td>BÖLÜM 5 — BALIKÇI BARINAKLARI VE KARAYA ÇIKIŞ NOKTALARI</td></tr>
        <tr><td>5.1. Balıkçı Barınakları İşletme, Kiralama ve Periyodik Denetimler</td></tr>
        <tr><td>5.2. Karaya Çıkış Noktaları ve Toptan / Perakende Satış Yeri Kontrolleri</td></tr>

        <tr class="toc-main"><td>BÖLÜM 6 — KOOPERATİFLER, İSTATİSTİK, SUBİS VE İLK HAFTA KONTROL LİSTESİ</td></tr>
        <tr><td>6.1. Su Ürünleri Kooperatifleri ve Bakanlık Temsilcisi Görevleri</td></tr>
        <tr><td>6.2. SUBİS Kayıtları, İstatistikler, CİMER / EBYS ve Yeni Personel Kontrol Listesi</td></tr>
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
        <li><b>Türkiye Cumhuriyeti vatandaşı</b> olmak (Yabancı uyruklular Türk karasularında ve içsularında ticari avcılık yapamaz).</li>
        <li><b>18 yaşını doldurmuş</b> olmak (18 yaşından küçükler için kanuni velisinin noter onaylı muvafakatnamesi gerekir).</li>
        <li>Devlet memuru veya ticari faaliyet yürütmesine yasal engel bulunan kamu görevlisi olmamak.</li>
    </ul>

    <p><b>Gerekli Belgeler ve Yapılacak İşlemler:</b></p>
    <ol>
        <li>Başvuru dilekçesi ve T.C. Kimlik Kartı fotokopisi (SUBİS üzerinden MERNİS sorgulaması yapılır).</li>
        <li>Son 6 ay içinde çekilmiş 2 adet vesikalık fotoğraf.</li>
        <li>Döner Sermaye (Ruhsat Tezkeresi) harç/ücret dekontu.</li>
        <li>SUBİS &rarr; <i>Gerçek Kişi Ruhsat İşlemleri</i> ekranından kayıt açılır, ruhsat seri numarası tanımlanır, İl/İlçe Müdürü onayına sunulur ve imza karşılığı teslim edilir.</li>
    </ol>

    <div class="law-box">
        <div class="law-box-title">Mevzuat Dayanağı — 1380 s. Kanun m. 3 &amp; Su Ürünleri Yönetmeliği m. 4–5</div>
        <p>
            <b>1380 s. Kanun Madde 3:</b> Ticari amaçla su ürünleri avcılığı yapacak gerçek ve tüzel kişiler, gerek kendileri gerekse istihsal vasıtaları için
            Tarım ve Orman Bakanlığından ruhsat tezkeresi almak zorundadır. Ruhsatsız ticari avcılık yapan kişiye <b>Madde 36/a-1</b>,
            ruhsat tezkeresini yanında bulundurmayan/göstermeyene <b>Madde 36/a-3</b> uyarınca İPC uygulanır.<br/>
            <b>1380 s. Kanun Madde 21:</b> Türk vatandaşı olmayanların Türk karasularında ve içsularında ticari avcılık yapması yasaktır (<b>Madde 36/f</b>).
        </p>
    </div>

    <div class="note-box">
        <div class="note-box-title">Pratik Not — Vize ve Geçerlilik Süreleri</div>
        <p>
            Gerçek kişi ruhsat tezkereleri düzenlendiği tarihten itibaren <b>5 yıl</b> geçerlidir. Süresi dolan ruhsatların SUBİS üzerinden
            yenilenmesi gerekir. Kayıp/yıpranma durumunda dilekçe ve döner sermaye bedeli ile yeniden basım yapılır.
        </p>
    </div>

    <h2 class="section-title">1.2. Balıkçı Gemisi Ruhsat Tezkeresi (Deniz ve İçsu)</h2>
    <p><b>Önemli İlke:</b> Denizlerde av filosu kapasitesini korumak amacıyla <b>yeni balıkçı gemisi ruhsatı verilmesi kapalıdır</b> (Bakanlık özel izni/yedek hak hariç). İşlemler mevcut ruhsatlı gemilerin devri, vizesi, yenilenmesi veya izinli tadilatı üzerinden yürür.</p>
    <ul>
        <li><b>Gemi Ruhsatı Devir / Satış:</b> Liman Başkanlığı Bağlama Kütüğü Ruhsatnamesi (yeni malik adına), noter satış senedi, vergi levhası/mükellefiyet yazısı, eski ruhsat tezkeresinin aslı ve döner sermaye dekontu ile SUBİS'te malik değişikliği yapılır.</li>
        <li><b>Vize İşlemleri:</b> Balıkçı gemisi ruhsat tezkereleri <b>2 yılda bir</b> (bazı özel durumlarda yıllık) vize edilir. Üst üste vizesi yaptırılmayan ve süresi geçen gemi ruhsatları mevzuat gereği <b>iptal riski</b> taşır!</li>
        <li><b>Boy / Motor Tadilatı ve Gemi Yenileme:</b> Liman Başkanlığı teknik ölçüm belgesi ve Bakanlık (BSGM) boy artışı / motor gücü sınırlarına (mevcut tebliğ ve genelge limitleri) uygunluk kontrolü yapılmadan SUBİS güncellemesi yapılmaz.</li>
        <li><b>İçsu Balıkçı Gemisi Ruhsatı:</b> İçsularda (göl/baraj) avcılık yapacak tekneler için kiralama sözleşmesi veya kooperatif üyelik/tahsis belgesi ile tekne ölçüm belgesi aranır.</li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat Dayanağı — 1380 s. Kanun m. 3 &amp; Su Ürünleri Yönetmeliği m. 4–6</div>
        <p>
            <b>Kanun m. 3/3 &amp; m. 36/a-2:</b> Ruhsat tezkeresi olmadan ticari avcılık yapan geminin sahibine veya donatanına ağır idari para cezası uygulanır;
            izinsiz boy/motor değişikliği veya ruhsat şartlarına aykırılık halinde gemi ruhsatı askıya alınabilir veya iptal edilebilir.<br/>
            <b>6/1 Tebliğ m. 46:</b> 12 metre ve üzeri tüm balıkçı gemilerinde <b>BAGİS (Balıkçı Gemilerini İzleme Sistemi)</b> cihazının aktif ve çalışır durumda olması zorunludur.
        </p>
    </div>

    <h2 class="section-title">1.3. Amatör ve Misafir Amatör Balıkçı Belgesi</h2>
    <ul>
        <li><b>Amatör Balıkçı Belgesi (T.C. Vatandaşları):</b> 18 yaşını doldurmuş (küçükler veli muvafakatiyle) T.C. vatandaşlarına isteğe bağlı olarak <b>5 yıl</b> süreyle verilir. Gerekli belgeler: Dilekçe, kimlik fotokopisi, 1 fotoğraf, döner sermaye dekontu.</li>
        <li><b>Misafir Amatör Balıkçı Belgesi (Yabancılar):</b> Türkiye'de ikamet eden veya geçici bulunan yabancı uyruklulara <b>2 yıl</b> süreyle (veya turizm amaçlı) verilir. Pasaport/ikamet izni fotokopisi istenir.</li>
        <li><b>Önemli Kural:</b> Amatör balıkçıların yakaladıkları su ürünlerini <b>satması, ticari amaçla nakletmesi veya ticari av araçları (ağ, parakete vb.) kullanması kesinlikle yasaktır.</b></li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat Dayanağı — 1380 s. Kanun m. 3/7 &amp; 6/2 Numaralı Amatör Tebliğ m. 4–7</div>
        <p>
            <b>6/2 Tebliğ:</b> Amatör avcılıkta kullanılabilecek olta sayısı, iğne sayısı, kişi başı günlük miktar (kg/adet) ve asgari boy limitleri kesin olarak belirlenmiştir.
            Amatör avcılık kurallarına aykırılıkta <b>Kanun m. 36/a-5</b> (ve ilgili bentler) uyarınca İPC uygulanır.
        </p>
    </div>

    <h2 class="section-title">1.4. Özel Avcılık İzinleri ve Nakil / Menşe Belgeleri</h2>
    <ul>
        <li><b>Özel İzin Belgesi Gerektiren Avcılıklar:</b> Karasularımızda <b>gırgır, trol, algarna (deniz salyangozu), beyaz kum midyesi, orkinos, kılıç</b> gibi özel avcılık faaliyetleri için gemi ruhsatına ek olarak SUBİS üzerinden sezonluk <b>İzin Belgesi</b> düzenlenir.</li>
        <li><b>Nakil / Menşe Belgesi:</b> Karaya çıkış noktalarından veya yetiştiricilik tesislerinden sevk edilen su ürünleri için 50 kg üzeri (veya tür/tebliğ gereği zorunlu) sevkiyatlarda <b>Menşe / Nakil Belgesi</b> düzenlenir. Yasak dönemde veya stok beyanında bu belge denetimlerin temel kanıtıdır.</li>
    </ul>
</div>

<!-- BÖLÜM 2 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 2 — AVCILIK DENETİMİ VE 1380 İPC SÜRECİ</h1>
    <p>
        Su ürünleri stoklarının korunması için yapılan denetimler, hem sahada dikkatli tutanak tutulmasını hem de büroda sürelerin eksiksiz takip edilmesini gerektirir.
    </p>

    <h2 class="section-title">2.1. Denetim Yetkisi ve Saha Hazırlığı</h2>
    <ul>
        <li><b>Kimler Denetim Yapabilir?</b> İl/İlçe Tarım ve Orman Müdürlüklerinde <b>Kontrol Görevlisi</b> kimliğine sahip teknik personel, Sahil Güvenlik Komutanlığı, Jandarma, Emniyet ve Belediye Zabıtası (satış yerlerinde) denetim yapmaya yetkilidir.</li>
        <li><b>Denetim Çantasında Bulunması Gerekenler:</b> Kontrol Görevlisi Kimlik Kartı, müteselsil numaralı <b>Tespit/Zapt Tutanağı</b>, <b>El Koyma Tutanağı</b>, <b>İPC Karar Formu</b>, kumpas/cetvel (boy ölçümü için), dijital terazi, mühür/ip, güncel <b>İPC El Kitabı</b> ve fotoğraf/video kayıt cihazı.</li>
        <li><b>Kontrol Noktaları:</b> Deniz ve içsular (tekne/kıyı), balıkçı barınakları, karaya çıkış noktaları, nakil araçları (yol kontrolleri), balık halleri, soğuk hava depoları, işleme tesisleri ve perakende satış yerleri (manav/market/restoran).</li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat Dayanağı — 1380 s. Kanun m. 33–34</div>
        <p>
            <b>Kanun m. 33:</b> Tarım ve Orman Bakanlığı kontrol görevlileri ile genel kolluk kuvvetleri, bu Kanun kapsamındaki yasak ve sınırlamaları denetlemeye,
            aykırılık tespitinde tutanak düzenlemeye ve yasak su ürünleri ile istihsal vasıtalarına el koymaya yetkilidir.
            Kontrol görevlilerine bilgi/belge vermeyen veya denetimi engelleyenlere <b>Madde 36/l</b> uygulanır.
        </p>
    </div>

    <h2 class="section-title">2.2. İhlal Tespiti Halinde Adım Adım Evrak Akışı</h2>
    <ol>
        <li><b>Tespit / Zapt Tutanağı:</b> Olay yeri (koordinat/mevki), tarih, saat, ihlali yapanın T.C. kimlik/adres bilgileri, gemi adı/ruhsat no, tespit edilen tür, boy ölçümü (ör. 10 adet ölçüm ortalaması/tek tek boylar), miktar (kg/kasa) ve ihlal edilen <b>Kanun + Yönetmelik + Tebliğ maddesi</b> açıkça yazılır. En az iki görevli ve mümkünse ihlali yapan (imzadan imtina ederse <i>"İmzadan imtina etmiştir"</i> şerhi) tarafından imzalanır.</li>
        <li><b>El Koyma Tutanağı:</b> Su ürünlerine ve/veya istihsal vasıtasına (ağ, zıpkın, jeneratör, tekne vb.) el konulduysa cinsi, adedi, ağ göz açıklığı, markası ve teslim edilen yediemin açıkça belirtilerek düzenlenir.</li>
        <li><b>İdari Para Cezası (İPC) Kararı:</b> 1380 s. Kanun 36. maddesindeki ilgili bent ve güncel yıl tarifesine göre (gemi boyu/gırgır katsayısı ve <b>son 2 yılda tekerrür</b> kontrolü SUBİS'ten yapılarak!) hazırlanır ve İl/İlçe Müdürü onayına sunulur.</li>
        <li><b>Tebligat (7201 s. Kanun):</b> İPC Kararı ihlali yapana elden imza karşılığı veya PTT iadeli taahhütlü / e-Tebligat ile tebliğ edilir. <b>Tebliğ tarihi tüm yasal sürelerin başlangıcıdır!</b></li>
        <li><b>Ödeme, %25 Peşin İndirim ve İtiraz (5326 s. Kabahatler Kanunu m. 17 &amp; m. 27):</b>
            <ul>
                <li>Tebliğden itibaren <b>15 gün</b> içinde Sulh Ceza Hakimliğine itiraz edilebilir.</li>
                <li>Tebliğden itibaren kanun yoluna başvurmadan (<b>15 gün içinde</b>) ödeme yapılırsa <b>1/4 (%25) peşin ödeme indirimi</b> uygulanır (5326 s. K. m. 17/6).</li>
                <li>Süresinde ödenmeyen ve kesinleşen cezalar tahsilat için ilgili <b>Vergi Dairesine / Malmüdürlüğüne</b> bildirilir.</li>
            </ul>
        </li>
        <li><b>SUBİS Kaydı:</b> Tüm tutanak ve İPC kararları tekerrür takibi (2 yıl içinde tekrarda <b>2 kat ceza</b>!) için mutlaka SUBİS İhlal Modülüne işlenir.</li>
    </ol>

    <h2 class="section-title">2.3. El Konulan Su Ürünleri ve İstihsal Vasıtaları</h2>
    <ul>
        <li><b>Canlı Su Ürünleri:</b> Yaşama şansı olanlar (ör. yavru balık, midye, ıstakoz, sazan) tutanakla derhal <b>doğal ortamına (suya) iade edilir</b> ve fotoğraflanır.</li>
        <li><b>Ölü Ancak İnsan Tüketimine Uygun Ürünler:</b> Veteriner hekim/gıda kontrolörü muayenesi sonrası değer kaybetmeden <b>satışı yapılır</b> (geliri emanet/hazine hesabına) veya sosyal yardım kurumlarına/askeri birliklere tutanakla <b>bağışlanır</b>.</li>
        <li><b>Tüketime Uygun Olmayan Ürünler:</b> Sağlık riski taşıyan bozulmuş ürünler tutanakla <b>imha edilir</b>.</li>
        <li><b>İstihsal Vasıtaları (Ağ, Trol, Elektroşok vb.):</b> Mülkiyeti kamuya geçirilen yasak av araçları (ör. misina ağ, elektroşok cihazı) kesinleşmeden sonra komisyon marifetiyle <b>imha edilir</b>; yasal olarak kullanılabilir vasıtalar ise Milli Emlak / Defterdarlık aracılığıyla tasfiye edilir.</li>
    </ul>

    <div class="warn-box">
        <div class="warn-box-title">Kritik Uyarı — Gemiye El Koyma ve Ruhsat İptali</div>
        <p>
            Her ihlalde balıkçı gemisine el konulmaz! Gemiye el koyma veya ruhsat askıya alma/iptal işlemleri yalnızca Kanunun 36. maddesinde açıkça belirtilen ağır ihlallerde
            (ör. yasak sahada trol, tekerrür halleri, ruhsatsız gemi tekrarı) uygulanır. Tereddütte daima <b>İPC El Kitabı</b>'ndaki <i>"İstihsal Vasıtasına El Koyma"</i> sütunu kontrol edilmelidir.
        </p>
    </div>

    <h2 class="section-title">2.4. En Sık Uygulanan 1380 s. Kanun İhlal Maddeleri Özeti</h2>
    <table class="data-table">
        <thead>
            <tr>
                <th style="width:18%;">Ceza Maddesi</th>
                <th style="width:16%;">Kanun Mad.</th>
                <th style="width:42%;">İhlal Konusu</th>
                <th style="width:24%;">Önemli Not</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td><b>Madde 36/a-1, 2, 3</b></td>
                <td>m. 3</td>
                <td>Ruhsatsız kişi/gemi avcılığı veya ruhsatı göstermeme</td>
                <td>Gemi ruhsatsızsa ağır İPC</td>
            </tr>
            <tr>
                <td><b>Madde 36/a-5</b></td>
                <td>m. 3/7</td>
                <td>Amatör avcılık kurallarına aykırılık (6/2 Tebliğ)</td>
                <td>Satış yasağı &amp; boy/miktar</td>
            </tr>
            <tr>
                <td><b>Madde 36/d</b></td>
                <td>m. 19</td>
                <td>Patlayıcı, zehirli, bayıltıcı madde ve elektrikle avcılık</td>
                <td>Ağır İPC + Adli ihbar + El koyma</td>
            </tr>
            <tr>
                <td><b>Madde 36/e</b></td>
                <td>m. 20</td>
                <td>İstihsal yerlerine zararlı/kirletici madde dökülmesi</td>
                <td>Numune + Çevre İl Müd. koord.</td>
            </tr>
            <tr>
                <td><b>Madde 36/h</b></td>
                <td>m. 23/a, 23/b</td>
                <td>Yasak yer, zaman, tür, boy ve uygun olmayan av aracı</td>
                <td>12-22m (x2), &gt;22m / Gırgır (x3)</td>
            </tr>
            <tr>
                <td><b>Madde 36/i</b></td>
                <td>m. 24/a, 24/b</td>
                <td>Dip trolü yasakları (Marmara/Boğazlar/İçsu &amp; diğerleri)</td>
                <td>Çok yüksek İPC + El koyma</td>
            </tr>
            <tr>
                <td><b>Madde 36/j</b></td>
                <td>m. 25</td>
                <td>Yasak su ürünlerinin nakli, satışı ve imalatta kullanımı</td>
                <td>Ürünlere el konulur</td>
            </tr>
            <tr>
                <td><b>Madde 36/l</b></td>
                <td>m. 28</td>
                <td>Bilgi/belge vermeme, denetimi engelleme</td>
                <td>Kolluk desteği istenebilir</td>
            </tr>
        </tbody>
    </table>
</div>

<!-- BÖLÜM 3 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 3 — SU ÜRÜNLERİ YETİŞTİRİCİLİĞİ İŞLEMLERİ</h1>
    <p>
        Denizlerde (ağ kafes — Türk Somonu, Levrek, Çipura, Midye vb.) ve içsularda (alabalık havuz/kafes tesisleri)
        yetiştiricilik faaliyetlerinin projelendirilmesi, izni, takibi ve desteklenmesi Şubemizin en yoğun teknik alanlarından biridir.
    </p>

    <h2 class="section-title">3.1. Yeni Yetiştiricilik Tesisi Kurma Süreci</h2>
    <ol>
        <li><b>Ön İzin Başvurusu:</b> Müteşebbis; dilekçe, saha koordinatları (UTM/Coğrafi) ve kurulacak tesis/tür/kapasite bilgisiyle İl Müdürlüğüne başvurur.</li>
        <li><b>Saha İncelemesi ve Kurum Görüşleri:</b> Şube teknik ekibi sahayı yerinde inceler; deniz/içsu durumuna göre <b>DSİ, Çevre Şehircilik ve İklim Değişikliği (ÇED), Ulaştırma/Liman Başkanlığı, Kültür ve Turizm, Milli Emlak / Orman</b> kurumlarından uygun görüşler alınır.</li>
        <li><b>Ön İzin ve Kesin Proje Onayı:</b> Uygun görüşler tamamlanınca Bakanlık (BSGM) veya İl Müdürlüğü (kapasite sınırına göre) tarafından <b>Ön İzin</b> verilir. Ardından yetkili mühendisçe hazırlanan <b>Kesin Proje</b> onaylanır.</li>
        <li><b>Su Alanı / Hazine Kiralama:</b> Onaylı proje ile birlikte su yüzeyi/kara alanı için ilgili idareyle (İl Müdürlüğü / Milli Emlak / DSİ) <b>Kira Sözleşmesi</b> imzalanır.</li>
        <li><b>Yetiştiricilik Belgesi Düzenlenmesi:</b> Tesisin projeye uygun kurulduğu yerinde tespit edilince <b>Su Ürünleri Yetiştiricilik Belgesi</b> düzenlenir ve SÜBS/SUBİS'e işlenir.</li>
    </ol>

    <div class="law-box">
        <div class="law-box-title">Mevzuat Dayanağı — 1380 s. Kanun m. 13 &amp; Su Ürünleri Yetiştiriciliği Yönetmeliği</div>
        <p>
            <b>Kanun m. 13:</b> Su ürünleri yetiştiriciliği yapmak isteyenler Bakanlıktan izin almak ve onaylı projeye uygun tesis kurmak zorundadır.
            İzinsiz yetiştiricilik tesisi kuranlara veya Yetiştiricilik Yönetmeliğine aykırı hareket edenlere <b>Kanun m. 36/c</b> uyarınca İPC uygulanır ve faaliyet durdurulabilir.
        </p>
    </div>

    <h2 class="section-title">3.2. Mevcut Tesis İşlemleri ve Periyodik Denetimler</h2>
    <ul>
        <li><b>Kapasite Artırımı / Tür Değişikliği / Yer Değişikliği:</b> Yeni tesis kurulumuna benzer şekilde revize proje, gerekli kurum/ÇED görüşleri ve onay süreci yürütülür.</li>
        <li><b>Tesis Devri veya Kiralama:</b> Bakanlık/İl Müdürlüğü onayı alınmadan yetiştiricilik belgesi ve kiralanan alan üçüncü kişilere devredilemez.</li>
        <li><b>Pasif / İptal Takibi:</b> Belirlenen sürelerde üretime geçmeyen veya üst üste üretim yapmayan tesisler tespit edilerek tutanak altına alınır; mevzuat gereği <b>Yetiştiricilik Belgesi iptal</b> süreci başlatılır.</li>
        <li><b>Tesis Denetimleri:</b> Yılda en az 2 kez (veya risk bazlı) kapasite aşımı, koordinat dışına taşma, çevre temizliği, balık sağlığı ve stok kayıtları kontrol edilir.</li>
    </ul>

    <h2 class="section-title">3.3. Su Ürünleri Yetiştiriciliği Desteklemeleri</h2>
    <p>Her yıl yayımlanan <b>Tarımsal Desteklemelere İlişkin Cumhurbaşkanı Kararı ve Uygulama Tebliği</b> kapsamında:</p>
    <ul>
        <li>Yetiştiricilerin başvuru dilekçesi, e-Fatura/müstahsil makbuzu, sevk irsaliyesi, hasat/stok tespit tutanakları ve SÜBS kayıtları incelenir.</li>
        <li>Hasat öncesi/sırasında yerinde kontroller yapılarak gerçek üretim miktarları doğrulanır.</li>
        <li>Hazırlanan <b>İcmal-1</b> listeleri askıya çıkarılır, itirazlar değerlendirilir ve kesinleşen <b>İcmal-2 / İcmal-3</b> listeleri ödeme için Bakanlığa gönderilir.</li>
    </ul>
</div>

<!-- BÖLÜM 4 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 4 — KAYNAK YÖNETİMİ, STOK TESPİTİ VE ACİL MÜDAHALE</h1>

    <h2 class="section-title">4.1. İçsu Avlak Sahalarının Kiralanması ve Stok Tespiti</h2>
    <ul>
        <li><b>Kiralama Önceliği:</b> Devletin hüküm ve tasarrufu altındaki göl, baraj gölü ve akarsuların avcılık hakkı öncelikle o bölgede kurulu ve en az %51 üyesi bölge balıkçısı olan <b>Su Ürünleri Kooperatiflerine</b> pazarlık usulüyle kiralanır; kooperatif yoksa ihale ile kiralanır.</li>
        <li><b>Stok Tespit Çalışmaları:</b> Kiralanacak veya kira süresi yenilenecek avlak sahalarında Bakanlık/Araştırma Enstitüsü koordinasyonunda örnekleme ağlarıyla <b>Stok Tespiti</b> yapılır, yıllık avlanabilir kota (ton) ve muhammen kira bedeli belirlenir.</li>
        <li><b>Takip:</b> Kiracının yıllık kira bedelini süresinde ödeyip ödemediği, kota aşımı yapıp yapmadığı ve yasak dönemlere uyup uymadığı düzenli denetlenir.</li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat Dayanağı — 1380 s. Kanun m. 4 &amp; Su Ürünleri Üretiminde Kiralama Yönetmeliği</div>
        <p>
            <b>Kanun m. 4:</b> Hazinenin veya Devlet Su İşlerinin mülkiyetinde/tasarrufunda bulunan su ürünleri istihsal yerleri,
            Tarım ve Orman Bakanlığının uygun görüşü alınarak öncelikle bölge su ürünleri kooperatiflerine kiralanır.
        </p>
    </div>

    <h2 class="section-title">4.2. Balıklandırma (Yavru Balık Salımı) Çalışmaları</h2>
    <ol>
        <li>Bakanlık Su Ürünleri Araştırma Enstitülerinden/Üretim İstasyonlarından ilimize tahsis edilen yavru balıklar (sazan, kalkan, alabalık vb.) için uygun su kaynakları belirlenir.</li>
        <li>Yavrular oksijenli poşet/tanklarla nakledilir, su sıcaklığı adaptasyonu yapılarak suya bırakılır.</li>
        <li>Koordinat, bırakılan tür, adet ve su sıcaklığı bilgilerini içeren <b>Balıklandırma Tutanağı</b> düzenlenir, fotoğraflanır ve SUBİS'e kaydedilir.</li>
    </ol>

    <h2 class="section-title">4.3. Toplu Balık Ölümleri ve Su Kirliliği İhbarlarında Acil Müdahale</h2>
    <p>Bir akarsu, göl veya deniz kıyısında <b>toplu balık ölümü</b> veya <b>kimyasal/evsel deşarj kirliliği</b> ihbarı geldiğinde saatler çok önemlidir:</p>
    <ol>
        <li><b>Hızlı İntikal ve Gözlem:</b> Olay yerine derhal gidilir; suyun rengi, kokusu, olası deşarj borusu/fabrika/tarımsal kaynak gözlemlenir, fotoğraf ve video çekilir.</li>
        <li><b>Fizikokimyasal Ölçüm:</b> Sahada oksijenmetre/pH metre ile <b>Çözünmüş Oksijen (mg/L), Su Sıcaklığı (°C), pH ve İletkenlik</b> anında ölçülür ve tutanağa yazılır.</li>
        <li><b>Su Numunesi Alma:</b> Kirlilik kaynağının <b>memba (üst), deşarj noktası ve mansap (alt)</b> kısmından temiz şişelere (kimyasal ve mikrobiyolojik analiz için ayrı) numune alınır, mühürlenir ve soğuk zincirle yetkili laboratuvara gönderilir.</li>
        <li><b>Balık Numunesi Alma:</b> Mümkünse <b>yeni ölmüş veya can çekişen</b> balıklardan (bozulmamış) buz akülü kap içinde soğuk zincirle <b>Veteriner Kontrol Enstitüsüne</b> (hastalık/toksikoloji analizi için) gönderilir.</li>
        <li><b>Kurumlar Arası Bildirim:</b> Çevre, Şehircilik ve İklim Değişikliği İl Müdürlüğüne, DSİ'ye ve gerekirse Cumhuriyet Başsavcılığına resmi yazı ile bilgi verilir. Failin tespiti halinde <b>1380 s. Kanun m. 20 &amp; m. 36/e</b> uyarınca işlem yapılır.</li>
    </ol>

    <div class="warn-box">
        <div class="warn-box-title">Sahada Unutulmaması Gereken Altın Kural</div>
        <p>
            Kokuşmuş ve günler önce ölmüş balıktan alınan numune laboratuvarda kesin sonuç vermez; ayrıca kirlilik dalgası akarsuda hızla uzaklaşır.
            Bu nedenle ihbar alındığı an <b>aynı gün ve gecikmeden</b> numune alınmalıdır.
        </p>
    </div>
</div>

<!-- BÖLÜM 5 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 5 — BALIKÇI BARINAKLARI VE KARAYA ÇIKIŞ NOKTALARI</h1>

    <h2 class="section-title">5.1. Balıkçı Barınakları Kiralama ve Denetimi</h2>
    <ul>
        <li><b>İşletme ve Kiralama:</b> Balıkçı barınaklarının (liman/çekek yeri) kiralama süreçlerinde Bakanlığımız görüşü esastır; öncelik barınaktan faydalanan <b>Su Ürünleri Kooperatiflerine</b> verilir.</li>
        <li><b>Periyodik Barınak Denetimleri:</b> Yılda en az iki kez yapılan denetimlerde:
            <ul>
                <li>Barınağın amacı dışında (turizm/özel yat işgali vb.) kullanılıp kullanılmadığı,</li>
                <li>Karaya çıkış ve soğuk muhafaza/buzhane şartları ile hijyen durumu,</li>
                <li>İdari bina, çekek yeri, atık yağ/çöp toplama ve güvenlik tedbirleri,</li>
                <li>Kooperatifin kira sözleşmesi ve barınak işletme talimatına uyumu kontrol edilip <b>Barınak Denetim Formu</b> düzenlenir.</li>
            </ul>
        </li>
    </ul>

    <div class="law-box">
        <div class="law-box-title">Mevzuat Dayanağı — Balıkçı Barınakları Yönetmeliği</div>
        <p>
            Balıkçı barınakları öncelikle balıkçı gemilerinin barınması, av araçlarının bakımı ve avlanan su ürünlerinin hijyenik şekilde karaya çıkarılması için tahsis edilmiştir.
            Sözleşmeye ve yönetmeliğe aykırı işletme tespitinde kiracı kooperatife süre verilerek ihtar yapılır; giderilmezse fesih süreci başlatılır.
        </p>
    </div>

    <h2 class="section-title">5.2. Karaya Çıkış Noktaları ve Satış Yeri Kontrolleri</h2>
    <ul>
        <li><b>Karaya Çıkış Noktaları:</b> Ticari olarak avlanan su ürünleri yalnızca Bakanlıkça belirlenmiş ve ilan edilmiş <b>Karaya Çıkış Noktalarından</b> karaya çıkarılabilir.</li>
        <li><b>Satış Yeri ve Nakil Kontrolleri:</b>
            <ul>
                <li>Balıkçı tezgahları, haller ve nakil araçlarında <b>asgari boy limitleri</b> (ör. Hamsi 9 cm, İstavrit 13 cm, Palamut 25 cm, Lüfer 18 cm, Kalkan 45 cm — güncel 6/1 Tebliğ çizelgesinden kontrol edilir!) ölçülür.</li>
                <li>Yasak sezonda satışa sunulan ürünlerin <b>Stok Tespit Belgesi</b> ve <b>Nakil/Menşe Belgesi</b> mutlaka istenir; belgesiz yasak ürünlere el konulur ve <b>Kanun m. 25 &amp; m. 36/j</b> uyarınca İPC uygulanır.</li>
                <li>12 m üzeri gemilerin <b>Seyir Defteri (e-Seyir)</b> bildirimleri SUBİS üzerinden kontrol edilir.</li>
            </ul>
        </li>
    </ul>
</div>

<!-- BÖLÜM 6 -->
<div class="page-break">
    <h1 class="chapter-title">BÖLÜM 6 — KOOPERATİFLER, İSTATİSTİK, SUBİS VE KONTROL LİSTESİ</h1>

    <h2 class="section-title">6.1. Su Ürünleri Kooperatifleri İşlemleri</h2>
    <ul>
        <li><b>Kuruluş ve Anasözleşme:</b> 1163 sayılı Kooperatifler Kanunu ve 1380 sayılı Kanun kapsamında kurulan Su Ürünleri Kooperatiflerinin kuruluş/anasözleşme değişikliği işlemleri takip edilir.</li>
        <li><b>Genel Kurul ve Bakanlık Temsilcisi:</b> Kooperatif genel kurullarına Şubemizden <b>Bakanlık Temsilcisi</b> görevlendirilir. Toplantı nisabı, gündem, yönetim/denetim kurulu seçimleri ve tutanakların mevzuata uygunluğu denetlenir.</li>
        <li><b>KOOPBİS / Kayıt Takibi:</b> Kooperatif ortak listeleri, organ değişiklikleri ve faaliyet raporları takip edilir.</li>
    </ul>

    <h2 class="section-title">6.2. SUBİS, İstatistikler, Yazışmalar ve Brifing</h2>
    <ul>
        <li><b>SUBİS (Su Ürünleri Bilgi Sistemi):</b> Şubemizin ana dijital omurgasıdır. Ruhsat, ihlal/İPC, gemi izinleri, balıklandırma, nakil belgesi ve denetim sayıları düzenli olarak SUBİS'e girilir.</li>
        <li><b>Üretim ve Avcılık İstatistikleri:</b> Aylık ve yıllık avcılık/yetiştiricilik üretim verileri derlenerek TÜİK ve BSGM'ye bildirilir.</li>
        <li><b>EBYS ve CİMER Yazışmaları:</b> Vatandaş ihbarları ve CİMER başvuruları yasal süresi içinde (genellikle en geç 15 iş günü; acil ihbarlarda aynı gün) sahada incelenerek mevzuat dayanaklı ve nazik bir dille cevaplanır.</li>
        <li><b>Kurumsal Brifing:</b> İlimizin gemi sayısı, aktif yetiştiricilik tesisi ve kapasitesi (ton/yıl), barınak sayısı, yıllık denetim ve İPC istatistikleri güncel tutulur.</li>
    </ul>

    <h2 class="section-title">6.3. Şubeye Yeni Başlayan Personel İçin İlk Hafta Kontrol Listesi</h2>
    <table class="data-table">
        <thead>
            <tr>
                <th style="width:10%;">Sıra</th>
                <th style="width:32%;">Yapılacak İş</th>
                <th style="width:58%;">Açıklama / Nereden Temin Edilir?</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td><b>1</b></td>
                <td><b>EBYS &amp; SUBİS Yetkisi</b></td>
                <td>Şube Müdürü onayıyla EBYS birim tanımlaması ve SUBİS / SÜBS kullanıcı hesabı açtırılır.</td>
            </tr>
            <tr>
                <td><b>2</b></td>
                <td><b>Kontrol Görevlisi Kimliği</b></td>
                <td>1380 sayılı Kanun denetim yetkisi için Kontrol Görevlisi Kimlik Kartı başvurusu yapılır.</td>
            </tr>
            <tr>
                <td><b>3</b></td>
                <td><b>Temel Mevzuat Okuması</b></td>
                <td>1380 s. Kanun (özellikle m. 3, 13, 19–25, 33, 36), 6/1 Ticari ve 6/2 Amatör Tebliğ incelenir.</td>
            </tr>
            <tr>
                <td><b>4</b></td>
                <td><b>İPC El Kitabı İncelemesi</b></td>
                <td>BSÜSY sistemindeki güncel yıl <b>İPC El Kitabı</b> telefon/bilgisayara indirilir.</td>
            </tr>
            <tr>
                <td><b>5</b></td>
                <td><b>Saha &amp; Tesis Tanıma</b></td>
                <td>Deneyimli personelle birlikte ilimizdeki balıkçı barınakları, karaya çıkış noktaları ve kafes/havuz tesisleri ziyaret edilir.</td>
            </tr>
            <tr>
                <td><b>6</b></td>
                <td><b>BSÜSY Yetki Tanımı</b></td>
                <td>Görevlendirildiğiniz alana göre (Avcılık, Yetiştiricilik, Ruhsat, Kaynak Yönetimi, Barınak vb.) BSÜSY yetkileriniz açılır.</td>
            </tr>
        </tbody>
    </table>

    <div class="note-box">
        <div class="note-box-title">Önemli Hatırlatma</div>
        <p>
            Mevzuat (özellikle Ticari/Amatör Tebliğler, Destekleme Tebliğleri ve yıllık İPC tutarları) dönemsel olarak güncellenmektedir.
            Her işlem öncesinde <b>BSÜSY &rarr; 1380 Sayılı Mevzuat</b> ve <b>Resmi Gazete / BSGM duyuruları</b> üzerinden en güncel halin teyit edilmesi esastır.
        </p>
    </div>
</div>
"""


def build_pdf():
    os.makedirs(DOCS_DIR, exist_ok=True)
    raw_pdf = OUT_PDF + ".raw"
    archive = fitz.Archive(FONT_DIR)
    story = fitz.Story(html=HTML_BODY, user_css=CSS, archive=archive)
    mediabox = fitz.paper_rect("a4")  # 595 x 842 pt
    margin_x = 42
    margin_top = 42
    margin_bottom = 44
    content_rect = fitz.Rect(margin_x, margin_top, mediabox.width - margin_x, mediabox.height - margin_bottom)

    writer = fitz.DocumentWriter(raw_pdf)
    page_num = 0
    more = True
    while more:
        page_num += 1
        dev = writer.begin_page(mediabox)
        more, _ = story.place(content_rect)
        story.draw(dev)
        writer.end_page()
    writer.close()

    # Sayfa numaraları ve üst/alt bilgi + PDF metadata ekle (kapak hariç)
    doc = fitz.open(raw_pdf)
    total_pages = len(doc)
    font_reg = fitz.Font(fontfile=os.path.join(FONT_DIR, "arial.ttf"))
    font_bold = fitz.Font(fontfile=os.path.join(FONT_DIR, "arialbd.ttf"))

    for i, page in enumerate(doc):
        if i == 0:
            continue
        page.insert_font(fontname="ar", fontfile=os.path.join(FONT_DIR, "arial.ttf"))
        page.insert_font(fontname="arb", fontfile=os.path.join(FONT_DIR, "arialbd.ttf"))

        # Üst ince çizgi ve başlık
        y_top = 28
        page.draw_line(fitz.Point(margin_x, y_top + 4), fitz.Point(mediabox.width - margin_x, y_top + 4), color=(0.8, 0.84, 0.88), width=0.6)
        page.insert_text(
            fitz.Point(margin_x, y_top),
            "Sinop İl Tarım ve Orman Müdürlüğü — Balıkçılık ve Su Ürünleri Şube Müdürlüğü",
            fontname="ar",
            fontsize=7.5,
            color=(0.39, 0.45, 0.55),
        )
        right_txt = "Şube İşlemleri El Kitabı"
        rw = font_bold.text_length(right_txt, fontsize=7.5)
        page.insert_text(
            fitz.Point(mediabox.width - margin_x - rw, y_top),
            right_txt,
            fontname="arb",
            fontsize=7.5,
            color=(0.05, 0.23, 0.4),
        )

        # Alt çizgi ve sayfa no
        y_bot = mediabox.height - 24
        page.draw_line(fitz.Point(margin_x, y_bot - 10), fitz.Point(mediabox.width - margin_x, y_bot - 10), color=(0.8, 0.84, 0.88), width=0.6)
        p_txt = f"Sayfa {i + 1} / {total_pages}"
        pw = font_reg.text_length(p_txt, fontsize=8)
        page.insert_text(
            fitz.Point((mediabox.width - pw) / 2, y_bot),
            p_txt,
            fontname="ar",
            fontsize=8,
            color=(0.39, 0.45, 0.55),
        )

    doc.set_metadata({
        "title": "Şube İşlemleri El Kitabı — Balıkçılık ve Su Ürünleri Şube Müdürlüğü",
        "author": "Sinop İl Tarım ve Orman Müdürlüğü - Balıkçılık ve Su Ürünleri Şube Müdürlüğü",
        "subject": "Yeni Personel Görev, İş Akışı ve Mevzuat Rehberi",
    })

    doc.save(OUT_PDF, deflate=True)
    doc.close()
    for tmp in (raw_pdf, OUT_PDF + ".tmp"):
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except Exception:
                pass
    print(f"Generated {OUT_PDF} ({total_pages} pages)")


if __name__ == "__main__":
    build_pdf()
