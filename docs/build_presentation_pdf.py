"""ReqSense için 12 slaytlık 16:9 PDF proje sunumu oluşturur."""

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
<section class="slide slide-cover">
  <div class="cover-top">
    <span class="pill pill-indigo">Yazılım Mühendisliği Dönem Projesi</span>
    <span class="pill pill-slate">v1.0.0 · Aralık 2026</span>
  </div>
  <div class="cover-main">
    <h1>ReqSense</h1>
    <p class="subtitle">
      Yapay Zekâ Destekli Yazılım Gereksinim Analizi,<br />
      Belirsizlik Denetimi ve Agile Çıktı Üretim Sistemi
    </p>
    <div class="cover-tags">
      <span>FR / NFR Ayrıştırma</span>
      <span>Belirsizlik Tespiti</span>
      <span>MoSCoW Önceliklendirme</span>
      <span>Given–When–Then</span>
      <span>MD · CSV · JSON</span>
    </div>
  </div>
  <div class="cover-footer">
    <div><strong>Hazırlayan:</strong> Ecenur Ektaş</div>
    <div><strong>Kurum:</strong> Kastamonu Üniversitesi</div>
    <div><strong>Teknolojiler:</strong> FastAPI · Gemini API · SQLite · React 19</div>
  </div>
</section>

<!-- SLIDE 2: PROBLEM TANIMI -->
<section class="slide">
  <div class="slide-header">
    <span class="kicker">Bölüm 1 · Problem Tanımı</span>
    <h2>Gereksinim Mühendisliğinde Temel Sorunlar</h2>
  </div>
  <div class="grid-2">
    <div class="card card-accent-rose">
      <h3>1. Yüksek Zaman ve İş Gücü Maliyeti</h3>
      <p>Mülakat notları, e-postalar ve proje fikirlerinden manuel olarak FR/NFR, User Story ve kabul kriteri çıkarmak saatler alır.</p>
    </div>
    <div class="card card-accent-amber">
      <h3>2. Doğal Dildeki Belirsizlik Riski</h3>
      <p><em>"Sistem hızlı olsun"</em>, <em>"arayüz kullanıcı dostu görünsün"</em>, <em>"veriler güvenli saklansın"</em> gibi ölçülemez ifadeler yorum farkına yol açar.</p>
    </div>
    <div class="card card-accent-sky">
      <h3>3. Eksik Öncelik ve Kabul Kriteri</h3>
      <p>Başlangıç dokümanlarında MoSCoW önceliği ve test edilebilir <strong>Given–When–Then</strong> ölçütleri bulunmadığında kapsam kayması oluşur.</p>
    </div>
    <div class="card card-accent-indigo">
      <h3>4. Geç Hata Tespit Maliyeti</h3>
      <p>ISO/IEC/IEEE 29148 standartlarına göre gereksinim aşamasında fark edilmeyen eksiklikler kodlama ve testte katlanarak büyür.</p>
    </div>
  </div>
  <div class="slide-footer"><span>ReqSense · Yazılım Mühendisliği Sunumu</span><span>2 / 12</span></div>
</section>

<!-- SLIDE 3: ÇÖZÜM VE 3 ADIMLI İŞ AKIŞI -->
<section class="slide">
  <div class="slide-header">
    <span class="kicker">Bölüm 1 · Çözüm Yaklaşımı</span>
    <h2>ReqSense ile 3 Adımda Standart SRS Çıktısı</h2>
  </div>
  <div class="grid-3">
    <div class="step-card">
      <div class="step-num">1</div>
      <h3>Doğal Dil Girdisi</h3>
      <p>Proje fikri veya mülakat notu serbest metin olarak girilir (min. 20 karakter doğrulaması + hazır senaryolar).</p>
    </div>
    <div class="step-card">
      <div class="step-num">2</div>
      <h3>Yapay Zekâ Analizi</h3>
      <p>Gemini Structured Output ile deterministik FR/NFR, MoSCoW, belirsizlik uyarısı, User Story ve BDD kriterleri üretilir.</p>
    </div>
    <div class="step-card">
      <div class="step-num">3</div>
      <h3>Düzenle &amp; Dışa Aktar</h3>
      <p>İnsan denetimiyle satır içi düzenleme yapılır, SQLite'a kaydedilir ve <code>.md</code>, <code>.csv</code> veya <code>.json</code> olarak indirilir.</p>
    </div>
  </div>
  <div class="callout">
    <strong>Temel İlke:</strong> Yapay zekâ nihai karar verici değil; iş analistini hızlandıran, belirsizlikleri işaretleyen şeffaf bir taslak yardımcısıdır.
  </div>
  <div class="slide-footer"><span>ReqSense · Yazılım Mühendisliği Sunumu</span><span>3 / 12</span></div>
