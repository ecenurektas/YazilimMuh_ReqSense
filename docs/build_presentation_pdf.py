"""ReqSense için sade, editoryal 10 slaytlık 16:9 PDF sunumu oluşturur."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

DOCS_DIR = Path(__file__).resolve().parent
OUTPUT_PDF = DOCS_DIR / "ReqSense-Sunum.pdf"

BROWSER_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


def _find_browser() -> str:
    for candidate in BROWSER_CANDIDATES:
        if Path(candidate).exists():
            return candidate
    for name in ("chrome", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    raise FileNotFoundError("Sunum PDF üretimi için Chrome veya Edge bulunamadı.")


SLIDES_HTML = """
<!-- SLIDE 1: KAPAK -->
<section class="slide slide-dark slide-cover">
  <div class="cover-grid">
    <div class="cover-left">
      <div class="accent-bar"></div>
      <h1 class="display-title">ReqSense</h1>
      <p class="cover-lead">
        Serbest doğal dil metinlerinden yapılandırılmış, ölçülebilir ve test edilebilir yazılım gereksinimleri üreten yapay zekâ destekli analiz sistemi.
      </p>
      <div class="cover-author">
        <span class="author-name">Ecenur Ektaş</span>
        <span class="author-sep">·</span>
        <span>Kastamonu Üniversitesi</span>
        <span class="author-sep">·</span>
        <span>Aralık 2026</span>
      </div>
    </div>

    <div class="cover-art">
      <svg viewBox="0 0 380 420" width="360" height="398" xmlns="http://www.w3.org/2000/svg">
        <!-- Ham metin bloğu -->
        <rect x="20" y="24" width="340" height="106" rx="14" fill="#1E2026" stroke="#2F333D" stroke-width="1.2"/>
        <text x="42" y="54" fill="#9CA3AF" font-family="DM Sans, Segoe UI, sans-serif" font-size="11" font-weight="600" letter-spacing="1.2">SERBEST METİN</text>
        <rect x="42" y="68" width="248" height="7" rx="3.5" fill="#3F4452"/>
        <rect x="42" y="85" width="176" height="7" rx="3.5" fill="#B45309" opacity="0.85"/>
        <rect x="228" y="85" width="88" height="7" rx="3.5" fill="#3F4452"/>
        <rect x="42" y="102" width="212" height="7" rx="3.5" fill="#3F4452"/>

        <!-- Aşağı akış çizgisi -->
        <line x1="190" y1="130" x2="190" y2="176" stroke="#14B8A6" stroke-width="1.8" stroke-dasharray="4 4"/>
        <circle cx="190" cy="154" r="14" fill="#0F766E"/>
        <path d="M185 153 L190 159 L195 153" fill="none" stroke="#FAF9F6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>

        <!-- Yapılandırılmış çıktılar -->
        <rect x="20" y="184" width="162" height="92" rx="12" fill="#1B2727" stroke="#0F766E" stroke-width="1.2"/>
        <text x="38" y="212" fill="#5EEAD4" font-family="DM Sans, Segoe UI, sans-serif" font-size="11" font-weight="700">FR / NFR</text>
        <text x="38" y="236" fill="#E4E4E7" font-family="DM Sans, Segoe UI, sans-serif" font-size="12.5">Kodlanmış ve</text>
        <text x="38" y="254" fill="#E4E4E7" font-family="DM Sans, Segoe UI, sans-serif" font-size="12.5">öncelikli maddeler</text>

        <rect x="198" y="184" width="162" height="92" rx="12" fill="#261E18" stroke="#B45309" stroke-width="1.2"/>
        <text x="216" y="212" fill="#FBBF24" font-family="DM Sans, Segoe UI, sans-serif" font-size="11" font-weight="700">BELİRSİZLİK</text>
        <text x="216" y="236" fill="#E4E4E7" font-family="DM Sans, Segoe UI, sans-serif" font-size="12.5">Muğlak ifadelere</text>
        <text x="216" y="254" fill="#E4E4E7" font-family="DM Sans, Segoe UI, sans-serif" font-size="12.5">somut öneriler</text>

        <rect x="20" y="294" width="340" height="98" rx="12" fill="#1E2026" stroke="#2F333D" stroke-width="1.2"/>
        <text x="42" y="324" fill="#9CA3AF" font-family="DM Sans, Segoe UI, sans-serif" font-size="11" font-weight="600" letter-spacing="1.2">ÇEVİK ÇIKTILAR &amp; DIŞA AKTARIM</text>
        <text x="42" y="349" fill="#F4F4F5" font-family="DM Sans, Segoe UI, sans-serif" font-size="13">Kullanıcı Hikâyeleri · Given–When–Then</text>
        <text x="42" y="372" fill="#5EEAD4" font-family="DM Sans, Segoe UI, sans-serif" font-size="12" font-weight="600">Markdown (.md)   ·   CSV (.csv)   ·   JSON (.json)</text>
      </svg>
    </div>
  </div>
</section>

