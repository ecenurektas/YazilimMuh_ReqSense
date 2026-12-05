# 5. Test ve Doğrulama Raporu

Bu bölümde **ReqSense** sisteminin doğrulama stratejisi, otomatik test paketi kapsamı, gereksinim ve kabul kriteri izlenebilirlik sonuçları, performans/canlı API ölçümleri ve hata enjeksiyonu test bulguları sunulmaktadır.

---

## 5.1 Test Stratejisi ve Test Ortamı

ReqSense doğrulama süreci dört katmanlı bir test piramidi üzerine kurulmuştur:

1. **Birim Testleri (Unit Tests):** Pydantic v2 istek/yanıt şemaları, `DEMO_MODE` belirsizlik tespit kuralları ve Markdown/CSV/JSON dışa aktarma dönüştürücüleri harici ağ veya disk bağımlılığı olmadan doğrulanmıştır.
2. **İzole Veritabanı ve Mock-LLM Entegrasyon Testleri:** SQLite `sqlite:///:memory:` (`StaticPool` + `PRAGMA foreign_keys=ON`) ve FastAPI `dependency_overrides` kullanılarak uçtan uca `POST /api/analyze`, `GET/PUT/DELETE /api/sessions` ve `/export` uç noktaları doğrulanmıştır.
3. **NFR, Sınır Değer ve Hata Enjeksiyonu Testleri:** Performans (`<= 500 ms`), disk tabanlı SQLite taşınabilirliği (`lifespan`), `19/20` karakter ve `255/256` karakter sınırları, API anahtarı gizliliği ve `404`/`422`/`502`/`503` hata akışları test edilmiştir.
4. **Ön Yüz Üretim Derlemesi ve Canlı Gemini API Doğrulaması:** `vite build` ile tüm React/Tailwind modüllerinin hatasız derlendiği; ayrıca gerçek Google Gemini API anahtarıyla canlı analiz isteğinin uçtan uca çalıştığı doğrulanmıştır.

| Bileşen | Sürüm / Yapılandırma |
| :--- | :--- |
| **İşletim Sistemi ve Python** | Windows (win32) · Python `3.12.16` |
| **Test Çatısı ve HTTP İstemcisi** | `pytest 9.2.0` · `httpx` (`FastAPI TestClient`) |
| **Backend Çekirdek Kütüphaneleri** | `FastAPI 0.165.0` · `SQLAlchemy 2.1.9` · `Pydantic 2.14.4` · `google-genai 3.6.1` |
| **Ön Yüz Derleme Ortamı** | `React 19.0.0` · `Vite 6.4.6` · `Tailwind CSS v4` |
| **Veritabanı Test İzolasyonu** | Bellek içi SQLite (`sqlite:///:memory:`) ve geçici `tmp_path` SQLite dosyası |

---

## 5.2 Otomatik Test Paketi Dağılımı

Son doğrulama koşusunda (`backend\.venv\Scripts\python.exe -m pytest -v`) **6 test modülündeki 39 testin tamamı (%100)** başarıyla geçmiştir (toplam süre: **`3.57 saniye`**):

| Test Modülü | Test Sayısı | Kapsanan Alanlar | Durum |
| :--- | :---: | :--- | :---: |
| `tests/test_health.py` | 2 | `/api/health` durum kontrolü ve çekirdek bağımlılıkların (`google.genai`, `pydantic`, `sqlalchemy`) içe aktarım kontrolü | **2 / 2 Geçti** |
| `tests/test_models.py` | 4 | 4 tablo ilişkileri, `requirement_id` izlenebilirlik bağı, `ON DELETE CASCADE`, `ON DELETE SET NULL`, `analyze_and_save` demo akışı | **4 / 4 Geçti** |
| `tests/test_nlp_service.py` | 15 | `AnalyzeRequest` doğrulaması, `LLMAnalysisOutput` normalizasyonu, `DEMO_MODE` muğlaklık tespiti, mock Gemini `interactions.create`, `503` model fallback, `401` yetki, zaman aşımı ve `502` geçersiz JSON testleri | **15 / 15 Geçti** |
| `tests/test_export_service.py` | 4 | Türkçe karakterler için ASCII `slugify_filename`, SRS Markdown tablo `\|` kaçışı, RFC 4180 CSV kaçışı (virgül, tırnak, çok satır) ve JSON çıktı bütünlüğü | **4 / 4 Geçti** |
| `tests/test_api_routes.py` | 9 | `POST /api/analyze` (`201`, `422`, `502`, `503`), `use_demo` isteği, `GET/PUT/DELETE /api/sessions`, çoklu oturum sıralama/seçici silme ve CORS `Content-Disposition` başlığıyla `/export` | **9 / 9 Geçti** |
| `tests/test_nfr_and_edge_cases.py` | 5 | `lifespan` disk SQLite tablo kurulumu ve yeniden başlatma kalıcılığı, `19/20` ve `255/256` sınır değerleri, kısmi `PUT` ve boş koleksiyon dışa aktarımı, `< 500 ms` performans eşiği, API anahtarı sızıntı kontrolü | **5 / 5 Geçti** |
| **TOPLAM** | **39** | **Tüm Backend ve Entegrasyon Senaryoları** | **39 / 39 (%100)** |