</section>

<!-- SLIDE 4: HEDEF KULLANICILAR VE MOSCOW KAPSAM -->
<section class="slide">
  <div class="slide-header">
    <span class="kicker">Bölüm 2 · Gereksinimler ve Kapsam</span>
    <h2>Hedef Kullanıcılar ve MoSCoW Kapsam Başarısı</h2>
  </div>
  <div class="grid-2-wide">
    <div class="card">
      <h3>Hedef Kullanıcı Grupları</h3>
      <ul class="clean-list">
        <li><strong>İş Analistleri:</strong> Görüşme notlarından hızlı ilk SRS taslağı çıkarma ve muğlak ifadeleri yakalama.</li>
        <li><strong>Proje Yöneticileri / PO:</strong> MoSCoW önceliklendirme ve Jira/Trello uyumlu CSV çıktısı alma.</li>
        <li><strong>Geliştirici &amp; Testçiler:</strong> Netleşmiş gereksinimlere ve doğrudan test edilebilir Given–When–Then ölçütlerine erişim.</li>
        <li><strong>Yazılım Mühendisliği Öğrencileri:</strong> Standart gereksinim dokümantasyonu ve izlenebilirlik pratiği.</li>
      </ul>
    </div>
    <div class="card">
      <h3>MoSCoW Kapsam Gerçekleşmesi</h3>
      <table class="mini-table">
        <thead><tr><th>Kod</th><th>Modül</th><th>Öncelik</th><th>Durum</th></tr></thead>
        <tbody>
          <tr><td>FR-01</td><td>Doğal Dil Analizi &amp; 422 Doğrulama</td><td><span class="badge b-must">Must</span></td><td>Tamamlandı</td></tr>
          <tr><td>FR-02</td><td>Belirsizlik Uyarısı &amp; MoSCoW</td><td><span class="badge b-must">Must</span></td><td>Tamamlandı</td></tr>
          <tr><td>FR-03</td><td>Satır İçi Düzenleme &amp; DB Kaydı</td><td><span class="badge b-must">Must</span></td><td>Tamamlandı</td></tr>
          <tr><td>FR-04</td><td>Markdown &amp; CSV Dışa Aktarma</td><td><span class="badge b-must">Must</span></td><td>Tamamlandı</td></tr>
          <tr><td>FR-04b / 05</td><td>JSON Export &amp; Geçmiş Oturumlar</td><td><span class="badge b-should">Should</span></td><td>Tamamlandı</td></tr>
          <tr><td>NFR-01..05</td><td>Performans, Hata Toleransı, Gizlilik</td><td><span class="badge b-must">Must</span></td><td>Tamamlandı</td></tr>
        </tbody>
      </table>
    </div>
  </div>
  <div class="slide-footer"><span>ReqSense · Yazılım Mühendisliği Sunumu</span><span>4 / 12</span></div>
</section>

