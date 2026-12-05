"""Canlı sunum B planı için örnek analiz oturumlarını veritabanına yükleyen yardımcı betik."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sqlalchemy.orm import sessionmaker

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.config import settings
from app.database import SessionLocal, create_db_engine, init_db
from app.services.session_service import analyze_and_save, list_sessions

DEMO_SEED_SCENARIOS = [
    {
        "title": "Üniversite Staj Başvuru ve Onay Portalı",
        "raw_input": (
            "Öğrenciler staj başvurularını çevrimiçi doldurabilmeli ve şirket kabul "
            "belgesini PDF olarak yükleyebilmelidir. Bölüm danışmanları başvuruları "
            "onaylayabilmeli veya eksiklik varsa öğrenciye geri bildirim gönderebilmelidir. "
            "Sistem çok hızlı çalışsın, arayüz kullanıcı dostu olsun ve öğrenci verileri "
            "güvenli saklansın. Dönem sonunda staj koordinatörü onaylanan başvuruları "
            "CSV veya Markdown olarak dışa aktarabilmelidir."
        ),
    },
    {
        "title": "Akıllı Kütüphane Oda Rezervasyon Sistemi",
        "raw_input": (
            "Üniversite öğrencileri kampüs kütüphanesindeki bireysel ve grup çalışma "
            "odalarının doluluk durumunu canlı görebilmeli, uygun saat dilimini seçip en "
            "fazla 2 saatlik rezervasyon oluşturabilmelidir. Giriş yaparken öğrenci numarası "
            "doğrulanmalı ve rezervasyon saatinden 15 dakika önce hatırlatma gönderilmelidir. "
            "Mobil cihazlarda da kolay ve modern bir kullanım sunmalı, yoğun sınav "
            "haftalarında hızlı yanıt vermelidir."
        ),
    },
]


def seed_demo_sessions(*, force: bool = False, db_url: str | None = None) -> list[int]:
    """Veritabanı boşsa veya force=True ise örnek demo oturumlarını oluşturur."""
    if db_url:
        target_engine = create_db_engine(db_url)
        session_factory = sessionmaker(autocommit=False, autoflush=False, bind=target_engine)
        init_db(target_engine)
    else:
        target_engine = None
        session_factory = SessionLocal
        init_db()

    created_ids: list[int] = []
    db = session_factory()
    try:
        existing = list_sessions(db)
        if existing and not force:
            print(
                f"Veritabaninda zaten {len(existing)} oturum mevcut; "
                "yeni kayit eklenmedi (eklemek icin --force kullanin)."
            )
            return created_ids

        for item in DEMO_SEED_SCENARIOS:
            session_obj = analyze_and_save(
                db,
                title=item["title"],
                raw_input=item["raw_input"],
                use_demo=True,
            )
            created_ids.append(session_obj.id)
            print(f"Olusturuldu: #{session_obj.id} - {session_obj.title}")
    finally:
        db.close()
        if target_engine is not None:
            target_engine.dispose()

    return created_ids


def main() -> int:
    parser = argparse.ArgumentParser(
        description="ReqSense sunum B plani icin ornek analiz oturumlari yukler."
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Veritabaninda mevcut oturumlar olsa bile ornek oturumlari ekler.",
    )
    parser.add_argument(
        "--db-url",
        default=None,
        help=f"Hedef SQLAlchemy URL (varsayilan: {settings.database_url}).",
    )
    args = parser.parse_args()
    seed_demo_sessions(force=args.force, db_url=args.db_url)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
