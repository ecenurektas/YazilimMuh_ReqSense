# 8. Sunum Hazırlığı, Canlı Demo Provası ve Teslim Rehberi

Bu rehber, **ReqSense** projesinin **10 dakikalık sunumu**, **adım adım canlı demo provası**, **çevrimdışı B planı**, **olası jüri/hoca soru-cevapları** ve **teslim kontrol listesini** içerir.

---

## 8.1 Sunum Zaman Planı (10 Dakika · 12 Slayt)

Sunum dosyası: [ReqSense-Sunum.pdf](file:///c:/Projects/YazilimMuh/docs/ReqSense-Sunum.pdf) (`16:9` geniş ekran, 12 slayt)

| Slayt | Süre | Başlık | Konuşma Odağı |
| :---: | :---: | :--- | :--- |
| **1** | 0:30 | **Kapak — ReqSense v1.0.0** | Projenin adını ve tek cümlelik değer önerisini tanıtın. |
| **2** | 0:50 | **Problem Tanımı (ISO/IEC/IEEE 29148)** | Serbest metinlerin manuel analiz maliyeti, *"hızlı olsun / güvenli olsun"* gibi muğlak ifadeler ve eksik kabul kriterleri. |
| **3** | 0:45 | **Çözüm: 3 Adımlı ReqSense Akışı** | *1. Metin Gir → 2. Yapay Zekâ Analizi → 3. Düzenle & Dışa Aktar* akışını özetleyin. |
| **4** | 0:40 | **Hedef Kullanıcılar & MoSCoW Kapsamı** | İş analisti, PM/PO, geliştirici/testçi ve öğrenciler; `Must`/`Should` %100 tamamlandı. |
| **5** | 1:00 | **4 Katmanlı Mimari & Teknoloji Yığını** | React 19 + Vite 6 + Tailwind v4, FastAPI + Pydantic v2, SQLAlchemy + SQLite, Gemini Interactions API. |
| **6** | 0:50 | **İlişkisel Veritabanı Tasarımı (4 Tablo)** | `analysis_sessions`, `requirements`, `user_stories`, `acceptance_criteria`; `PRAGMA foreign_keys=ON`, `CASCADE` ve `SET NULL`. |
| **7** | 1:00 | **NLP Çekirdeği & Model Fallback** | JSON Schema zorunluluğu (`Structured Output`), `gemini-3.1-flash-lite -> gemini-3.5-flash-lite` otomatik geçişi ve `DEMO_MODE`. |
| **8** | 0:45 | **REST API ve Dışa Aktarma Motoru** | 7 uç nokta, `404/422/502/503` hata yönetimi, Markdown SRS, RFC 4180 CSV ve JSON. |
| **9** | 0:45 | **React MVP Arayüzü ve Geçmiş Yönetimi** | Filtreli düzenleme (`_clientKey`), izlenebilirlik senkronizasyonu ve geçmiş oturum çekmecesi. |
| **10** | 0:55 | **Test ve Doğrulama Sonuçları** | **39 / 39 `pytest` (`3.57s`)**, `< 500 ms` yerel CRUD/Export, **5.30s** canlı Gemini API, **1602 modül** Vite derlemesi. |
| **11** | 1:30 | **Canlı Demo Akışı (Plan A & Plan B)** | Doğrudan uygulamaya geçip 6 adımlı canlı gösterimi yapın. |
| **12** | 0:30 | **Sonuç, v2.0 Yol Haritası & Soru-Cevap** | PDF/ses işleme, Jira API ve embedding tabanlı çelişki tespiti vizyonunu paylaşın. |

---

## 8.2 Canlı Demo Provası (Plan A — Canlı Gemini API)

### Ön Hazırlık (Sunumdan 5 Dakika Önce)

1. **1. PowerShell Penceresi — Backend (FastAPI):**
   ```powershell
   cd C:\Projects\YazilimMuh\backend
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```
2. **2. PowerShell Penceresi — Frontend (Vite):**
   ```powershell
   cd C:\Projects\YazilimMuh\frontend
   npm.cmd run dev
   ```
3. Tarayıcıda **`http://localhost:5173`** adresini açın ve sağ üstte yeşil **"Backend Bağlı"** rozetini doğrulayın.

### 6 Adımlı Canlı Demo Senaryosu

1. **Adım 1 — Girdi Doğrulama (`422` İspatı):**
   - Metin kutusuna `"Kısa test"` yazıp **Analiz Et**'e basın.
   - Ekranda *"Gereksinim metni en az 20 karakter olmalıdır."* uyarısının geldiğini ve gereksiz LLM çağrısı yapılmadığını gösterin.
2. **Adım 2 — Örnek Senaryo ile Canlı Analiz (`FR-01`):**
   - **Örnek Senaryolar** bölümünden **"Üniversite Staj Takip Sistemi"** butonuna tıklayın (metinde bilinçli olarak *"çok hızlı çalışsın"*, *"kullanıcı dostu"*, *"güvenli saklansın"* ifadeleri vardır).
   - **Analiz Et** butonuna basın (`POST /api/analyze`).
3. **Adım 3 — Belirsizlik Uyarıları ve MoSCoW (`FR-02`):**
   - Üstteki **Metrik Kartlarını** (FR/NFR, Belirsizlik Uyarısı, Hikâye/Kriter, MoSCoW dağılımı) gösterin.
   - **Gereksinimler** sekmesinde `Belirsiz` filtresine tıklayıp kehribar belirsizlik uyarılarını vurgulayın.
4. **Adım 4 — Satır İçi Düzenleme ve Kalıcılık (`FR-03`):**
   - Bir gereksinimin MoSCoW etiketini değiştirin, belirsizlik uyarısında **"Çözüldü (Kaldır)"** butonuna basın ve **"Değişiklikleri Kaydet"** (`PUT /api/sessions/{id}`) ile kaydedin.
   - Tarayıcıyı **`F5`** ile yenileyip verilerin veritabanından (`sessionStorage` + `GET /api/sessions/{id}`) korunduğunu gösterin.
   - **Kullanıcı Hikâyeleri & Kabul Kriterleri** sekmesinde *Given-When-Then* yapısını ve *Bir [rol] olarak...* canlı önizlemesini gösterin.
5. **Adım 5 — Çoklu Format Dışa Aktarma (`FR-04`):**
   - Araç çubuğundan **Markdown (.md)** ve **CSV (.csv)** butonlarına tıklayarak indirilen dosyaları kısaca açıp gösterin.
6. **Adım 6 — Geçmiş Oturumlar Yönetimi (`FR-05`):**
   - Sağ üstten **Geçmiş Oturumlar** çekmecesini açın, arama/filtrelemeyi gösterin ve gerekirse bir test oturumunu iki adımlı onayla silin.

---

## 8.3 Sunum B Planı (Çevrimdışı / API Kota Kesintisi Durumu)

Sunum salonunda internet kesintisi veya API kota/yoğunluk sorunu yaşanması durumunda kesintisiz devam etmek için iki yerleşik güvence hazırdır:

1. **Arayüzden Anlık Demo Modu:**
   - Giriş formundaki **"Çevrimdışı Demo Modunda Analiz Et"** kutucuğunu işaretleyin *(veya hata kutusundaki **"Demo Moduyla Çalıştır"** butonuna tıklayın)*. Hiçbir harici API çağrısı olmadan aynı veri yapısında analiz üretilir.
2. **Hazır Örnek Oturumları Veritabanına Yükleme (`seed_demo_sessions.py`):**
   - Sunum öncesi `reqsense.db` boşsa aşağıdaki komutla 2 hazır oturum (Staj Portalı ve Kütüphane Oda Rezervasyonu) tek komutta yüklenebilir:
     ```powershell
     cd C:\Projects\YazilimMuh\backend
     .\.venv\Scripts\python.exe scripts\seed_demo_sessions.py
     ```
   - Mevcut kayıtlar varken de eklemek isterseniz `--force` parametresini kullanın.

---

## 8.4 Olası Jüri / Hoca Soruları ve Kısa Yanıtlar (Q&A)

- **Soru 1: Yapay zekânın çıktısını nasıl garanti altına alıyorsunuz? Ya bozuk metin/JSON dönerse?**
  - *Cevap:* Klasik serbest metin yerine Google Gemini Interactions API'nin **Structured Output** (`response_format` + `LLMAnalysisOutput.model_json_schema()`) özelliğini kullanıyoruz. Ardından çıktıyı Pydantic v2 `model_validate_json` ile doğruluyoruz; geçersizse uygulama çökmeden kontrollü `HTTP 502` döndürüyoruz.
- **Soru 2: Gemini sunucuları yoğun olduğunda (`503`) veya kota dolduğunda sistem ne yapıyor?**
  - *Cevap:* `NLPService` içinde `gemini-3.1-flash-lite -> gemini-3.5-flash-lite` otomatik model fallback zinciri var. Tüm modeller erişilemezse `HTTP 503` ile kullanıcıyı bilgilendirir ve arayüzden tek tıkla çevrimdışı **Demo Modu**'na geçiş sunar.
- **Soru 3: Bir gereksinim silindiğinde ona bağlı Kullanıcı Hikâyeleri de siliniyor mu?**
  - *Cevap:* Hayır. Oturum silindiğinde `ON DELETE CASCADE` ile tüm alt tablolar temizlenir; ancak tekil bir gereksinim silindiğinde `user_stories.requirement_id` için `ON DELETE SET NULL` tanımlı olduğu için hikâyeler kaybolmaz, yalnızca bağlantısı boşa çıkar.
- **Soru 4: Türkçe karakterli başlıklar CSV ve dosya indirmede sorun çıkarıyor mu?**
  - *Cevap:* HTTP `Content-Disposition` başlığı `latin-1` beklediği için `slugify_filename` ile dosya adlarını ASCII'ye çeviriyoruz ve CORS'ta `expose_headers=["Content-Disposition"]` açıyoruz. CSV içeriği ise UTF-8 ve RFC 4180 kaçış kurallarıyla üretiliyor.
- **Soru 5: Testleri gerçek LLM API'ye bağımlı mı koştunuz?**
  - *Cevap:* Hayır. 39 `pytest` testinin tamamı izole bellek içi SQLite ve mock Gemini istemcisiyle 3.57 saniyede deterministik çalışır; ayrıca gerçek API anahtarıyla da canlı doğrulama (`5.30 sn`) yapılmıştır.

---

## 8.5 Final Teslim Kontrol Listesi

- [x] Tüm 39 `pytest` testi başarılı (`39 passed`)
- [x] Frontend `vite build` üretim derlemesi hatasız (`1602` modül)
- [x] Canlı Gemini API analizi doğrulandı (`gemini-3.1-flash-lite`)
- [x] Bölüm 1–7 tam proje raporu PDF'i oluşturuldu (`docs/ReqSense-Proje-Raporu.pdf`)
- [x] 12 slaytlık sunum PDF'i oluşturuldu (`docs/ReqSense-Sunum.pdf`)
- [x] `dev -> main` birleştirmesi tamamlandı
- [ ] Yerel commit'leri GitHub'a gönder: `git push origin main dev`
- [ ] `backend/.env` dosyasının `.gitignore` ile repo dışında kaldığını son kez teyit et
