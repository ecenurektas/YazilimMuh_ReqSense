# 8. Sunum Hazırlığı, Canlı Demo Provası ve Teslim Rehberi

Bu rehber, **ReqSense** projesinin **10 dakikalık sunumu**, **adım adım canlı demo provası**, **çevrimdışı B planı**, **olası jüri/hoca soru-cevapları** ve **teslim kontrol listesini** içerir.

---

## 8.1 Sunum Zaman Planı (10 Dakika · 10 Slayt)

Sunum dosyası: [ReqSense-Sunum.pdf](file:///c:/Projects/YazilimMuh/docs/ReqSense-Sunum.pdf) (`16:9` geniş ekran, 10 slayt)

| Slayt | Süre | Başlık | Konuşma Odağı |
| :---: | :---: | :--- | :--- |
| **1** | 0:30 | **Kapak — ReqSense** | Projenin adını ve tek cümlelik değer önerisini tanıtın. |
| **2** | 0:50 | **Neden Böyle Bir Sisteme İhtiyaç Var?** | Muğlak müşteri cümleleri (*"çok hızlı, kullanıcı dostu, güvenli"*), zaman maliyeti ve ISO/IEC/IEEE 29148. |
| **3** | 0:45 | **ReqSense Ne Üretir?** | FR/NFR ayrımı, belirsizlik uyarıları, MoSCoW öncelikleri, kullanıcı hikâyeleri ve Given–When–Then. |
| **4** | 1:00 | **Sistem Arka Planda Nasıl Çalışır?** | Girdi doğrulama → Şablonlu yapay zekâ & yedek model → İlişkisel kayıt → Düzenleme & dışa aktarım + Demo Modu. |
| **5** | 0:50 | **Uygulama Nasıl Kullanılır?** | Arayüz önizlemesi üzerinden 4 sade kullanım adımı. |
| **6** | 0:55 | **Tasarım Detayları: Veri ve İzlenebilirlik** | 4 bağlı varlık, oturum silmede tam temizlik, tekil gereksinimde hikâye koruması ve otomatik kod senkronu. |
| **7** | 0:50 | **İnsan Odaklı Deneyim ve Çıktılar** | Kaydedilmemiş değişiklik koruması, otomatik kayıt ve Markdown / CSV / JSON çıktıları. |
| **8** | 0:50 | **Kullanılan Teknolojiler ve Nedenleri** | React 19, FastAPI, Gemini Interactions API, SQLite/SQLAlchemy ve pytest seçim gerekçeleri. |
| **9** | 0:50 | **Doğrulama ve Ölçülen Sonuçlar** | **39 / 39** test (`3.57s`), `< 500 ms` yerel hız, **5.3 sn** canlı API ve gizlilik doğrulaması. |
| **10** | 2:40 | **Canlı Demo & Gelecek Vizyonu** | Doğrudan uygulamaya geçip 6 adımlı canlı demoyu gösterin ve v2.0 vizyonuyla kapatın. |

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
- [x] 10 slaytlık sunum PDF'i oluşturuldu (`docs/ReqSense-Sunum.pdf`)
- [x] `dev -> main` birleştirmesi tamamlandı
- [ ] Yerel commit'leri GitHub'a gönder: `git push origin main dev`
- [ ] `backend/.env` dosyasının `.gitignore` ile repo dışında kaldığını son kez teyit et
