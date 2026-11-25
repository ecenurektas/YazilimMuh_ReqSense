# 4. Geliştirme Süreci ve Uygulama Detayları

Bu bölümde **ReqSense** projesinin artımlı geliştirme aşamaları, teknoloji seçim gerekçeleri, çekirdek modüllerin gerçek kodlama detayları, geliştirme ve canlı entegrasyon sırasında karşılaşılan teknik sorunlara üretilen mühendislik çözümleri ile Git sürüm kontrol stratejisi belgelenmiştir.

---

## 4.1 Geliştirme Metodolojisi ve Artımlı Aşama Özeti

Proje, 20 günlük takvime uygun biçimde **artımlı ve test güdümlü (incremental & test-verified)** bir yaklaşımla 6 teknik aşamada inşa edilmiştir. Her aşama sonunda ilgili `pytest` ve/veya Vite üretim derlemesi (`vite build`) doğrulaması yapılmadan bir sonraki aşamaya geçilmemiştir:

| Aşama | Kapsam | Üretilen Temel Bileşenler | Doğrulama Çıktısı |
| :--- | :--- | :--- | :--- |
| **Aşama 1** | Planlama, Kurulum, Proje İskeleti | `backend/`, `frontend/`, `docs/01`, `docs/02`, `README.md` | `GET /api/health` (2 test geçti) |
| **Aşama 2** | Veri Modeli ve NLP Çekirdeği | `database.py`, 4 ORM modeli, Pydantic şemaları, `NLPService`, `demo_fallback.py`, `session_service.py` | 20 birim/entegrasyon testi geçti |
| **Aşama 3** | REST API, Dışa Aktarma ve Hata Yönetimi | `analyze.py`, `sessions.py`, `export_service.py` (MD/CSV/JSON), merkezi `404`/`422`/`502`/`503` yöneticileri | 31 test geçti |
| **Aşama 4** | Frontend MVP Arayüzü | `api.js`, `sessionMapper.js`, `RequirementForm`, `MetricsSummary`, `ExportToolbar`, `RequirementsTab`, `UserStoriesTab`, `OverviewTab` | `vite build` başarılı (1600 modül), 31 backend testi |
| **Aşama 5** | Frontend–Backend Entegrasyonu ve Geçmiş Yönetimi | `SessionHistoryDrawer`, `RecentSessionsCard`, istek bazlı `use_demo`, `beforeunload`, çoklu oturum senkronizasyonu | `vite build` başarılı (1602 modül), 33 backend testi |
| **Aşama 6** | QA Testleri, Hata Düzeltme ve `dev -> main` Birleştirme | Gereksinim–hikâye kod senkronizasyonu, `v1.0.0` sürüm güncellemesi, `test_nfr_and_edge_cases.py`, Gemini model fallback | Canlı API doğrulaması (5.30 sn) + 39 `pytest` testi geçti |

---

## 4.2 Teknoloji Yığını ve Mimari Karar Gerekçeleri

1. **Backend — Python 3.12 + FastAPI + Pydantic v2:**
   - Otomatik OpenAPI/Swagger dokümantasyonu (`/docs`), yüksek tip güvenliği ve `RequestValidationError` ile tutarlı girdi doğrulaması sağladığı için tercih edilmiştir.
2. **Yapay Zekâ Katmanı — Google Gemini Interactions API (`google-genai >= 3.6.1`):**
   - Klasik serbest metin yanıtları ayrıştırma (`regex` / manuel `json.loads`) yerine Interactions API'nin `response_format={"type": "text", "mime_type": "application/json", "schema": LLMAnalysisOutput.model_json_schema()}` özelliği kullanılmıştır. Böylece LLM çıktısı üretim anında JSON şemasına zorlanır ve Pydantic ile %100 doğrulanır (`NFR-03`).
   - Canlı API testleri ve ücretsiz katman kota/yoğunluk analizleri sonucunda birincil model **`gemini-3.1-flash-lite`**, yedek model ise **`gemini-3.5-flash-lite`** olarak belirlenmiştir.
