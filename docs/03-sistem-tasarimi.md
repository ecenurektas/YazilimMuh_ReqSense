# 3. Sistem Tasarımı ve UML Diyagramları

Bu bölümde **ReqSense** uygulamasının katmanlı sistem mimarisi, kullanım senaryoları (Use Case), nesne yönelimli sınıf yapısı, ilişkisel veritabanı (ER) tasarımı, sıralı akış (Sequence) diyagramları, durum makinesi (State Machine), REST API sözleşmesi ve ön yüz bileşen hiyerarşisi sunulmaktadır.

---

## 3.1 Genel Sistem Mimarisi

ReqSense, sorumlulukların ayrılması (*Separation of Concerns*) ilkesine göre **4 katmanlı** bir web mimarisi üzerinde tasarlanmıştır:

1. **Sunum Katmanı (`frontend/`):** React 19, Vite 6 ve Tailwind CSS v4 ile geliştirilen tek sayfa uygulamasıdır (SPA). Geliştirme sırasında `/api` isteklerini Vite proxy üzerinden `127.0.0.1:8000` adresindeki backend sunucusuna iletir.
2. **API ve Doğrulama Katmanı (`backend/app/routers/`, `schemas/`):** FastAPI yönlendiricileri ve Pydantic v2 şemaları üzerinden HTTP isteklerini karşılar, girdi doğrulama (`422`), kayıt bulunamadı (`404`) ve LLM/NLP hata kodlarını (`502`/`503`) standart JSON sözleşmesine dönüştürür.
3. **İş Mantığı ve Servis Katmanı (`backend/app/services/`):** Gemini Interactions API entegrasyonu (`NLPService`), çevrimdışı/istek bazlı demo yedek motoru (`demo_fallback`), oturum kalıcılık/güncelleme servisi (`session_service`) ve çoklu format dışa aktarma motorundan (`export_service`) oluşur.
4. **Veri Erişim ve Harici Yapay Zekâ Katmanı (`backend/app/models/`, `database.py`):** SQLAlchemy 2.x ORM aracılığıyla tek dosyalı SQLite veritabanına (`reqsense.db`) erişir; dış yapay zekâ çağrılarını ise `google-genai` SDK üzerinden Google Gemini Interactions API'ye iletir.

```mermaid
flowchart TB
    subgraph Client["1. Sunum Katmanı (React + Vite + Tailwind CSS)"]
        UI["Bileşenler (Form, Sekmeli Tablo, Geçmiş Çekmecesi)"]
        Mapper["sessionMapper.js (_clientKey & Doğrulama)"]
        ApiClient["api.js (HTTP Fetch & Blob İndirme)"]
        UI --> Mapper
        UI --> ApiClient
    end

    subgraph API["2. API ve Doğrulama Katmanı (FastAPI + Pydantic v2)"]
        Main["main.py (CORS, Lifespan, Merkezi Hata Yönetimi)"]
        AnalyzeRouter["analyze.py (POST /api/analyze)"]
        SessionsRouter["sessions.py (CRUD & /export)"]
        Schemas["schemas/analysis.py (AnalyzeRequest, LLMAnalysisOutput)"]
        Main --> AnalyzeRouter
        Main --> SessionsRouter
        AnalyzeRouter --> Schemas
        SessionsRouter --> Schemas
    end

    subgraph Services["3. İş Mantığı ve Servis Katmanı"]
        NLP["NLPService (Model Fallback & Şema Ayrıştırma)"]
        Demo["demo_fallback.py (Muğlaklık Tespiti & Örnek Analiz)"]
        SessionSvc["session_service.py (Atomik Kayıt & Upsert)"]
        ExportSvc["export_service.py (MD / CSV / JSON Motoru)"]
        NLP --> Demo
    end

    subgraph Data["4. Veri Erişim ve Harici Servis Katmanı"]
        ORM["SQLAlchemy 2.x ORM (4 İlişkisel Model)"]
        SQLite[("SQLite Veritabanı (PRAGMA foreign_keys=ON)")]
        Gemini["Google Gemini Interactions API (gemini-3.1-flash-lite / 3.5-flash-lite)"]
        ORM --> SQLite
    end

    ApiClient -->|"HTTP / JSON (/api/*)"| Main
    AnalyzeRouter --> NLP
    AnalyzeRouter --> SessionSvc
    SessionsRouter --> SessionSvc
    SessionsRouter --> ExportSvc
    SessionSvc --> ORM
    ExportSvc --> ORM
    NLP -->|"Structured Output (JSON Schema)"| Gemini
```

