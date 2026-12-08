from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class BookAuthor(Base):
    """Model ORM untuk tabel `buku_pengarang` (relasi 1-to-Many dengan `buku`)."""

    __tablename__ = "buku_pengarang"

    id_buku: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("buku.id_buku", ondelete="CASCADE"),
        primary_key=True,
    )
    
    pengarang: Mapped[str] = mapped_column(
        String(100),
        primary_key=True,
    )

    book: Mapped["Book"] = relationship(
        "Book",
        back_populates="authors",
    )

    def __init__(self, id_buku=None, pengarang=None):
        super().__init__(id_buku=id_buku, pengarang=pengarang)
