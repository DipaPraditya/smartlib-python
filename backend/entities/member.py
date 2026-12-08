from sqlalchemy import Integer, String
from sqlalchemy.dialects.mysql import TINYINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Member(Base):
    """Model ORM untuk tabel `anggota` pada database MySQL."""

    __tablename__ = "anggota"

    id_anggota: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    nomor_anggota: Mapped[str] = mapped_column(
        String(20), unique=True, nullable=False
    )
    nama_anggota: Mapped[str] = mapped_column(
        String(100), nullable=False
    )
    email: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )
    status_keaktifan: Mapped[int] = mapped_column(
        TINYINT(1), nullable=False, default=1
    )

    # Relasi 1-to-Many ke MemberPhone (hapus telepon otomatis jika anggota dihapus)
    phones: Mapped[list["MemberPhone"]] = relationship(
        "MemberPhone",
        back_populates="member",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # Relasi 1-to-Many ke Loan (peminjaman)
    loans: Mapped[list["Loan"]] = relationship(
        "Loan",
        back_populates="member",
        passive_deletes=True,
    )

    def __init__(
        self,
        id_anggota=None,
        nomor_anggota=None,
        nama_anggota=None,
        email=None,
        status_keaktifan=1,
    ):
        kwargs = {
            "nomor_anggota": nomor_anggota,
            "nama_anggota": nama_anggota,
            "email": email,
            "status_keaktifan": int(status_keaktifan)
            if status_keaktifan is not None
            else 1,
        }
        if id_anggota is not None:
            kwargs["id_anggota"] = id_anggota
        super().__init__(**kwargs)