---

## 3.2 Kullanım Senaryosu Diyagramı (UML Use Case)

Sistemin birincil aktörü **Kullanıcı / İş Analisti**'dir. Beş çekirdek fonksiyonel gereksinim (`FR-01`–`FR-05`) ve yardımcı davranışlar arasındaki `include` / `extend` ilişkileri aşağıda modellenmiştir:

```mermaid
flowchart LR
    Actor(["Kullanıcı / İş Analisti"])

    subgraph ReqSense["ReqSense Sistemi"]
        UC01["UC-01: Doğal Dil Metnini Analiz Et"]
        UC02["UC-02: Belirsizlik ve MoSCoW İncele"]
        UC03["UC-03: Çıktıları Etkileşimli Düzenle"]
        UC04["UC-04: Markdown / CSV / JSON Dışa Aktar"]
        UC05["UC-05: Geçmiş Oturumları Yönet"]

        IncVal["Girdi Doğrulama (Min 20 Karakter)"]
        IncSave["Otomatik Kaydetme (Bekleyen Değişiklikler)"]
        ExtDemo["Çevrimdışı Demo Fallback (DEMO_MODE / use_demo)"]
    end

    Actor --> UC01
    Actor --> UC02
    Actor --> UC03
    Actor --> UC04
    Actor --> UC05

    UC01 -.->|"include"| IncVal
    UC01 -.->|"include"| UC02
    ExtDemo -.->|"extend"| UC01
    UC04 -.->|"include"| IncSave
```

### Kullanım Senaryosu – Gereksinim – API Eşleme Tablosu

| Use Case | İlişkili Gereksinim | Kullanıcı Hikâyesi | Backend Uç Noktası |
| :--- | :--- | :--- | :--- |
| **UC-01** | `FR-01` | `US-01` | `POST /api/analyze` |
| **UC-02** | `FR-02` | `US-02` | `POST /api/analyze` (`ambiguity_warning`, `moscow_priority`) |
| **UC-03** | `FR-03` | `US-03` | `PUT /api/sessions/{session_id}` |
| **UC-04** | `FR-04` | `US-04` | `GET /api/sessions/{session_id}/export?format=md\|csv\|json` |
| **UC-05** | `FR-05` | `US-05` | `GET /api/sessions`, `GET /api/sessions/{id}`, `DELETE /api/sessions/{id}` |

---

## 3.3 Sınıf Diyagramı (UML Class Diagram)

Backend katmanındaki SQLAlchemy ORM varlıkları, NLP analiz servisi ve özel istisna hiyerarşisi aşağıdaki sınıf diyagramında gösterilmektedir:

```mermaid
classDiagram
    class AnalysisSession {
        +int id
        +str title
        +str raw_input
        +Optional~str~ summary
        +str source_mode
        +datetime created_at
        +datetime updated_at
        +int requirement_count
        +int user_story_count
        +int ambiguity_count
    }

    class Requirement {
        +int id
        +int session_id
        +str code
        +str req_type
        +Optional~str~ category
        +str title
        +str description
        +str moscow_priority
        +Optional~str~ ambiguity_warning
    }

    class UserStory {
        +int id
        +int session_id
        +Optional~int~ requirement_id
        +str code
        +Optional~str~ related_requirement_code
        +str role
        +str goal
        +str benefit
    }

    class AcceptanceCriterion {
        +int id
        +int user_story_id
        +str code
        +str given_clause
        +str when_clause
        +str then_clause
    }

    class NLPService {
        +Settings settings
        -Any _client
        +analyze_text(raw_input, title, force_demo) tuple
        -_get_client() Any
        -_map_provider_exception(exc) LLMProviderError
    }

    class NLPServiceError {
        +str detail
        +int status_code
        +str error_code
    }
    class LLMConfigurationError
    class LLMProviderError
    class LLMOutputParseError
    class SessionNotFoundError {
        +int session_id
        +int status_code
        +str error_code
        +str detail
    }

    AnalysisSession "1" *-- "0..*" Requirement : contains
    AnalysisSession "1" *-- "0..*" UserStory : contains
    Requirement "0..1" <-- "0..*" UserStory : traces to
    UserStory "1" *-- "0..*" AcceptanceCriterion : has

    NLPService ..> LLMConfigurationError : raises
    NLPService ..> LLMProviderError : raises
    NLPService ..> LLMOutputParseError : raises
    NLPServiceError <|-- LLMConfigurationError
    NLPServiceError <|-- LLMProviderError
    NLPServiceError <|-- LLMOutputParseError
```