<!-- SLIDE 2: NEDEN İHTİYAÇ VAR? -->
<section class="slide">
  <h2 class="slide-title">Neden böyle bir sisteme ihtiyaç var?</h2>
  <p class="slide-lead">
    Yazılım projelerinde en pahalı hatalar kodlama aşamasında değil, en başta yanlış anlaşılan gereksinimlerde ortaya çıkar.
  </p>

  <div class="split-asymmetric">
    <div class="quote-panel">
      <div class="quote-label">Gerçek hayatta paydaş notu</div>
      <p class="quote-text">
        “Öğrenciler başvuru yapabilsin, danışmanlar onaylasın. Sistem
        <span class="hl-warn">çok hızlı çalışsın</span>, arayüzü
        <span class="hl-warn">kullanıcı dostu</span> olsun, veriler
        <span class="hl-warn">güvenli saklansın</span> ve
        <span class="hl-warn">gerektiğinde</span> rapor alabilelim.”
      </p>
      <p class="quote-caption">
        Altı çizili ifadeler özneldir; geliştirici ile müşteri aynı cümleden farklı şeyler anlar.
      </p>
    </div>

    <div class="editorial-list">
      <div class="ed-item">
        <h3>Manuel analiz zaman alır</h3>
        <p>Mülakat notlarını fonksiyonel, fonksiyonel olmayan gereksinimlere ve test kriterlerine ayırmak saatler sürer.</p>
      </div>
      <div class="ed-item">
        <h3>Öncelik ve kabul şartı eksiktir</h3>
        <p>Neyin zorunlu olduğu ve bir işin hangi koşulda “tamamlandı” sayılacağı baştan netleşmez.</p>
      </div>
      <div class="ed-item">
        <h3>Geç fark edilen hata pahalıdır</h3>
        <p>ISO/IEC/IEEE 29148 standartlarına göre gereksinimler baştan açık, ölçülebilir ve izlenebilir olmalıdır.</p>
      </div>
    </div>
  </div>
</section>

<!-- SLIDE 3: REQSENSE NE ÜRETİR? -->
<section class="slide">
  <h2 class="slide-title">ReqSense serbest metni nasıl anlamlandırır?</h2>
  <p class="slide-lead">
    Kullanıcının yazdığı tek bir paragraftan dört temel yazılım mühendisliği çıktısını aynı anda üretir.
  </p>

  <div class="output-grid">
    <div class="output-block">
      <div class="output-tag tag-teal">Gereksinimler</div>
      <h3>FR ve NFR ayrımı</h3>
      <p>Sistemin <strong>ne yapacağını</strong> (fonksiyonel) ve <strong>hangi kalitede yapacağını</strong> (performans, güvenlik, kullanılabilirlik) ayrı ayrı kodlayarak listeler.</p>
    </div>

    <div class="output-block">
      <div class="output-tag tag-amber">Kalite Denetimi</div>
      <h3>Belirsizlik uyarıları</h3>
      <p>“Hızlı”, “modern”, “kolay” gibi ölçülemez ifadeleri tespit eder ve analiste somut metrik öneren uyarılar ekler.</p>
    </div>

    <div class="output-block">
      <div class="output-tag tag-teal">Kapsam Yönetimi</div>
      <h3>MoSCoW önceliklendirmesi</h3>
      <p>Her gereksinimi bağlama göre <strong>Must</strong>, <strong>Should</strong>, <strong>Could</strong> veya <strong>Won’t</strong> olarak sınıflandırır.</p>
    </div>

    <div class="output-block">
      <div class="output-tag tag-slate">Çevik ve Test Hazırlığı</div>
      <h3>Hikâye ve Kabul Kriterleri</h3>
      <p>Kullanıcı gözünden <em>Rol–Hedef–Fayda</em> hikâyeleri ve doğrudan teste çevrilebilen <em>Given–When–Then</em> ölçütleri yazar.</p>
    </div>
  </div>
</section>

<!-- SLIDE 4: SİSTEM GENEL OLARAK NASIL ÇALIŞIR? -->
<section class="slide">
  <h2 class="slide-title">Sistem arka planda nasıl çalışır?</h2>
  <p class="slide-lead">
    Kullanıcı metni gönderdiği andan dosyanın indirilmesine kadar tüm süreç dört aşamalı kontrollü bir hattan geçer.
  </p>

  <div class="pipeline">
    <div class="pipe-step">
      <div class="pipe-index">01</div>
      <h3>Girdi Doğrulama</h3>
      <p>Metin sunucuya ulaştığında önce boş veya 20 karakterden kısa olup olmadığı denetlenir. Geçersiz girdiler yapay zekâya hiç gitmeden kullanıcıya Türkçe uyarı olarak döner.</p>
    </div>
    <div class="pipe-arrow">→</div>
    <div class="pipe-step">
      <div class="pipe-index">02</div>
      <h3>Şablonlu Yapay Zekâ</h3>
      <p>Yapay zekâdan serbest yorum değil, kesin tanımlı bir şablonu doldurması istenir. Birincil model yoğunluk verirse sistem beklemeden otomatik olarak yedek modele geçer.</p>
    </div>
    <div class="pipe-arrow">→</div>
    <div class="pipe-step">
      <div class="pipe-index">03</div>
      <h3>İlişkisel Kayıt</h3>
      <p>Doğrulanan sonuçlar tek işlemde veritabanına yazılır. Her kullanıcı hikâyesi ilgili gereksinime, her kabul kriteri de kendi hikâyesine bağlanır.</p>
    </div>
    <div class="pipe-arrow">→</div>
    <div class="pipe-step">
      <div class="pipe-index">04</div>
      <h3>Düzenleme &amp; Aktarım</h3>
      <p>Kullanıcı çıktıyı inceleyip düzenler, değişiklikleri kaydeder ve onaylanan dokümanı Markdown, CSV veya JSON formatında bilgisayarına indirir.</p>
    </div>
  </div>

  <div class="quiet-strip">
    <strong>Kesintisiz çalışma güvencesi:</strong> İnternet bağlantısı kesilirse veya dış yapay zekâ servisi yanıt vermezse uygulama çökmez; yerleşik çevrimdışı <em>Demo Modu</em> aynı veri yapısıyla süreci sürdürür.
  </div>
</section>