<!-- SLIDE 5: 4 KATMANLI MİMARİ VE TEKNOLOJİ YIĞINI -->
<section class="slide">
  <div class="slide-header">
    <span class="kicker">Bölüm 3 · Sistem Tasarımı</span>
    <h2>4 Katmanlı Mimari ve Teknoloji Yığını</h2>
  </div>
  <div class="arch-stack">
    <div class="arch-layer l-ui">
      <div class="arch-title">1. Sunum Katmanı (Frontend)</div>
      <div class="arch-detail">React 19 · Vite 6 · Tailwind CSS v4 · Lucide Icons · 9 Modüler Bileşen · <code>sessionStorage</code> Kurtarma</div>
    </div>
    <div class="arch-layer l-api">
      <div class="arch-title">2. API &amp; Doğrulama Katmanı</div>
      <div class="arch-detail">Python 3.12 · FastAPI 0.165 · Pydantic v2 · CORS · Merkezi <code>404 / 422 / 502 / 503</code> Hata Yöneticileri</div>
    </div>
    <div class="arch-layer l-svc">
      <div class="arch-title">3. İş Mantığı &amp; Servisler</div>
      <div class="arch-detail"><code>NLPService</code> (Model Fallback) · <code>demo_fallback.py</code> · <code>session_service.py</code> · <code>export_service.py</code></div>
    </div>
    <div class="arch-layer l-data">
      <div class="arch-title">4. Veri Erişim &amp; Harici AI</div>
      <div class="arch-detail">SQLAlchemy 2.1.9 ORM · SQLite (<code>reqsense.db</code>) · Google Gemini Interactions API (<code>google-genai 3.6.1</code>)</div>
    </div>
  </div>
  <div class="slide-footer"><span>ReqSense · Yazılım Mühendisliği Sunumu</span><span>5 / 12</span></div>
</section>

<!-- SLIDE 6: VERİTABANI TASARIMI -->
<section class="slide">
  <div class="slide-header">
    <span class="kicker">Bölüm 3 · Veri Modeli</span>
    <h2>İlişkisel SQLite Veritabanı Tasarımı (4 Tablo)</h2>
  </div>
  <div class="grid-4">
    <div class="db-box">
      <div class="db-head">analysis_sessions</div>
      <ul>
        <li><strong>PK</strong> <code>id</code></li>
        <li><code>title</code>, <code>summary</code></li>
        <li><code>raw_input</code> (Text)</li>
        <li><code>source_mode</code> (llm/demo)</li>
        <li><code>created_at</code>, <code>updated_at</code></li>
      </ul>
    </div>
    <div class="db-box">
      <div class="db-head">requirements</div>
      <ul>
        <li><strong>PK</strong> <code>id</code></li>
        <li><strong>FK</strong> <code>session_id</code> (CASCADE)</li>
        <li><code>code</code> (FR-01 / NFR-01)</li>
        <li><code>req_type</code>, <code>category</code></li>
        <li><code>moscow_priority</code></li>
        <li><code>ambiguity_warning</code></li>
      </ul>
    </div>
    <div class="db-box">
      <div class="db-head">user_stories</div>
      <ul>
        <li><strong>PK</strong> <code>id</code></li>
        <li><strong>FK</strong> <code>session_id</code> (CASCADE)</li>
        <li><strong>FK</strong> <code>requirement_id</code> (SET NULL)</li>
        <li><code>code</code>, <code>related_requirement_code</code></li>
        <li><code>role</code>, <code>goal</code>, <code>benefit</code></li>
      </ul>
    </div>
    <div class="db-box">
      <div class="db-head">acceptance_criteria</div>
      <ul>
        <li><strong>PK</strong> <code>id</code></li>
        <li><strong>FK</strong> <code>user_story_id</code> (CASCADE)</li>
        <li><code>code</code> (AC-01.1)</li>
        <li><code>given_clause</code></li>
        <li><code>when_clause</code></li>
        <li><code>then_clause</code></li>
      </ul>
    </div>
  </div>
  <div class="callout">
    <strong>Veri Bütünlüğü:</strong> Her SQLite bağlantısında <code>PRAGMA foreign_keys=ON</code> çalıştırılır. Oturum silmede tüm alt kayıtlar <code>CASCADE</code> ile temizlenir; tekil gereksinim silindiğinde ise bağlı hikâyeler <code>ON DELETE SET NULL</code> sayesinde korunur.
  </div>
  <div class="slide-footer"><span>ReqSense · Yazılım Mühendisliği Sunumu</span><span>6 / 12</span></div>
</section>