---

## 3.4 Veritabanı Tasarımı ve ER Diyagramı

Veritabanı katmanı `backend/app/database.py` üzerinde tanımlanmıştır. Her SQLite bağlantısında `PRAGMA foreign_keys=ON` etkinleştirilerek `ON DELETE CASCADE` ve `ON DELETE SET NULL` kısıtlarının veritabanı seviyesinde zorunlu kılınması sağlanır.

```mermaid
erDiagram
    direction LR
    analysis_sessions ||--o{ requirements : "CASCADE DELETE"
    analysis_sessions ||--o{ user_stories : "CASCADE DELETE"
    requirements |o--o{ user_stories : "SET NULL"
    user_stories ||--o{ acceptance_criteria : "CASCADE DELETE"

    analysis_sessions {
        int id PK
        string title
        text raw_input
        text summary
        string source_mode
        datetime created_at
        datetime updated_at
    }

    requirements {
        int id PK
        int session_id FK
        string code
        string req_type
        string category
        string title
        text description
        string moscow_priority
        text ambiguity_warning
    }

    user_stories {
        int id PK
        int session_id FK
        int requirement_id FK
        string code
        string related_requirement_code
        string role
        text goal
        text benefit
    }

    acceptance_criteria {
        int id PK
        int user_story_id FK
        string code
        text given_clause
        text when_clause
        text then_clause
    }
```

### Tablo ve İlişki Kuralları

| Tablo Adı | Birincil Anahtar | Yabancı Anahtar ve Silme Davranışı | Açıklama |
| :--- | :--- | :--- | :--- |
| `analysis_sessions` | `id` | — | Her analiz işleminin kök oturum kaydını, ham metni ve kaynak modunu (`llm` / `demo`) tutar. |
| `requirements` | `id` | `session_id -> analysis_sessions.id` (`ON DELETE CASCADE`) | Üretilen ve düzenlenen FR/NFR maddelerini, MoSCoW etiketini ve belirsizlik uyarısını saklar. |
| `user_stories` | `id` | `session_id -> analysis_sessions.id` (`ON DELETE CASCADE`), `requirement_id -> requirements.id` (`ON DELETE SET NULL`) | Agile hikâyeleri tutar; bağlı gereksinim silinse bile hikâye kaybı yaşanmaz (`requirement_id = NULL`). |
| `acceptance_criteria` | `id` | `user_story_id -> user_stories.id` (`ON DELETE CASCADE`) | Her hikâyeye ait BDD uyumlu `Given-When-Then` maddelerini saklar. |

---

## 3.5 Sıralı Akış Diyagramları (UML Sequence Diagrams)

### 3.5.1 Doğal Dil Analizi, Model Fallback ve Hata Yönetimi (`POST /api/analyze`)

Kullanıcının girdiği metnin doğrulanması, `use_demo` / `DEMO_MODE` yönlendirmesi, birincil model (`gemini-3.1-flash-lite`) yoğunluk verdiğinde yedek modele (`gemini-3.5-flash-lite`) geçilmesi ve veritabanına kayıt adımları:

```mermaid
sequenceDiagram
    actor User as "Kullanıcı"
    participant UI as "React Arayüzü"
    participant API as "FastAPI (/api/analyze)"
    participant NLP as "NLPService"
    participant Gemini as "Gemini Interactions API"
    participant DB as "SQLite (session_service)"

    User->>UI: Metni girer ve Analiz Et butonuna tıklar
    UI->>API: POST /api/analyze (title, raw_input, use_demo)
    alt Girdi 20 karakterden kısa veya boş
        API-->>UI: HTTP 422 (validation_error)
        UI-->>User: Türkçe doğrulama uyarısı gösterir
    else Girdi geçerli
        API->>NLP: analyze_text(raw_input, title, force_demo)
        alt DEMO_MODE=true veya use_demo=true
            NLP-->>API: generate_demo_analysis() + source_mode="demo"
        else Canlı LLM Modu
            NLP->>Gemini: interactions.create(model="gemini-3.1-flash-lite", schema=LLMAnalysisOutput)
            alt HTTP 503 / 429 / Timeout
                Gemini-->>NLP: InternalServerError / RateLimitError
                NLP->>Gemini: Fallback: interactions.create(model="gemini-3.5-flash-lite")
            end
            alt HTTP 401 / 403 Yetki Hatası
                Gemini-->>NLP: AuthenticationError
                NLP-->>API: raise LLMConfigurationError (503)
            else Başarılı JSON Yanıtı
                Gemini-->>NLP: interaction.output_text (JSON)
                NLP->>NLP: LLMAnalysisOutput.model_validate_json()
                NLP-->>API: LLMAnalysisOutput + source_mode="llm"
            end
        end
        API->>DB: create_analysis_session() (flush + FK eşleme + commit)
        DB-->>API: AnalysisSessionDetail
        API-->>UI: HTTP 201 Created (JSON)
        UI-->>User: Sekmeli düzenleme ekranını açar
    end
```