---

## 5.3 Gereksinim – Kabul Kriteri – Test İzlenebilirlik Matrisi

Bölüm 2'de tanımlanan tüm fonksiyonel (`FR`), kabul kriteri (`AC`) ve fonksiyonel olmayan (`NFR`) maddelerin doğrulama karşılıkları aşağıda listelenmiştir:

| Gereksinim / Kriter | Doğrulanan Davranış | İlgili Test Fonksiyon(ları) | Sonuç |
| :--- | :--- | :--- | :---: |
| **FR-01 / AC-01.1** | Geçerli metinden FR/NFR, User Story ve Kabul Kriteri üretilip SQLite'a kaydedilmesi (`201`) | `test_post_analyze_creates_session_with_mock_llm_and_demo_mode`, `test_create_and_read_session_with_traceability` | **Geçti** |
| **FR-01 / AC-01.2** | Boş veya `< 20` karakter metinde LLM çağrılmadan `422` Türkçe hata dönmesi | `test_post_analyze_validation_error_returns_422_without_calling_nlp`, `test_analyze_request_rejects_short_or_empty_input`, `test_input_boundary_lengths_and_empty_body` | **Geçti** |
| **FR-01 / AC-01.3** | API anahtarı hatası, zaman aşımı, `503`/`502` durumlarında çökmeden JSON hata dönmesi ve yedek model fallback | `test_post_analyze_maps_nlp_errors_to_http_status`, `test_nlp_service_falls_back_on_503_and_rejects_auth_errors`, `test_nlp_service_handles_timeout_and_api_errors` | **Geçti** |
| **FR-02 / AC-02.1–02.2** | Muğlak ifadelerin (`hızlı`, `kullanıcı dostu`, `güvenli`) yakalanması ve geçerli MoSCoW (`Must`/`Should`/`Could`/`Wont`) atanması | `test_demo_mode_detects_ambiguities_and_skips_remote_client`, `test_llm_output_schema_normalizes_and_validates` | **Geçti** |
| **FR-03 / AC-03.1–03.2** | Gereksinim/hikâye/kriter güncelleme, ekleme, silme, kısmi güncelleme ve FK yeniden bağlama | `test_session_list_detail_update_and_delete_lifecycle`, `test_partial_update_rename_and_empty_collections_export` | **Geçti** |
| **FR-04 / AC-04.1–04.2** | Markdown SRS, RFC 4180 CSV ve JSON dışa aktarma, ASCII dosya adı ve CORS görünürlüğü | `test_export_session_endpoints_and_errors`, `test_export_to_markdown_contains_srs_sections_and_escaped_tables`, `test_export_to_csv_preserves_special_characters_rfc4180`, `test_export_to_json_and_build_payload` | **Geçti** |
| **FR-05 / AC-05.1–05.2** | Oturum listeleme, detay yükleme, cascade silme ve silinen/yok ID için `404` kontrolü | `test_multiple_sessions_history_ordering_update_and_selective_delete`, `test_delete_session_cascades_all_child_rows` | **Geçti** |
| **NFR-01** | Yerel listeleme, güncelleme ve dışa aktarma işlemlerinin `<= 500 ms` içinde tamamlanması | `test_local_crud_and_export_meet_500ms_performance_nfr` | **Geçti** |
| **NFR-03** | Structured Output şema uyumluluğu ve geçersiz JSON çıktısında kontrollü `502` dönüşü | `test_nlp_service_calls_interactions_api_with_structured_output`, `test_nlp_service_raises_output_parse_error_on_invalid_json` | **Geçti** |
| **NFR-04** | Tek dosyalı SQLite veritabanının `lifespan` ile otomatik kurulumu ve yeniden başlatma kalıcılığı | `test_lifespan_creates_sqlite_tables_and_persists_across_restarts` | **Geçti** |
| **NFR-05** | `GEMINI_API_KEY` değerinin `/api/health` veya `503` hata gövdelerinde sızdırılmaması | `test_api_key_is_never_exposed_in_health_or_error_responses` | **Geçti** |