<!-- SLIDE 7: NLP ÇEKİRDEĞİ VE FALLBACK -->
<section class="slide">
  <div class="slide-header">
    <span class="kicker">Bölüm 4 · Yapay Zekâ Çekirdeği</span>
    <h2>Structured Output, Model Fallback ve Demo Güvencesi</h2>
  </div>
  <div class="grid-2">
    <div class="card">
      <h3>Deterministik JSON Schema Zorunluluğu</h3>
      <ul class="clean-list">
        <li>Google Gemini <strong>Interactions API</strong> (<code>client.interactions.create</code>) üzerinde <code>response_format</code> ile doğrudan <code>LLMAnalysisOutput.model_json_schema()</code> zorlanır.</li>
        <li>ISO/IEC/IEEE 29148 odaklı <code>SYSTEM_PROMPT</code>: Türkçe çıktı, FR/NFR kodu, MoSCoW etiketi, muğlaklık uyarısı ve Given–When–Then kuralları.</li>
        <li>Çıktı <code>LLMAnalysisOutput.model_validate_json()</code> ile %100 şema doğrulamasından geçer.</li>
      </ul>
    </div>
    <div class="card">
      <h3>Kesintisiz Çalışma ve Hata Dayanıklılığı</h3>
      <ul class="clean-list">
        <li><strong>Otomatik Model Fallback:</strong> Birincil model <code>gemini-3.1-flash-lite</code> yoğunluk (<code>503</code>) veya kota (<code>429</code>) verirse <code>retry_config.max_retries=0</code> sayesinde anında yedek <code>gemini-3.5-flash-lite</code> modeline geçer.</li>
        <li><strong>401/403 Erken Reddi:</strong> Geçersiz API anahtarı fallback'e düşmeden anında <code>LLMConfigurationError</code> döndürür.</li>
        <li><strong>Çift Katmanlı Demo Modu:</strong> Sunucu <code>DEMO_MODE=true</code> veya arayüzden istek bazlı <code>use_demo=true</code> ile internet olmadan çalışır.</li>
      </ul>
    </div>
  </div>
  <div class="slide-footer"><span>ReqSense · Yazılım Mühendisliği Sunumu</span><span>7 / 12</span></div>
</section>

<!-- SLIDE 8: REST API VE DIŞA AKTARMA -->
<section class="slide">
  <div class="slide-header">
    <span class="kicker">Bölüm 3–4 · Backend Servisleri</span>
    <h2>REST API Sözleşmesi ve Çoklu Format Dışa Aktarma</h2>
  </div>
  <div class="grid-2-wide">
    <div class="card">
      <h3>7 REST API Uç Noktası</h3>
      <table class="mini-table">
        <thead><tr><th>Yöntem &amp; Yol</th><th>İşlev</th><th>Kodlar</th></tr></thead>
        <tbody>
          <tr><td><code>GET /api/health</code></td><td>Sağlık, sürüm &amp; aktif model</td><td>200</td></tr>
          <tr><td><code>POST /api/analyze</code></td><td>NLP analizi &amp; DB kaydı</td><td>201 / 422 / 502 / 503</td></tr>
          <tr><td><code>GET /api/sessions</code></td><td>Özet sayaçlı oturum listesi</td><td>200</td></tr>
          <tr><td><code>GET /api/sessions/{id}</code></td><td>Tam oturum detayı</td><td>200 / 404</td></tr>
          <tr><td><code>PUT /api/sessions/{id}</code></td><td>Atomik upsert güncelleme</td><td>200 / 404 / 422</td></tr>
          <tr><td><code>DELETE /api/sessions/{id}</code></td><td>Cascade oturum silme</td><td>200 / 404</td></tr>
          <tr><td><code>GET /api/sessions/{id}/export</code></td><td><code>?format=md|csv|json</code></td><td>200 / 404 / 422</td></tr>
        </tbody>
      </table>
    </div>
    <div class="card">
      <h3>Dışa Aktarma Mühendislik Detayları</h3>
      <ul class="clean-list">
        <li><strong>Markdown (.md):</strong> SRS taslak başlıkları, tablo içi <code>|</code> kaçışı ve Given–When–Then bölümleri.</li>
        <li><strong>CSV (.csv):</strong> RFC 4180 uyumlu UTF-8 çıktı (virgül, çift tırnak ve çok satırlı açıklamalar korumalı).</li>
        <li><strong>JSON (.json):</strong> Sistem entegrasyonlarına hazır tam hiyerarşik veri.</li>
        <li><strong>Header Güvenliği:</strong> <code>slugify_filename</code> ile Türkçe dosya adları ASCII'ye çevrilir; CORS'ta <code>Content-Disposition</code> başlığı açılır.</li>
      </ul>
    </div>
  </div>
  <div class="slide-footer"><span>ReqSense · Yazılım Mühendisliği Sunumu</span><span>8 / 12</span></div>