### 3.5.2 Etkileşimli Düzenleme, Otomatik Kaydetme ve Dışa Aktarma

Ekranda kaydedilmemiş değişiklik varken (`isDirty === true`) dışa aktarma tetiklendiğinde, veri tutarlılığını korumak için önce `PUT /api/sessions/{id}` ile kaydetme, ardından dosya indirme gerçekleştirilir:

```mermaid
sequenceDiagram
    actor User as "Kullanıcı"
    participant UI as "App.jsx & ExportToolbar"
    participant API as "FastAPI (/api/sessions)"
    participant DB as "SQLite"
    participant Exp as "export_service"

    User->>UI: Tabloda düzenleme yapar ve MD/CSV/JSON İndir'e tıklar
    UI->>UI: validateSessionDraft(draftSession)
    alt Kaydedilmemiş değişiklik var (isDirty = true)
        UI->>API: PUT /api/sessions/{id} (SessionUpdateRequest)
        API->>DB: update_analysis_session() (FK sıfırla, upsert, re-link, commit)
        DB-->>API: Güncel AnalysisSessionDetail
        API-->>UI: HTTP 200 OK
    end
    UI->>API: GET /api/sessions/{id}/export?format=md|csv|json
    API->>DB: get_session_or_raise(id)
    DB-->>API: AnalysisSession
    API->>Exp: build_export_payload(session, format)
    Exp-->>API: (bytes, media_type, ascii_filename)
    API-->>UI: HTTP 200 (Content-Disposition: attachment)
    UI-->>User: Tarayıcı üzerinden dosya indirmeyi başlatır
```

---

## 3.6 Durum Diyagramı (UML State Machine)

Ön yüz uygulamasının (`App.jsx`) oturum yaşam döngüsü boyunca geçiş yaptığı durumlar aşağıda modellenmiştir:

```mermaid
stateDiagram-v2
    [*] --> GirisFormu : "İlk yükleme (aktif oturum yok)"
    [*] --> OturumAcikTemiz : "sessionStorage oturumu geri yüklendi"

    GirisFormu --> AnalizEdiliyor : "Analiz Et (len >= 20)"
    AnalizEdiliyor --> OturumAcikTemiz : "HTTP 201 Başarılı"
    AnalizEdiliyor --> HataDurumu : "HTTP 422 / 502 / 503"
    HataDurumu --> AnalizEdiliyor : "Yeniden Dene veya Demo Moduyla Çalıştır"
    HataDurumu --> GirisFormu : "Formu düzenle / Temizle"

    OturumAcikTemiz --> OturumAcikDegisiklikVar : "Gereksinim / Hikâye / Özet düzenlendi"
    OturumAcikDegisiklikVar --> OturumAcikTemiz : "Geri Al"
    OturumAcikDegisiklikVar --> Kaydediliyor : "Değişiklikleri Kaydet veya Dışa Aktar"
    Kaydediliyor --> OturumAcikTemiz : "PUT 200 Başarılı"
    Kaydediliyor --> OturumAcikDegisiklikVar : "Doğrulama / Ağ Hatası"

    OturumAcikTemiz --> DisaAktariliyor : "MD / CSV / JSON İndir"
    DisaAktariliyor --> OturumAcikTemiz : "Dosya indirildi"

    OturumAcikTemiz --> GirisFormu : "Yeni Analiz veya Aktif Oturum Silindi"
    OturumAcikDegisiklikVar --> GirisFormu : "Onaylı Yeni Analiz veya Aktif Oturum Silindi"
```

---