3. **Veritabanı — SQLite + SQLAlchemy 2.x:**
   - `NFR-04` kapsamında harici veritabanı kurulumu gerektirmeyen, tek dosyalı (`reqsense.db`) ve platformdan bağımsız çalışabilen bir ilişkisel veritabanı sunar. Testlerde `sqlite:///:memory:` + `StaticPool` ile milisaniyeler içinde izole test ortamı kurulabilmektedir.
4. **Ön Yüz — React 19 + Vite 6 + Tailwind CSS v4 + Lucide Icons:**
   - Bileşen tabanlı yapı sayesinde karmaşık satır içi düzenleme ve sekmeli görünüm modüler hale getirilmiş; Vite proxy (`/api -> http://127.0.0.1:8000`) ile geliştirme ortamında sorunsuz entegrasyon sağlanmıştır.

---

## 4.3 Çekirdek Modüllerin Gerçekleştirim Detayları

### 4.3.1 İlişkisel Kalıcılık ve Atomik Oturum Güncelleme (`session_service.py`)

`update_analysis_session` fonksiyonu tek bir veritabanı işlemi içinde hem güncellemeyi, hem yeni satır eklemeyi, hem de silinen satırların `delete-orphan` ile temizlenmesini yönetir:

1. İlk olarak mevcut `user_stories` kayıtlarının `requirement_id` referansları geçici olarak `None` yapılır ve `db.flush()` çalıştırılır. Bu adım, bir gereksinim silinirken SQLite `PRAGMA foreign_keys=ON` altında erken yabancı anahtar çakışması oluşmasını engeller.
2. Gelen `requirements` listesinde `id` değeri mevcut olan satırlar yerinde güncellenir, `id` içermeyenler yeni `Requirement` nesnesi olarak eklenir; listeden çıkarılanlar `session_obj.requirements = updated_requirements` atamasıyla otomatik silinir.
3. `db.flush()` sonrası oluşan güncel `code -> id` eşleme tablosu üzerinden `user_stories` (ve alt `acceptance_criteria`) koleksiyonları aynı stratejiyle güncellenir ve `requirement_id` izlenebilirlik bağları yeniden kurulur.
4. `list_sessions` ve `get_session_by_id` sorgularında `selectinload` kullanılarak N+1 sorgu problemi önlenir.

### 4.3.2 NLP Çekirdeği, Model Fallback ve Demo Yedeği (`nlp_service.py`, `demo_fallback.py`)

- **ISO/IEC/IEEE 29148 Yönergesi (`SYSTEM_PROMPT`):** Modeli Türkçe çıktı üretmeye, gereksinimleri `FR-xx` / `NFR-xx` olarak kodlamaya, her maddeye tek bir MoSCoW etiketi (`Must`, `Should`, `Could`, `Wont`) atamaya, ölçülebilir olmayan ifadeler için `ambiguity_warning` açıklaması yazmaya ve her hikâyeye *Given-When-Then* kabul kriteri eklemeye yönlendirir.
- **Otomatik Model Fallback Zinciri:** `Settings.candidate_gemini_models` özelliği `gemini_model` ve `gemini_fallback_models` listesinden sıralı aday listesi oluşturur. Birincil model yoğunluk (`503`), kota (`429`) veya zaman aşımı (`timeout`) verirse `NLPService` otomatik olarak sıradaki yedek modeli dener; ancak `401`/`403` kimlik doğrulama hatalarında vakit kaybetmeden `LLMConfigurationError` fırlatır.
- **Çevrimdışı Demo Motoru (`demo_fallback.py`):** `DEMO_MODE=true` ayarlandığında veya arayüzden `use_demo=true` gönderildiğinde `detect_ambiguities` fonksiyonu metindeki öznel ifadeleri (*"hızlı"*, *"kullanıcı dostu"*, *"güvenli"*, *"modern"*, *"kolay"*, *"gerektiğinde"* vb.) tarar ve şemaya %100 uyumlu 4 FR, 2 NFR ve 3 User Story döndürür.