<!-- SLIDE 5: NASIL KULLANILIR? -->
<section class="slide">
  <h2 class="slide-title">Uygulama nasıl kullanılır?</h2>
  <p class="slide-lead">
    Harici bir kılavuza gerek kalmadan, sade bir çalışma alanında birkaç dakika içinde tam analiz elde edilir.
  </p>

  <div class="usage-layout">
    <!-- Minimalist Arayüz Önizleme -->
    <div class="mockup-frame">
      <div class="mockup-bar">
        <span class="dot"></span><span class="dot"></span><span class="dot"></span>
        <span class="mockup-url">ReqSense Çalışma Alanı</span>
        <span class="mockup-status">● Bağlı</span>
      </div>
      <div class="mockup-body">
        <div class="mk-kpis">
          <div class="mk-kpi"><strong>6</strong><span>Gereksinim</span></div>
          <div class="mk-kpi mk-kpi-warn"><strong>3</strong><span>Belirsizlik</span></div>
          <div class="mk-kpi"><strong>3</strong><span>Hikâye</span></div>
          <div class="mk-kpi"><strong>MD · CSV · JSON</strong><span>Dışa Aktar</span></div>
        </div>
        <div class="mk-tabs">
          <span class="mk-tab active">Gereksinimler</span>
          <span class="mk-tab">Kullanıcı Hikâyeleri</span>
          <span class="mk-tab">Proje Özeti</span>
        </div>
        <div class="mk-row">
          <div class="mk-row-top">
            <span class="mk-code">FR-01</span>
            <span class="mk-pill must">Must</span>
            <span class="mk-title">Çevrimiçi Staj Başvuru Formu</span>
          </div>
          <div class="mk-desc">Öğrenciler başvuru bilgilerini girip kabul belgesini PDF olarak yükleyebilmelidir.</div>
        </div>
        <div class="mk-row">
          <div class="mk-row-top">
            <span class="mk-code">NFR-01</span>
            <span class="mk-pill should">Should</span>
            <span class="mk-title">Yanıt Süresi Hedefi</span>
          </div>
          <div class="mk-warn-box">
            <strong>Belirsizlik uyarısı:</strong> “Çok hızlı” ifadesi özneldir; örneğin 500 ms altı gibi ölçülebilir bir eşik ekleyin.
          </div>
        </div>
      </div>
    </div>

    <div class="usage-steps">
      <div class="u-step">
        <span class="u-num">1</span>
        <div>
          <h3>Metni girin veya örnek seçin</h3>
          <p>Proje fikrinizi yazın ya da tek tıkla hazır paydaş senaryolarından birini yükleyin.</p>
        </div>
      </div>
      <div class="u-step">
        <span class="u-num">2</span>
        <div>
          <h3>Belirsizlikleri filtreleyin</h3>
          <p>Özet kartlardan genel tabloyu görün; tek tıkla yalnızca muğlak ifadeleri süzün.</p>
        </div>
      </div>
      <div class="u-step">
        <span class="u-num">3</span>
        <div>
          <h3>Satır içi düzenleyip kaydedin</h3>
          <p>Önceliği değiştirin, yeni madde ekleyin veya netleşen uyarıyı “çözüldü” olarak kapatın.</p>
        </div>
      </div>
      <div class="u-step">
        <span class="u-num">4</span>
        <div>
          <h3>Dışa aktarın veya geçmişten açın</h3>
          <p>Raporu indirip ekibinizle paylaşın; önceki oturumlarınıza geçmiş panelinden geri dönün.</p>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- SLIDE 6: TASARIM DETAYLARI — VERİ VE İZLENEBİLİRLİK -->
