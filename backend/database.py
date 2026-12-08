import os
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import quote_plus

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


def _load_env_file():
    """Membaca file .env secara sederhana jika tersedia tanpa library eksternal."""
    backend_dir = Path(__file__).resolve().parent
    candidate_paths = [
        backend_dir / ".env",
        backend_dir.parent / ".env",
    ]

    for env_path in candidate_paths:
        if not env_path.is_file():
            continue

        with env_path.open("r", encoding="utf-8") as file:
            for raw_line in file:
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue

                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip().strip('"').strip("'")
                os.environ.setdefault(key, value)
        break


_load_env_file()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "smartlib")

# Encode password agar karakter khusus (seperti @, :, /) aman di URL koneksi
_encoded_password = quote_plus(DB_PASSWORD)
DATABASE_URL = (
    f"mysql+pymysql://{DB_USER}:{_encoded_password}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
)

engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
    pool_recycle=3600,
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Base class untuk seluruh model ORM SQLAlchemy."""
    pass


@contextmanager
def get_db_session():
    """Context manager untuk memastikan session selalu ditutup setelah dipakai."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def init_db():
    """Membuat seluruh tabel yang terdaftar pada metadata Base jika belum ada."""
    Base.metadata.create_all(bind=engine)