</section>

<!-- SLIDE 9: REACT MVP ARAYÜZÜ -->
<section class="slide">
  <div class="slide-header">
    <span class="kicker">Bölüm 4 · Ön Yüz Deneyimi</span>
    <h2>React MVP Arayüzü ve Etkileşimli Düzenleme</h2>
  </div>
  <div class="grid-3">
    <div class="card">
      <h3>Akıllı Giriş Formu</h3>
      <p>Canlı 20 karakter sayacı, tek tıkla 3 örnek senaryo, çevrimdışı demo kutucuğu ve hata durumunda <em>Yeniden Dene / Demo Moduyla Çalıştır</em> aksiyonları.</p>
    </div>
    <div class="card">
      <h3>Sekmeli Düzenleme</h3>
      <p><strong>Gereksinimler</strong> (tür &amp; MoSCoW filtreli, uyarı çözme), <strong>Kullanıcı Hikâyeleri</strong> (canlı önizleme &amp; BDD kriterleri) ve <strong>Proje Özeti</strong> sekmeleri.</p>
    </div>
    <div class="card">
      <h3>Geçmiş &amp; Veri Güvenliği</h3>
      <p>Sağdan açılan arama/filtreli <strong>Geçmiş Çekmecesi</strong>, iki adımlı silme onayı, <code>beforeunload</code> uyarısı ve dışa aktarma öncesi otomatik kaydetme.</p>
    </div>
  </div>
  <div class="callout">
    <strong>İzlenebilirlik Senkronizasyonu:</strong> Arayüzde bir gereksinim kodu (ör. <code>FR-01 → FR-10</code>) değiştirildiğinde veya silindiğinde, bağlı tüm kullanıcı hikâyelerindeki <code>related_requirement_code</code> alanı otomatik olarak güncellenir.
  </div>
  <div class="slide-footer"><span>ReqSense · Yazılım Mühendisliği Sunumu</span><span>9 / 12</span></div>
</section>

<!-- SLIDE 10: TEST VE DOĞRULAMA SONUÇLARI -->
<section class="slide">
  <div class="slide-header">
    <span class="kicker">Bölüm 5 · Kalite Güvencesi</span>
    <h2>Otomatik Testler, Performans ve Canlı API Doğrulaması</h2>
  </div>
  <div class="kpi-row">
    <div class="kpi"><div class="kpi-val">39 / 39</div><div class="kpi-lbl">Pytest Başarı (%100 · 3.57s)</div></div>
    <div class="kpi"><div class="kpi-val">&lt; 500 ms</div><div class="kpi-lbl">Yerel CRUD &amp; Export (NFR-01)</div></div>
    <div class="kpi"><div class="kpi-val">5.30 sn</div><div class="kpi-lbl">Canlı Gemini API Yanıtı</div></div>
    <div class="kpi"><div class="kpi-val">1602</div><div class="kpi-lbl">Vite Modülü (0 Hata · 2.13s)</div></div>
  </div>
  <div class="grid-2">
    <div class="card">
      <h3>6 Test Modülü Kapsamı</h3>
      <ul class="clean-list">
        <li><code>test_health.py</code> (2) &amp; <code>test_models.py</code> (4): ORM, Cascade ve SET NULL</li>
        <li><code>test_nlp_service.py</code> (15): Şema, Demo, Mock LLM, Fallback &amp; Hatalar</li>
        <li><code>test_export_service.py</code> (4) &amp; <code>test_api_routes.py</code> (9): REST &amp; CORS</li>
        <li><code>test_nfr_and_edge_cases.py</code> (5): Sınır değer, 500 ms, gizlilik</li>
      </ul>
    </div>
    <div class="card">
      <h3>Canlı API Test Özeti</h3>
      <p>Örnek staj portalı metni ile gerçek Gemini anahtarı üzerinden <strong>5.30 saniyede</strong> <code>mode=llm</code> yanıtı alındı; <strong>6 gereksinim</strong>, <strong>2 kullanıcı hikâyesi</strong> ve <strong>3 öznel ifade uyarısı</strong> doğrulandı.</p>
    </div>
  </div>
  <div class="slide-footer"><span>ReqSense · Yazılım Mühendisliği Sunumu</span><span>10 / 12</span></div>