<section class="slide">
  <h2 class="slide-title">Tasarım detayları: Veri yapısı ve izlenebilirlik</h2>
  <p class="slide-lead">
    Üretilen her madde bağımsız metinler değil, birbiriyle izlenebilir ilişkiler kuran dört temel varlık olarak modellenir.
  </p>

  <div class="er-visual">
    <svg viewBox="0 0 1120 230" width="100%" height="225" xmlns="http://www.w3.org/2000/svg">
      <!-- Oturum -->
      <rect x="10" y="34" width="230" height="162" rx="12" fill="#FFFFFF" stroke="#0F766E" stroke-width="1.6"/>
      <text x="28" y="64" fill="#0F766E" font-family="DM Sans, Segoe UI, sans-serif" font-size="13" font-weight="700">Analiz Oturumu</text>
      <line x1="28" y1="76" x2="222" y2="76" stroke="#E4E4E7" stroke-width="1"/>
      <text x="28" y="100" fill="#27272A" font-family="DM Sans, Segoe UI, sans-serif" font-size="12">Proje başlığı ve özeti</text>
      <text x="28" y="122" fill="#27272A" font-family="DM Sans, Segoe UI, sans-serif" font-size="12">Orijinal ham metin</text>
      <text x="28" y="144" fill="#27272A" font-family="DM Sans, Segoe UI, sans-serif" font-size="12">Analiz modu (AI / Demo)</text>
      <text x="28" y="166" fill="#71717A" font-family="DM Sans, Segoe UI, sans-serif" font-size="11.5">Oluşturulma &amp; güncelleme</text>

      <!-- Oturum -> Gereksinim & Hikaye okları -->
      <path d="M240 90 L306 90" stroke="#71717A" stroke-width="1.5" fill="none"/>
      <polygon points="306,86 314,90 306,94" fill="#71717A"/>
      <text x="252" y="80" fill="#71717A" font-family="DM Sans, Segoe UI, sans-serif" font-size="10.5">1 → N</text>

      <!-- Gereksinimler -->
      <rect x="316" y="16" width="246" height="196" rx="12" fill="#FFFFFF" stroke="#D4D4D8" stroke-width="1.4"/>
      <text x="334" y="46" fill="#18181B" font-family="DM Sans, Segoe UI, sans-serif" font-size="13" font-weight="700">Gereksinimler (FR / NFR)</text>
      <line x1="334" y1="58" x2="544" y2="58" stroke="#E4E4E7" stroke-width="1"/>
      <text x="334" y="82" fill="#27272A" font-family="DM Sans, Segoe UI, sans-serif" font-size="12">Benzersiz kod (FR-01, NFR-01)</text>
      <text x="334" y="104" fill="#27272A" font-family="DM Sans, Segoe UI, sans-serif" font-size="12">Tür ve kategori bilgisi</text>
      <text x="334" y="126" fill="#27272A" font-family="DM Sans, Segoe UI, sans-serif" font-size="12">Başlık ve ölçülebilir tanım</text>
      <text x="334" y="148" fill="#27272A" font-family="DM Sans, Segoe UI, sans-serif" font-size="12">MoSCoW öncelik etiketi</text>
      <text x="334" y="170" fill="#B45309" font-family="DM Sans, Segoe UI, sans-serif" font-size="12" font-weight="600">Belirsizlik uyarısı (varsa)</text>

      <!-- Gereksinim -> Hikaye -->
      <path d="M562 114 L628 114" stroke="#0F766E" stroke-width="1.5" stroke-dasharray="4 3" fill="none"/>
      <polygon points="628,110 636,114 628,118" fill="#0F766E"/>
      <text x="572" y="104" fill="#0F766E" font-family="DM Sans, Segoe UI, sans-serif" font-size="10.5" font-weight="600">İzlenebilir</text>

      <!-- Kullanıcı Hikâyeleri -->
      <rect x="638" y="34" width="216" height="162" rx="12" fill="#FFFFFF" stroke="#D4D4D8" stroke-width="1.4"/>
      <text x="656" y="64" fill="#18181B" font-family="DM Sans, Segoe UI, sans-serif" font-size="13" font-weight="700">Kullanıcı Hikâyeleri</text>
      <line x1="656" y1="76" x2="836" y2="76" stroke="#E4E4E7" stroke-width="1"/>
      <text x="656" y="100" fill="#27272A" font-family="DM Sans, Segoe UI, sans-serif" font-size="12">Kod (US-01) ve ilgili FR</text>
      <text x="656" y="122" fill="#27272A" font-family="DM Sans, Segoe UI, sans-serif" font-size="12">Kullanıcı rolü</text>
      <text x="656" y="144" fill="#27272A" font-family="DM Sans, Segoe UI, sans-serif" font-size="12">Gerçekleşecek hedef</text>
      <text x="656" y="166" fill="#27272A" font-family="DM Sans, Segoe UI, sans-serif" font-size="12">Sağlanan iş faydası</text>

      <!-- Hikaye -> Kabul Kriteri -->
      <path d="M854 114 L904 114" stroke="#71717A" stroke-width="1.5" fill="none"/>
      <polygon points="904,110 912,114 904,118" fill="#71717A"/>
      <text x="862" y="104" fill="#71717A" font-family="DM Sans, Segoe UI, sans-serif" font-size="10.5">1 → N</text>

      <!-- Kabul Kriterleri -->
      <rect x="914" y="34" width="196" height="162" rx="12" fill="#FFFFFF" stroke="#D4D4D8" stroke-width="1.4"/>
      <text x="932" y="64" fill="#18181B" font-family="DM Sans, Segoe UI, sans-serif" font-size="13" font-weight="700">Kabul Kriterleri</text>
      <line x1="932" y1="76" x2="1092" y2="76" stroke="#E4E4E7" stroke-width="1"/>
      <text x="932" y="100" fill="#27272A" font-family="DM Sans, Segoe UI, sans-serif" font-size="12">Kriter kodu (AC-01.1)</text>
      <text x="932" y="122" fill="#0F766E" font-family="DM Sans, Segoe UI, sans-serif" font-size="12" font-weight="600">Given — Ön koşul</text>
      <text x="932" y="144" fill="#0F766E" font-family="DM Sans, Segoe UI, sans-serif" font-size="12" font-weight="600">When — Olay</text>
      <text x="932" y="166" fill="#0F766E" font-family="DM Sans, Segoe UI, sans-serif" font-size="12" font-weight="600">Then — Beklenen sonuç</text>
    </svg>
  </div>

  <div class="three-notes">
    <div class="note-col">
      <h4>Bütüncül temizlik</h4>
      <p>Bir analiz oturumu silindiğinde ona bağlı tüm gereksinim, hikâye ve kriterler geride yetim kayıt bırakmadan temizlenir.</p>
    </div>
    <div class="note-col">
      <h4>Veri kaybına karşı koruma</h4>
      <p>Tekil bir gereksinim silindiğinde ona bağlı kullanıcı hikâyeleri silinmez; yalnızca referans bağı güvenli biçimde boşaltılır.</p>
    </div>
    <div class="note-col">
      <h4>Otomatik kod senkronu</h4>
      <p>Arayüzde bir gereksinimin kodu değiştiğinde ilgili tüm kullanıcı hikâyeleri anında yeni koda güncellenir.</p>
    </div>
  </div>
</section>

<!-- SLIDE 7: TASARIM DETAYLARI — İNSAN DENETİMİ VE ÇIKTILAR -->
<section class="slide">
  <h2 class="slide-title">İnsan odaklı deneyim ve taşınabilir çıktılar</h2>
  <p class="slide-lead">
    Yapay zekâ ilk taslağı saniyeler içinde hazırlar; son söz ve kalite onayı her zaman kullanıcıdadır.
  </p>

  <div class="two-cols-clean">
    <div>
      <h3 class="col-heading">Arayüz tasarım kararları</h3>
      <div class="clean-rows">
        <div class="c-row">
          <strong>Kaydedilmemiş değişiklik koruması</strong>
          <p>Kullanıcı düzenleme yaptıktan sonra yanlışlıkla sekmeyi kapatmaya veya başka oturuma geçmeye kalkarsa uyarılır.</p>
        </div>
        <div class="c-row">
          <strong>Dışa aktarma öncesi otomatik kayıt</strong>
          <p>Bekleyen düzenlemeler varken indirme başlatılırsa sistem önce değişiklikleri kaydeder, ardından güncel dosyayı üretir.</p>
        </div>
        <div class="c-row">
          <strong>İki adımlı güvenli silme</strong>
          <p>Geçmiş oturum panelinde tek tıkla yanlışlıkla veri silinmesini önleyen satır içi onay akışı bulunur.</p>
        </div>
      </div>
    </div>

    <div>
      <h3 class="col-heading">Üç hazır dışa aktarma formatı</h3>
      <div class="format-list">
        <div class="format-card">
          <div class="fmt-ext">.MD</div>
          <div>
            <h4>Markdown SRS Dokümanı</h4>
            <p>Başlıklar, düzenli FR/NFR tabloları, belirsizlik özeti ve Given–When–Then maddeleriyle doğrudan dokümantasyona hazır.</p>
          </div>
        </div>
        <div class="format-card">
          <div class="fmt-ext">.CSV</div>
          <div>
            <h4>Excel, Jira ve Trello Tablosu</h4>
            <p>Türkçe karakterler, virgüller ve çok satırlı açıklamalar bozulmadan standart tablo biçiminde aktarılır.</p>
          </div>
        </div>
        <div class="format-card">
          <div class="fmt-ext">.JSON</div>
          <div>
            <h4>Yapılandırılmış Veri Çıktısı</h4>
            <p>Oturumun tüm ilişkisel hiyerarşisini diğer yazılım araçlarına entegre edilmeye uygun biçimde sunar.</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- SLIDE 8: TEKNOLOJİ YIĞINI -->