## 3.7 REST API Sözleşmesi ve Hata Yönetimi Tasarımı

| HTTP Yöntemi ve Yol | Açıklama | Başarı Kodu | Olası Hata Kodları |
| :--- | :--- | :--- | :--- |
| `GET /api/health` | Servis sağlık durumu, sürüm, `demo_mode` ve aktif Gemini modeli | `200 OK` | — |
| `POST /api/analyze` | Serbest metni analiz eder (`llm` veya `demo`) ve kalıcı oturum oluşturur | `201 Created` | `422`, `502`, `503` |
| `GET /api/sessions` | Tüm oturumları özet sayaçlarla (`requirement_count`, `user_story_count`, `ambiguity_count`) en yeniden eskiye listeler | `200 OK` | — |
| `GET /api/sessions/{session_id}` | Tek bir oturumun ham girdisini ve tüm alt kayıtlarını döndürür | `200 OK` | `404` |
| `PUT /api/sessions/{session_id}` | Başlık, özet, gereksinim, kullanıcı hikâyesi ve kabul kriterlerini kalıcı olarak günceller | `200 OK` | `404`, `422` |
| `DELETE /api/sessions/{session_id}` | Oturumu ve cascade ile tüm alt kayıtlarını siler | `200 OK` | `404` |
| `GET /api/sessions/{session_id}/export` | `?format=md\|csv\|json` parametresine göre indirilebilir UTF-8 dosya döndürür | `200 OK` | `404`, `422` |

### Merkezi Hata Yanıtı Şeması (`backend/app/main.py`)

Tüm hata durumları uygulama çökmeden aşağıdaki standart JSON yapısında döndürülür:

- **`422` (`validation_error`):** `RequestValidationError` yakalayıcısı ilk doğrulama hatasından `"Value error, "` önekini temizleyerek Türkçe `detail` alanı üretir (`{"detail": "...", "error_code": "validation_error", "errors": [...]}`).
- **`404` (`session_not_found`):** `SessionNotFoundError` yakalayıcısı `{"detail": "#id numaralı analiz oturumu bulunamadı.", "error_code": "session_not_found"}` döndürür.
- **`502` (`llm_output_invalid`):** Boş veya `LLMAnalysisOutput` şemasına uymayan LLM yanıtlarında `LLMOutputParseError` fırlatılır.
- **`503` (`llm_not_configured` / `llm_provider_error`):** Eksik/geçersiz API anahtarı, kota aşımı (`429`), sunucu yoğunluğu (`503`), ağ hatası veya zaman aşımı durumlarında kullanıcıya Türkçe açıklayıcı mesaj ve yeniden deneme imkânı sunulur.

---

## 3.8 Kullanıcı Arayüzü (UI) Bileşen Mimarisi

`NFR-02` gereksinimi doğrultusunda kullanıcının en fazla 3 adımda (*Metin Gir -> Analiz Et -> Düzenle/Dışa Aktar*) işlemini tamamlayabilmesi için ön yüz 9 modüler bileşene bölünmüştür:

```mermaid
flowchart TD
    App["App.jsx (Durum Yönetimi, sessionStorage, beforeunload)"]
    Header["Header.jsx (Sağlık Rozeti, Geçmiş Sayacı, Yeni Analiz)"]
    Form["RequirementForm.jsx (Başlık, Metin, Örnek Senaryolar, use_demo)"]
    Recent["RecentSessionsCard.jsx (Son 4 Oturum Hızlı Erişim)"]
    Toolbar["ExportToolbar.jsx (Kaydet, Geri Al, MD/CSV/JSON İndir)"]
    Metrics["MetricsSummary.jsx (FR/NFR, Belirsizlik, Hikâye, MoSCoW Kartları)"]
    ReqTab["RequirementsTab.jsx (Filtreleme, Satır İçi Düzenleme, Uyarı Çözme)"]
    StoryTab["UserStoriesTab.jsx (Rol-Hedef-Fayda Önizleme, Given-When-Then)"]
    OverviewTab["OverviewTab.jsx (Proje Özeti, Ham Girdi Referansı)"]
    Drawer["SessionHistoryDrawer.jsx (Arama, Oturuma Geçiş, Onaylı Silme)"]

    App --> Header
    App --> Form
    App --> Recent
    App --> Toolbar
    App --> Metrics
    App --> ReqTab
    App --> StoryTab
    App --> OverviewTab
    App --> Drawer
```