</section>

<!-- SLIDE 11: CANLI DEMO AKIŞI -->
<section class="slide">
  <div class="slide-header">
    <span class="kicker">Bölüm 8 · Canlı Demo Provası</span>
    <h2>6 Adımlı Canlı Gösterim Senaryosu</h2>
  </div>
  <div class="grid-2">
    <div class="card card-accent-indigo">
      <h3>Plan A — Canlı Uygulama Akışı</h3>
      <ol class="clean-list">
        <li><strong>Girdi Doğrulama:</strong> Kısa metinle <code>HTTP 422</code> Türkçe uyarısını göster.</li>
        <li><strong>Canlı Analiz:</strong> <em>Üniversite Staj Takip Sistemi</em> senaryosunu analiz et.</li>
        <li><strong>Kalite Denetimi:</strong> Belirsizlik rozetlerini ve MoSCoW dağılımını incele.</li>
        <li><strong>Düzenle &amp; Yenile:</strong> Uyarıyı çöz, kaydet (<code>PUT</code>) ve <code>F5</code> ile kalıcılığı kanıtla.</li>
        <li><strong>Dışa Aktar:</strong> Markdown SRS ve RFC 4180 CSV dosyalarını indir.</li>
        <li><strong>Geçmiş Yönetimi:</strong> Çekmeceden önceki oturuma geç / sil (<code>404</code>).</li>
      </ol>
    </div>
    <div class="card card-accent-amber">
      <h3>Plan B — Çevrimdışı Sunum Güvencesi</h3>
      <ul class="clean-list">
        <li><strong>Anlık Demo Anahtarı:</strong> Arayüzdeki <em>"Çevrimdışı Demo Modunda Analiz Et"</em> kutucuğu veya hata panelindeki <em>"Demo Moduyla Çalıştır"</em> butonu.</li>
        <li><strong>Hazır Tohumlama Betiği:</strong> <code>backend/scripts/seed_demo_sessions.py</code> ile sunum öncesi 2 eksiksiz oturum tek komutta veritabanına yüklenir.</li>
        <li><strong>Güvenlik:</strong> Tüm API anahtarları <code>.env</code> içinde tutulur ve <code>.gitignore</code> ile korunur.</li>
      </ul>
    </div>
  </div>
  <div class="slide-footer"><span>ReqSense · Yazılım Mühendisliği Sunumu</span><span>11 / 12</span></div>
</section>

<!-- SLIDE 12: SONUÇ VE YOL HARİTASI -->
<section class="slide">
  <div class="slide-header">
    <span class="kicker">Bölüm 6 · Sonuç ve Gelecek Çalışmalar</span>
    <h2>Kazanımlar, v2.0 Yol Haritası ve Soru-Cevap</h2>
  </div>
  <div class="grid-2">
    <div class="card">
      <h3>Proje Sonucu (v1.0.0)</h3>
      <ul class="clean-list">
        <li>Tüm <strong>Must</strong> ve <strong>Should</strong> kapsam maddeleri %100 tamamlandı.</li>
        <li>20 günlük yol haritasındaki 9 aşamanın tamamı kod, test ve dokümantasyonlarıyla teslim edildi.</li>
        <li>Modüler mimari sayesinde yeni dışa aktarma formatları ve LLM modelleri kolayca eklenebilir.</li>
      </ul>
    </div>
    <div class="card">
      <h3>v2.0 Gelecek Geliştirme Hedefleri</h3>
      <ul class="clean-list">
        <li><strong>Belge &amp; Ses Girdisi:</strong> <code>.pdf</code>, <code>.docx</code> ve toplantı ses kayıtlarından toplu analiz.</li>
        <li><strong>Çift Yönlü Entegrasyon:</strong> Jira, Trello ve GitHub Issues API'lerine doğrudan aktarım.</li>
        <li><strong>Çelişki Tespiti:</strong> Embedding tabanlı anlamsal tekrar ve çelişki uyarısı.</li>
        <li><strong>Ekip Çalışması:</strong> Çok kullanıcılı RBAC ve revizyon geçmişi (diff).</li>
      </ul>
    </div>
  </div>
  <div class="qa-banner">Teşekkürler — Sorularınızı Yanıtlamaktan Memnuniyet Duyarım</div>
  <div class="slide-footer"><span>ReqSense · Ecenur Ektaş · Kastamonu Üniversitesi</span><span>12 / 12</span></div>