<section class="slide">
  <h2 class="slide-title">Kullandığımız teknolojiler ve nedenleri</h2>
  <p class="slide-lead">
    Kurulumu kolay, taşınabilir, tip güvenli ve modern bir web yığını tercih edildi.
  </p>

  <div class="tech-table">
    <div class="tech-row">
      <div class="tech-cat">Ön Yüz</div>
      <div class="tech-stack">React 19 · Vite 6 · Tailwind CSS v4</div>
      <div class="tech-why">Bileşen tabanlı düzenleme tablosu, hızlı geliştirme döngüsü ve sade duyarlı arayüz için.</div>
    </div>
    <div class="tech-row">
      <div class="tech-cat">Arka Yüz</div>
      <div class="tech-stack">Python 3.12 · FastAPI · Pydantic v2</div>
      <div class="tech-why">Yüksek performanslı REST API, sıkı veri doğrulama ve otomatik Swagger dokümantasyonu için.</div>
    </div>
    <div class="tech-row">
      <div class="tech-cat">Yapay Zekâ</div>
      <div class="tech-stack">Google Gemini Interactions API</div>
      <div class="tech-why">Şema zorunluluğu (Structured Output) ile tutarlı JSON üretimi ve yoğunlukta otomatik yedek model geçişi için.</div>
    </div>
    <div class="tech-row">
      <div class="tech-cat">Veritabanı</div>
      <div class="tech-stack">SQLite · SQLAlchemy ORM</div>
      <div class="tech-why">Harici sunucu kurulumu gerektirmeyen tek dosyalı, taşınabilir ilişkisel veri kalıcılığı için.</div>
    </div>
    <div class="tech-row">
      <div class="tech-cat">Doğrulama</div>
      <div class="tech-stack">pytest · HTTPX · Git (main / dev)</div>
      <div class="tech-why">İzole otomatik birim/entegrasyon testleri ve düzenli sürüm kontrolü ile güvenli teslim için.</div>
    </div>
  </div>
</section>

<!-- SLIDE 9: DOĞRULAMA VE ÖLÇÜLEN SONUÇLAR -->
<section class="slide">
  <h2 class="slide-title">Ölçülen sonuçlar ve kalite doğrulaması</h2>
  <p class="slide-lead">
    Sistemin yalnızca çalışması değil; hız, hata toleransı ve güvenlik ölçütlerini karşılaması da testlerle kanıtlandı.
  </p>

  <div class="big-metrics">
    <div class="metric-item">
      <div class="metric-num">39 / 39</div>
      <div class="metric-title">Otomatik Test Başarısı</div>
      <p>Tüm birim, API ve uç durum testleri 3,57 saniyede %100 başarıyla geçer.</p>
    </div>
    <div class="metric-item">
      <div class="metric-num">&lt; 500 ms</div>
      <div class="metric-title">Yerel İşlem Hızı</div>
      <p>Oturum listeleme, kaydetme ve dışa aktarma işlemleri yarım saniyenin altındadır.</p>
    </div>
    <div class="metric-item">
      <div class="metric-num">5,3 sn</div>
      <div class="metric-title">Canlı Yapay Zekâ Analizi</div>
      <p>Gerçek Gemini API ile staj senaryosu analizi ve belirsizlik tespiti doğrulandı.</p>
    </div>
    <div class="metric-item">
      <div class="metric-num">%100</div>
      <div class="metric-title">Hedeflenen Kapsam</div>
      <p>Planlanan tüm Must ve Should gereksinimleri eksiksiz olarak tamamlandı.</p>
    </div>
  </div>

  <div class="verify-bar">
    <div><strong>Hata yönetimi:</strong> Kısa girdi, eksik kayıt, zaman aşımı ve API kesintileri uygulama çökmeden yakalanır.</div>
    <div><strong>Gizlilik:</strong> API anahtarı ortam değişkeninde tutulur; sağlık ve hata yanıtlarında kesinlikle sızmaz.</div>
  </div>
</section>

