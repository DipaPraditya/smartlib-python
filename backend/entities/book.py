from sqlalchemy import CHAR, CheckConstraint, Integer, String
from sqlalchemy.dialects.mysql import YEAR
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Book(Base):
    """Model ORM untuk tabel `buku` pada database MySQL."""

    __tablename__ = "buku"
    __table_args__ = (
        CheckConstraint(
            "stok_tersedia >= 0 AND stok_tersedia <= jumlah_salinan",
            name="chk_stok",
        ),
    )

    id_buku: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    judul_buku: Mapped[str] = mapped_column(
        String(150), nullable=False
    )
    isbn: Mapped[str] = mapped_column(
        CHAR(13), unique=True, nullable=False
    )
    penerbit: Mapped[str] = mapped_column(
        String(100), nullable=False
    )
    tahun_terbit: Mapped[int | None] = mapped_column(
        YEAR, nullable=True
    )
    jumlah_salinan: Mapped[int] = mapped_column(
        Integer, nullable=False
    )
    stok_tersedia: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    # Relasi 1-to-Many ke BookAuthor (otomatis hapus pengarang jika buku dihapus)
    authors: Mapped[list["BookAuthor"]] = relationship(
        "BookAuthor",
        back_populates="book",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # Relasi 1-to-Many ke Loan (peminjaman)
    loans: Mapped[list["Loan"]] = relationship(
        "Loan",
        back_populates="book",
        passive_deletes=True,
    )

    def __init__(
        self,
        id_buku=None,
        judul_buku=None,
        isbn=None,
        penerbit=None,
        tahun_terbit=None,
        jumlah_salinan=None,
        stok_tersedia=None,
    ):
        kwargs = {
            "judul_buku": judul_buku,
            "isbn": isbn,
            "penerbit": penerbit,
            "tahun_terbit": tahun_terbit,
            "jumlah_salinan": jumlah_salinan,
            "stok_tersedia": stok_tersedia,
        }
        if id_buku is not None:
            kwargs["id_buku"] = id_buku
        super().__init__(**kwargs)