</section>
"""


def build_presentation_pdf() -> Path:
    html_doc = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <title>ReqSense — Proje Sunumu</title>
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
      font-family: "Segoe UI", "Liberation Sans", Arial, sans-serif;
      color: #0f172a;
      background: #ffffff;
    }}
    .slide {{
      width: 13.333in;
      height: 7.5in;
      padding: 0.55in 0.72in 0.65in 0.72in;
      position: relative;
      overflow: hidden;
      page-break-after: always;
      background: #f8fafc;
      display: flex;
      flex-direction: column;
      justify-content: flex-start;
    }}
    .slide:last-child {{
      page-break-after: auto;
    }}
    .slide-cover {{
      background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 58%, #312e81 100%);
      color: #f8fafc;
      justify-content: space-between;
      padding: 0.72in 0.85in;
    }}
    .cover-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}
    .pill {{
      display: inline-block;
      padding: 6px 14px;
      border-radius: 999px;
      font-size: 12pt;
      font-weight: 700;
      letter-spacing: 0.03em;
    }}
    .pill-indigo {{
      background: rgba(99, 102, 241, 0.25);
      color: #c7d2fe;
      border: 1px solid rgba(165, 180, 252, 0.4);
    }}
    .pill-slate {{
      background: rgba(255, 255, 255, 0.12);
      color: #e2e8f0;
    }}
    .cover-main h1 {{
      font-size: 62pt;
      margin: 0 0 14px 0;
      letter-spacing: -0.02em;
      color: #ffffff;
    }}
    .subtitle {{
      font-size: 21pt;
      line-height: 1.4;
      color: #cbd5e1;
      margin: 0 0 26px 0;
    }}
    .cover-tags {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }}
    .cover-tags span {{
      background: rgba(255, 255, 255, 0.1);
      border: 1px solid rgba(255, 255, 255, 0.22);
      color: #e0e7ff;
      padding: 7px 14px;
      border-radius: 8px;
      font-size: 11.5pt;
      font-weight: 600;
    }}
    .cover-footer {{
      display: flex;
      justify-content: space-between;
      border-top: 1px solid rgba(255, 255, 255, 0.2);
      padding-top: 16px;
      font-size: 12pt;
      color: #cbd5e1;
    }}
    .slide-header {{
      border-bottom: 2.5px solid #4f46e5;
      padding-bottom: 10px;
      margin-bottom: 22px;
    }}
    .kicker {{
      display: block;
      font-size: 10.5pt;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: #4f46e5;
      margin-bottom: 4px;
    }}
    .slide-header h2 {{
      margin: 0;
      font-size: 24pt;
      color: #0f172a;
    }}
    .grid-2 {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
      flex: 1;
      align-content: start;
    }}
    .grid-2-wide {{
      display: grid;
      grid-template-columns: 1.15fr 0.85fr;
      gap: 18px;
      flex: 1;
      align-content: start;
    }}
    .grid-3 {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 18px;
      align-content: start;
    }}
    .grid-4 {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 14px;
      align-content: start;
    }}
    .card {{
      background: #ffffff;
      border: 1px solid #cbd5e1;
      border-radius: 12px;
      padding: 18px 20px;
      box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }}
    .card h3 {{
      margin: 0 0 10px 0;
      font-size: 14.5pt;
      color: #1e293b;
    }}
    .card p {{
      margin: 0;
      font-size: 12pt;
      line-height: 1.5;
      color: #334155;
    }}
    .card-accent-rose {{ border-top: 4px solid #e11d48; }}
    .card-accent-amber {{ border-top: 4px solid #d97706; }}
    .card-accent-sky {{ border-top: 4px solid #0284c7; }}
    .card-accent-indigo {{ border-top: 4px solid #4f46e5; }}
    .step-card {{
      background: #ffffff;
      border: 1px solid #cbd5e1;
      border-radius: 12px;
      padding: 20px;
    }}
    .step-num {{
      width: 36px;
      height: 36px;
      border-radius: 10px;
      background: #4f46e5;
      color: #ffffff;
      font-weight: 800;
      font-size: 16pt;
      display: flex;
      align-items: center;
      justify-content: center;
      margin-bottom: 12px;
    }}
    .step-card h3 {{
      margin: 0 0 8px 0;
      font-size: 15pt;
    }}
    .step-card p {{
      margin: 0;
      font-size: 11.8pt;
      line-height: 1.5;
      color: #334155;
    }}
    .callout {{
      margin-top: 18px;
      background: #eef2ff;
      border-left: 5px solid #4f46e5;
      border-radius: 8px;
      padding: 13px 18px;
      font-size: 12pt;
      line-height: 1.45;
      color: #1e1b4b;
    }}
    .clean-list {{
      margin: 0;
      padding-left: 18px;
      font-size: 11.4pt;
      line-height: 1.52;
      color: #334155;
    }}
    .clean-list li {{
      margin-bottom: 7px;
    }}
    .mini-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 10.2pt;
    }}
    .mini-table th, .mini-table td {{
      border: 1px solid #cbd5e1;
      padding: 6px 8px;
      text-align: left;
    }}
    .mini-table th {{
      background: #f1f5f9;
      color: #0f172a;
    }}
    .badge {{
      display: inline-block;
      padding: 2px 7px;
      border-radius: 5px;
      font-size: 9pt;
      font-weight: 700;
    }}
    .b-must {{ background: #ffe4e6; color: #be123c; }}
    .b-should {{ background: #fef3c7; color: #b45309; }}
    .arch-stack {{
      display: flex;
      flex-direction: column;
      gap: 14px;
    }}
    .arch-layer {{
      border-radius: 10px;
      padding: 16px 20px;
      border: 1px solid #cbd5e1;
      background: #ffffff;
    }}
    .l-ui {{ border-left: 8px solid #4f46e5; }}
    .l-api {{ border-left: 8px solid #0284c7; }}
    .l-svc {{ border-left: 8px solid #059669; }}
    .l-data {{ border-left: 8px solid #7c3aed; }}
    .arch-title {{
      font-size: 14pt;
      font-weight: 700;
      color: #0f172a;
      margin-bottom: 4px;
    }}
    .arch-detail {{
      font-size: 11.8pt;
      color: #334155;
    }}
    .db-box {{
      background: #ffffff;
      border: 1px solid #cbd5e1;
      border-radius: 10px;
      overflow: hidden;
    }}
    .db-head {{
      background: #1e293b;
      color: #ffffff;
      font-weight: 700;
      font-size: 11.5pt;
      padding: 9px 12px;
      font-family: Consolas, monospace;
    }}
    .db-box ul {{
      margin: 0;
      padding: 10px 14px 12px 24px;
      font-size: 10.4pt;
      line-height: 1.5;
      color: #334155;
    }}
    .kpi-row {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 16px;
      margin-bottom: 18px;
    }}
    .kpi {{
      background: #ffffff;
      border: 1px solid #cbd5e1;
      border-top: 4px solid #4f46e5;
      border-radius: 10px;
      padding: 14px 16px;
      text-align: center;
    }}
    .kpi-val {{
      font-size: 25pt;
      font-weight: 800;
      color: #312e81;
    }}
    .kpi-lbl {{
      margin-top: 4px;
      font-size: 10.5pt;
      font-weight: 600;
      color: #475569;
    }}
    .qa-banner {{
      margin-top: 18px;
      background: #1e1b4b;
      color: #ffffff;
      text-align: center;
      padding: 14px 20px;
      border-radius: 10px;
      font-size: 14pt;
      font-weight: 700;
    }}
    code {{
      font-family: Consolas, "Courier New", monospace;
      background: #f1f5f9;
      color: #0f172a;
      padding: 1px 5px;
      border-radius: 4px;
      font-size: 92%;
    }}
    .slide-footer {{
      position: absolute;
      left: 0.72in;
      right: 0.72in;
      bottom: 0.24in;
      display: flex;
      justify-content: space-between;
      font-size: 9.5pt;
      color: #64748b;
      border-top: 1px solid #e2e8f0;
      padding-top: 6px;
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