<!-- SLIDE 10: CANLI DEMO VE GELECEK VİZYONU -->
<section class="slide slide-dark slide-closing">
  <div class="closing-top">
    <div class="accent-bar"></div>
    <h2 class="closing-title">Canlı demo ve sonraki adımlar</h2>
  </div>

  <div class="closing-grid">
    <div class="closing-col">
      <h3>Şimdi canlı göstereceğimiz akış</h3>
      <ol class="dark-list">
        <li>Kısa metinle girdi doğrulama korumasını görmek</li>
        <li>Gerçek bir paydaş metnini analiz edip belirsizlikleri incelemek</li>
        <li>Satır içi düzenleyip kaydetmek ve sayfa yenileyerek kalıcılığı göstermek</li>
        <li>Markdown / CSV indirip geçmiş oturum panelini kullanmak</li>
      </ol>
    </div>

    <div class="closing-col">
      <h3>Gelecek sürüm vizyonu (v2.0)</h3>
      <ul class="dark-list">
        <li>PDF, Word ve toplantı ses kayıtlarından doğrudan analiz</li>
        <li>Jira, Trello ve GitHub Issues ile çift yönlü aktarım</li>
        <li>Anlamsal benzerlikle çelişen gereksinimleri otomatik yakalama</li>
        <li>Çok kullanıcılı ekip çalışması ve revizyon geçmişi</li>
      </ul>
    </div>
  </div>

  <div class="closing-bottom">
    <span class="thanks">Teşekkürler — Sorularınızı yanıtlamaktan memnuniyet duyarım.</span>
    <span class="closing-meta">ReqSense · Ecenur Ektaş</span>
  </div>