---

## 5.4 Performans, Canlı API ve Ön Yüz Doğrulama Sonuçları

- **Pytest Süre Ölçümü (`--durations=10`):** Tüm 39 test toplam **3.57 saniyede** tamamlanmıştır. En yavaş tekil test olan disk tabanlı SQLite yeniden başlatma testi (`test_lifespan_creates_sqlite_tables_and_persists_across_restarts`) yalnızca **0.15 saniye** sürmüştür.
- **Yerel API Yanıt Süresi (`NFR-01`):** `GET /api/sessions`, `PUT /api/sessions/{id}` ve `GET /api/sessions/{id}/export` (`.md`, `.csv`, `.json`) işlemlerinin her biri `test_local_crud_and_export_meet_500ms_performance_nfr` içinde **0.50 saniye** eşiğinin oldukça altında tamamlanmıştır.
- **Canlı Google Gemini API Doğrulaması:** Örnek staj başvuru ve onay portalı metni ile `NLPService().analyze_text(...)` doğrudan gerçek API anahtarıyla çalıştırılmış; `gemini-3.1-flash-lite` üzerinden **5.30 saniyede** `mode=llm` ile **6 gereksinim**, **2 kullanıcı hikâyesi** ve öznel ifadelere (`çok hızlı`, `kullanıcı dostu`, `güvenli saklansın`) yönelik **3 belirsizlik uyarısı** başarıyla üretilmiştir.
- **Ön Yüz Üretim Derlemesi (`npm.cmd run build`):** Vite `6.4.6` ile **1602 modül** **2.13 saniyede** sıfır hatayla derlenmiştir (`dist/assets/index-*.js` gzip: `86.82 kB`, `dist/assets/index-*.css` gzip: `6.29 kB`).

---

## 5.5 Negatif Test ve Hata Enjeksiyonu Senaryoları

| Enjekte Edilen Senaryo | Beklenen Davranış | Gözlenen Durum / Kod |
| :--- | :--- | :---: |
| Boş veya 19 karakterlik `raw_input` | LLM servisi hiç çağrılmadan Türkçe doğrulama mesajı | `HTTP 422` (`validation_error`) |
| `256` karakterlik `title` veya boş güncelleme başlığı | Pydantic doğrulama hatası | `HTTP 422` (`validation_error`) |
| Geçersiz dışa aktarma formatı (`?format=xml`) | FastAPI Query enum/Literal reddi | `HTTP 422` (`validation_error`) |
| Var olmayan veya silinmiş `session_id` | `SessionNotFoundError` yakalayıcısı | `HTTP 404` (`session_not_found`) |
| Eksik/placeholder API anahtarı veya `401` yetki hatası | Yedek modele geçmeden yapılandırma hatası | `HTTP 503` (`llm_not_configured`) |
| Birincil modelde `503 InternalServerError` | Otomatik olarak yedek modele (`gemini-3.5-flash-lite`) geçiş | `HTTP 200 / 201` (Başarılı kurtarma) |
| Tüm aday modellerde `503` / `httpx.ReadTimeout` / `ConnectError` | Çökmeden Türkçe sağlayıcı hatası (`DEMO_MODE` önerisiyle) | `HTTP 503` (`llm_provider_error`) |
| Boş `output_text`, bozuk JSON veya şemaya uymayan LLM yanıtı | `LLMOutputParseError` yakalayıcısı | `HTTP 502` (`llm_output_invalid`) |