### 4.3.3 Çoklu Format Dışa Aktarma Motoru (`export_service.py`)

- **Markdown (`.md`):** Proje özeti, FR/NFR tabloları (hücre içi `|` karakteri `\|` ile kaçışlı ve satır sonları temizlenmiş), belirsizlik uyarı listesi ve *Given-When-Then* kullanıcı hikâyelerini SRS taslağı biçiminde üretir.
- **CSV (`.csv`):** Python standart `csv.writer` (`lineterminator="\r\n"`) ile virgül, çift tırnak ve çok satırlı açıklamaları RFC 4180 kurallarına uygun kaçışlayarak Excel/Jira/Trello uyumlu UTF-8 dosya üretir.
- **JSON (`.json`):** `AnalysisSessionDetail.model_validate(session).model_dump(mode="json")` çıktısını `ensure_ascii=False, indent=2` biçiminde sunar.

### 4.3.4 Ön Yüz Durum Yönetimi ve İzlenebilirlik (`sessionMapper.js`, `App.jsx`)

- **Filtreli Tablo Düzenleme Güvenliği (`_clientKey`):** Gereksinimler sekmesinde `FR`/`NFR`/`Belirsiz` veya MoSCoW filtresi aktifken satır indeksleri değişebileceğinden her kayda istemci tarafında benzersiz `_clientKey` atanır. Güncelleme/silme işlemleri `_clientKey` üzerinden yapılır ve API'ye gönderilmeden önce `serializeSessionForUpdate` ile temizlenir.
- **Gereksinim–Hikâye Senkronizasyonu (`handleRequirementsChange`):** Kullanıcı gereksinimler sekmesinde `FR-01` kodunu örneğin `FR-10` olarak değiştirdiğinde veya bir gereksinimi sildiğinde, bağlı kullanıcı hikâyelerindeki `related_requirement_code` alanı otomatik olarak güncellenir ya da temizlenir.
- **Veri Kaybı Koruması:** `isSessionDirty` ile kaydedilmemiş değişiklik durumu takip edilir; dışa aktarma tetiklendiğinde bekleyen değişiklikler önce otomatik olarak kaydedilir, sayfa kapatılmaya çalışıldığında `beforeunload` uyarısı gösterilir ve aktif oturum ID'si `sessionStorage` ile sayfa yenilemelerinde korunur.

---

## 4.4 Karşılaşılan Teknik Sorunlar ve Mühendislik Çözümleri

Geliştirme ve canlı entegrasyon testleri sırasında karşılaşılan başlıca teknik sorunlar ve uygulanan çözümler aşağıda özetlenmiştir:

| Sorun | Kök Neden | Uygulanan Mühendislik Çözümü |
| :--- | :--- | :--- |
| **1. Canlı Gemini API `InternalServerError` (503) ve Uzun Bekleme** | `gemini-4-hydrogen` ve bazı modellerde geçici sunucu yoğunluğu (`503`), `google-genai 3.6.1` SDK'sının `google.genai._interactions_errors.InternalServerError` fırlatması ve `RetryConfig`'in 30 sn boyunca aynı yoğun modeli tekrar denemesi | Varsayılan model `gemini-3.1-flash-lite` + yedek `gemini-3.5-flash-lite` olarak güncellendi; `_interactions_errors` istisnaları yakalandı ve birden fazla aday model varken `retry_config.max_retries = 0` yapılarak hızlı model fallback sağlandı. |
| **2. Türkçe Dosya Adlarında `Content-Disposition` Hatası** | Starlette HTTP başlıklarını `latin-1` ile kodladığından Türkçe karakter içeren başlıkların `UnicodeEncodeError` üretmesi ve cross-origin isteklerde tarayıcının dosya adını okuyamaması | `slugify_filename` ile Türkçe karakterler ASCII karşılıklarına çevrildi (`reqsense-{id}-{slug}.{ext}`) ve `CORSMiddleware`'e `expose_headers=["Content-Disposition"]` eklendi. |
| **3. Pydantic v2 `422` Yanıtında Serileştirme Hatası** | Özel `@field_validator` içinde fırlatılan `ValueError` nesnesinin `exc.errors()` içindeki `ctx["error"]` alanında ham Python nesnesi olarak kalması | `validation_exception_handler` içinde `jsonable_encoder(exc.errors())` kullanıldı ve `"Value error, "` öneki temizlenerek net Türkçe `detail` mesajı döndürüldü. |
| **4. SQLite `ON DELETE CASCADE` / `SET NULL` Çalışmaması** | SQLite varsayılan olarak yabancı anahtar kısıtlarını kapalı tutar | `create_db_engine` içinde `@event.listens_for(db_engine, "connect")` ile her bağlantıda `PRAGMA foreign_keys=ON` çalıştırıldı. |
| **5. Pydantic Schema Kısıtlarının Gemini JSON Schema ile Çakışması** | Gemini Structured Output API'sinin string `minLength`/`maxLength` kısıtlarını desteklememesi / yoksayması | `LLM*` şemalarında JSON Schema `min_length` yerine Pydantic `@field_validator` ile uygulama katmanında boşluk ve doğrulama kontrolleri uygulandı. |
| **6. Windows PowerShell `npm` ve `uv` Komut Kısıtları** | Sistem ExecutionPolicy ayarı nedeniyle `npm.ps1` betiğinin engellenmesi ve kök dizinden `pytest.exe` trampoline hatası | Ön yüz komutları `npm.cmd`, backend test ve sunucu komutları ise `backend` dizini içinden `.\.venv\Scripts\python.exe -m ...` biçiminde standardize edildi. |

---

## 4.5 Sürüm Kontrolü, Dal Stratejisi ve Commit Geçmişi

Proje iki ana dal üzerinde yönetilmiştir: kararlı teslim dalı **`main`** ve geliştirme/entegrasyon dalı **`dev`**.

```mermaid
flowchart LR
    C1["d84362c: Aşama 1 İskelet (main & dev)"] --> C2["7b8551b: Veri Modeli & NLP"]
    C2 --> C3["980a666: REST API & Dışa Aktarma"]
    C3 --> C4["24a2795: Frontend MVP & Geçmiş"]
    C4 --> C5["e225478: NFR Testleri & v1.0.0"]
    C5 --> M1["863f8c2: Merge dev -> main"]
    C5 --> C6["b477211: Gemini Model Fallback"]
    C6 --> M2["191b9c5: Merge fix -> main & dev"]
```

| Commit | Dal | Açıklama |
| :--- | :--- | :--- |
| `d84362c` | `dev` / `main` | Aşama 1 kurulum, proje iskeleti ve doküman Bölüm 1–2 taslakları |
| `7b8551b` | `dev` | SQLite/SQLAlchemy veri modeli ve Gemini NLP çekirdeği |
| `980a666` | `dev` | REST API uç noktaları, dışa aktarma motoru ve hata yönetimi |
| `24a2795` | `dev` | React MVP arayüzü, düzenleme tablosu ve geçmiş oturum yönetimi |
| `e225478` | `dev` | NFR, sınır değer ve uç durum testleri; `v1.0.0` hazırlığı |
| `863f8c2` | `main` | Aşama 2–6 MVP geliştirmelerinin `--no-ff` ile `main` dalına birleştirilmesi |
| `b477211` | `dev` | Gemini model fallback zinciri ve Interactions API hata yönetimi düzeltmesi |
| `191b9c5` | `main` / `dev` | Model fallback düzeltmesinin `main` dalına birleştirilmesi |

Güvenlik politikası gereği `backend/.env`, `*.db`, `.venv/` ve `node_modules/` dizinleri [.gitignore](file:///c:/Projects/YazilimMuh/.gitignore) ile sürüm kontrolü dışında tutulmaktadır (`NFR-05`).