</section>
"""


def build_presentation_pdf() -> Path:
    html_doc = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <title>ReqSense — Proje Sunumu</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400..700;1,9..40,400&family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;1,6..72,400&display=swap" rel="stylesheet" />
  <style>
    @page {{
      size: 13.333in 7.5in;
      margin: 0;
    }}
    * {{
      box-sizing: border-box;
    }}
    html, body {{
      margin: 0;
      padding: 0;
      font-family: "DM Sans", "Segoe UI", Arial, sans-serif;
      color: #18181B;
      background: #FAF9F6;
      -webkit-font-smoothing: antialiased;
    }}
    .slide {{
      width: 13.333in;
      height: 7.5in;
      padding: 0.72in 0.88in;
      position: relative;
      overflow: hidden;
      page-break-after: always;
      background: #FAF9F6;
      display: flex;
      flex-direction: column;
      justify-content: flex-start;
    }}
    .slide:last-child {{
      page-break-after: auto;
    }}
    .slide-dark {{
      background: #141417;
      color: #F4F4F5;
    }}

    /* Başlıklar */
    .slide-title {{
      font-family: "Newsreader", Georgia, serif;
      font-size: 32pt;
      font-weight: 500;
      line-height: 1.15;
      letter-spacing: -0.02em;
      color: #18181B;
      margin: 0 0 12px 0;
    }}
    .slide-lead {{
      font-size: 13.5pt;
      line-height: 1.5;
      color: #52525B;
      margin: 0 0 34px 0;
      max-width: 82%;
    }}

    /* Slayt 1: Kapak */
    .slide-cover {{
      justify-content: center;
      padding: 0.8in 0.92in;
    }}
    .cover-grid {{
      display: grid;
      grid-template-columns: 1.15fr 0.85fr;
      gap: 48px;
      align-items: center;
      height: 100%;
    }}
    .accent-bar {{
      width: 48px;
      height: 4px;
      background: #14B8A6;
      border-radius: 2px;
      margin-bottom: 24px;
    }}
    .display-title {{
      font-family: "Newsreader", Georgia, serif;
      font-size: 64pt;
      font-weight: 500;
      letter-spacing: -0.03em;
      line-height: 1.04;
      color: #FAF9F6;
      margin: 0 0 22px 0;
    }}
    .cover-lead {{
      font-size: 16pt;
      line-height: 1.55;
      color: #A1A1AA;
      margin: 0 0 42px 0;
      max-width: 540px;
    }}
    .cover-author {{
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 12pt;
      color: #A1A1AA;
      border-top: 1px solid #27272A;
      padding-top: 18px;
      max-width: 480px;
    }}
    .author-name {{
      color: #FAF9F6;
      font-weight: 600;
    }}
    .author-sep {{
      color: #52525B;
    }}
    .cover-art {{
      display: flex;
      justify-content: flex-end;
      align-items: center;
    }}

    /* Slayt 2: Problem kontrastı */
    .split-asymmetric {{
      display: grid;
      grid-template-columns: 1.05fr 0.95fr;
      gap: 48px;
      align-items: start;
      margin-top: 6px;
    }}
    .quote-panel {{
      background: #F2EFE9;
      border-radius: 16px;
      padding: 34px 36px;
      border: 1px solid #E5E0D5;
    }}
    .quote-label {{
      font-size: 10.5pt;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: #71717A;
      margin-bottom: 16px;
    }}
    .quote-text {{
      font-family: "Newsreader", Georgia, serif;
      font-size: 19pt;
      line-height: 1.55;
      color: #18181B;
      margin: 0 0 22px 0;
    }}
    .hl-warn {{
      background: #FEF3C7;
      color: #92400E;
      padding: 1px 6px;
      border-bottom: 2px solid #D97706;
      border-radius: 3px;
    }}
    .quote-caption {{
      font-size: 11.5pt;
      line-height: 1.5;
      color: #52525B;
      margin: 0;
    }}
    .editorial-list {{
      display: flex;
      flex-direction: column;
      gap: 24px;
      padding-top: 6px;
    }}
    .ed-item {{
      border-left: 2.5px solid #0F766E;
      padding-left: 20px;
    }}
    .ed-item h3 {{
      font-size: 14.5pt;
      font-weight: 700;
      color: #18181B;
      margin: 0 0 6px 0;
    }}
    .ed-item p {{
      font-size: 12pt;
      line-height: 1.55;
      color: #52525B;
      margin: 0;
    }}

    /* Slayt 3: 4 Çıktı */
    .output-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 26px 42px;
      margin-top: 8px;
    }}
    .output-block {{
      border-top: 1.5px solid #D4D4D8;
      padding-top: 18px;
    }}
    .output-tag {{
      display: inline-block;
      font-size: 10pt;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.07em;
      margin-bottom: 10px;
    }}
    .tag-teal {{ color: #0F766E; }}
    .tag-amber {{ color: #B45309; }}
    .tag-slate {{ color: #52525B; }}
    .output-block h3 {{
      font-family: "Newsreader", Georgia, serif;
      font-size: 18.5pt;
      font-weight: 500;
      color: #18181B;
      margin: 0 0 8px 0;
    }}
    .output-block p {{
      font-size: 12pt;
      line-height: 1.58;
      color: #52525B;
      margin: 0;
    }}

    /* Slayt 4: Yatay Akış */
    .pipeline {{
      display: grid;
      grid-template-columns: 1fr 24px 1fr 24px 1fr 24px 1fr;
      gap: 10px;
      align-items: stretch;
      margin-top: 8px;
    }}
    .pipe-step {{
      background: #FFFFFF;
      border: 1px solid #E4E4E7;
      border-radius: 14px;
      padding: 24px 20px;
      display: flex;
      flex-direction: column;
    }}
    .pipe-index {{
      font-family: "Newsreader", Georgia, serif;
      font-size: 24pt;
      font-weight: 500;
      color: #0F766E;
      line-height: 1;
      margin-bottom: 14px;
    }}
    .pipe-step h3 {{
      font-size: 13.5pt;
      font-weight: 700;
      color: #18181B;
      margin: 0 0 10px 0;
    }}
    .pipe-step p {{
      font-size: 11.2pt;
      line-height: 1.55;
      color: #52525B;
      margin: 0;
    }}
    .pipe-arrow {{
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 18pt;
      color: #A1A1AA;
    }}
    .quiet-strip {{
      margin-top: 30px;
      padding: 16px 22px;
      background: #F0FDFA;
      border-left: 3.5px solid #0F766E;
      border-radius: 0 10px 10px 0;
      font-size: 11.8pt;
      line-height: 1.5;
      color: #134E4A;
    }}

    /* Slayt 5: Kullanım + Mockup */
    .usage-layout {{
      display: grid;
      grid-template-columns: 1.15fr 0.85fr;
      gap: 42px;
      align-items: center;
    }}
    .mockup-frame {{
      background: #FFFFFF;
      border: 1px solid #D4D4D8;
      border-radius: 14px;
      overflow: hidden;
      box-shadow: 0 10px 28px rgba(24, 24, 27, 0.06);
    }}
    .mockup-bar {{
      background: #F4F4F5;
      border-bottom: 1px solid #E4E4E7;
      padding: 10px 14px;
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 10pt;
      color: #52525B;
    }}
    .dot {{
      width: 9px;
      height: 9px;
      border-radius: 50%;
      background: #D4D4D8;
      display: inline-block;
    }}
    .mockup-url {{
      margin-left: 8px;
      font-weight: 600;
      color: #27272A;
    }}
    .mockup-status {{
      margin-left: auto;
      color: #0F766E;
      font-weight: 700;
      font-size: 9.5pt;
    }}
    .mockup-body {{
      padding: 16px 18px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}
    .mk-kpis {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 8px;
    }}
    .mk-kpi {{
      background: #FAF9F6;
      border: 1px solid #E4E4E7;
      border-radius: 8px;
      padding: 8px 10px;
      display: flex;
      flex-direction: column;
    }}
    .mk-kpi strong {{
      font-size: 12pt;
      color: #18181B;
    }}
    .mk-kpi span {{
      font-size: 8.8pt;
      color: #71717A;
    }}
    .mk-kpi-warn {{
      background: #FFFBEB;
      border-color: #FDE68A;
    }}
    .mk-tabs {{
      display: flex;
      gap: 16px;
      border-bottom: 1px solid #E4E4E7;
      padding-bottom: 6px;
      font-size: 9.8pt;
      color: #71717A;
    }}
    .mk-tab.active {{
      color: #0F766E;
      font-weight: 700;
      border-bottom: 2px solid #0F766E;
      padding-bottom: 6px;
      margin-bottom: -7px;
    }}
    .mk-row {{
      border: 1px solid #E4E4E7;
      border-radius: 8px;
      padding: 10px 12px;
      background: #FFFFFF;
    }}
    .mk-row-top {{
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 5px;
    }}
    .mk-code {{
      font-size: 9pt;
      font-weight: 700;
      background: #F4F4F5;
      padding: 2px 6px;
      border-radius: 4px;
    }}
    .mk-pill {{
      font-size: 8.5pt;
      font-weight: 700;
      padding: 2px 7px;
      border-radius: 4px;
    }}
    .mk-pill.must {{ background: #FEE2E2; color: #991B1B; }}
    .mk-pill.should {{ background: #FEF3C7; color: #92400E; }}
    .mk-title {{
      font-size: 10.5pt;
      font-weight: 700;
      color: #18181B;
    }}
    .mk-desc {{
      font-size: 9.5pt;
      color: #52525B;
      line-height: 1.45;
    }}
    .mk-warn-box {{
      margin-top: 6px;
      background: #FFFBEB;
      border: 1px solid #FDE68A;
      border-radius: 6px;
      padding: 7px 9px;
      font-size: 9pt;
      color: #92400E;
      line-height: 1.4;
    }}
    .usage-steps {{
      display: flex;
      flex-direction: column;
      gap: 20px;
    }}
    .u-step {{
      display: flex;
      gap: 14px;
      align-items: flex-start;
    }}
    .u-num {{
      width: 28px;
      height: 28px;
      border-radius: 50%;
      background: #0F766E;
      color: #FAF9F6;
      font-size: 11pt;
      font-weight: 700;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      margin-top: 2px;
    }}
    .u-step h3 {{
      font-size: 13pt;
      font-weight: 700;
      margin: 0 0 4px 0;
      color: #18181B;
    }}
    .u-step p {{
      font-size: 11.2pt;
      line-height: 1.5;
      color: #52525B;
      margin: 0;
    }}

    /* Slayt 6: Veri ve İzlenebilirlik */
    .er-visual {{
      margin: 2px 0 24px 0;
    }}
    .three-notes {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 32px;
      border-top: 1px solid #D4D4D8;
      padding-top: 22px;
    }}
    .note-col h4 {{
      font-size: 12.5pt;
      font-weight: 700;
      color: #18181B;
      margin: 0 0 6px 0;
    }}
    .note-col p {{
      font-size: 11.2pt;
      line-height: 1.55;
      color: #52525B;
      margin: 0;
    }}

    /* Slayt 7: İnsan Denetimi & Çıktılar */
    .two-cols-clean {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 52px;
      margin-top: 4px;
    }}
    .col-heading {{
      font-size: 11pt;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: #0F766E;
      margin: 0 0 18px 0;
    }}
    .clean-rows {{
      display: flex;
      flex-direction: column;
      gap: 20px;
    }}
    .c-row {{
      border-bottom: 1px solid #E4E4E7;
      padding-bottom: 16px;
    }}
    .c-row:last-child {{
      border-bottom: none;
    }}
    .c-row strong {{
      display: block;
      font-size: 13pt;
      color: #18181B;
      margin-bottom: 5px;
    }}
    .c-row p {{
      font-size: 11.5pt;
      line-height: 1.5;
      color: #52525B;
      margin: 0;
    }}
    .format-list {{
      display: flex;
      flex-direction: column;
      gap: 16px;
    }}
    .format-card {{
      display: flex;
      gap: 16px;
      align-items: flex-start;
      background: #FFFFFF;
      border: 1px solid #E4E4E7;
      border-radius: 12px;
      padding: 16px 18px;
    }}
    .fmt-ext {{
      font-family: Consolas, monospace;
      font-size: 11pt;
      font-weight: 700;
      color: #0F766E;
      background: #F0FDFA;
      border: 1px solid #CCFBF1;
      padding: 6px 10px;
      border-radius: 8px;
      min-width: 64px;
      text-align: center;
      flex-shrink: 0;
    }}
    .format-card h4 {{
      font-size: 12.5pt;
      font-weight: 700;
      color: #18181B;
      margin: 0 0 4px 0;
    }}
    .format-card p {{
      font-size: 11pt;
      line-height: 1.48;
      color: #52525B;
      margin: 0;
    }}

    /* Slayt 8: Teknolojiler */
    .tech-table {{
      display: flex;
      flex-direction: column;
      border-top: 1.5px solid #18181B;
      margin-top: 4px;
    }}
    .tech-row {{
      display: grid;
      grid-template-columns: 150px 330px 1fr;
      gap: 24px;
      align-items: baseline;
      padding: 20px 4px;
      border-bottom: 1px solid #E4E4E7;
    }}
    .tech-cat {{
      font-size: 10.5pt;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: #0F766E;
    }}
    .tech-stack {{
      font-size: 13pt;
      font-weight: 700;
      color: #18181B;
    }}
    .tech-why {{
      font-size: 11.8pt;
      line-height: 1.5;
      color: #52525B;
    }}

    /* Slayt 9: Büyük Metrikler */
    .big-metrics {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 28px;
      margin-top: 14px;
    }}
    .metric-item {{
      border-top: 2px solid #0F766E;
      padding-top: 20px;
    }}
    .metric-num {{
      font-family: "Newsreader", Georgia, serif;
      font-size: 40pt;
      font-weight: 500;
      letter-spacing: -0.02em;
      color: #18181B;
      line-height: 1.05;
      margin-bottom: 10px;
    }}
    .metric-title {{
      font-size: 12.5pt;
      font-weight: 700;
      color: #18181B;
      margin-bottom: 8px;
    }}
    .metric-item p {{
      font-size: 11.2pt;
      line-height: 1.55;
      color: #52525B;
      margin: 0;
    }}
    .verify-bar {{
      margin-top: 46px;
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 32px;
      background: #F2EFE9;
      border-radius: 12px;
      padding: 20px 26px;
      font-size: 11.5pt;
      line-height: 1.55;
      color: #27272A;
    }}

    /* Slayt 10: Kapanış */
    .slide-closing {{
      justify-content: space-between;
      padding: 0.78in 0.92in;
    }}
    .closing-title {{
      font-family: "Newsreader", Georgia, serif;
      font-size: 36pt;
      font-weight: 500;
      color: #FAF9F6;
      margin: 0;
    }}
    .closing-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 56px;
      margin-top: 10px;
    }}
    .closing-col h3 {{
      font-size: 11.5pt;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: #5EEAD4;
      margin: 0 0 18px 0;
    }}
    .dark-list {{
      margin: 0;
      padding-left: 20px;
      font-size: 13pt;
      line-height: 1.75;
      color: #D4D4D8;
    }}
    .dark-list li {{
      margin-bottom: 8px;
    }}
    .closing-bottom {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-top: 1px solid #27272A;
      padding-top: 20px;
    }}
    .thanks {{
      font-family: "Newsreader", Georgia, serif;
      font-size: 17pt;
      color: #FAF9F6;
    }}
    .closing-meta {{
      font-size: 11.5pt;
      color: #A1A1AA;
    }}
  </style>
</head>
<body>
{SLIDES_HTML}
</body>
</html>
"""

    browser_exe = _find_browser()
    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".html",
        encoding="utf-8",
        delete=False,
        dir=str(DOCS_DIR),
    ) as tmp:
        tmp.write(html_doc)
        tmp_html_path = Path(tmp.name)

    try:
        cmd = [
            browser_exe,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            "--virtual-time-budget=8000",
            f"--print-to-pdf={OUTPUT_PDF}",
            tmp_html_path.as_uri(),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if result.returncode != 0 or not OUTPUT_PDF.exists():
            raise RuntimeError(
                f"Sunum PDF oluşturulamadı (kod={result.returncode}): {result.stderr or result.stdout}"
            )
    finally:
        tmp_html_path.unlink(missing_ok=True)

    return OUTPUT_PDF


if __name__ == "__main__":
    pdf_path = build_presentation_pdf()
    print(f"Sunum PDF olusturuldu: {pdf_path} ({pdf_path.stat().st_size} bayt)")
