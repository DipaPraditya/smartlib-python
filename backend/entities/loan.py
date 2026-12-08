from datetime import date

from sqlalchemy import CheckConstraint, Date, Enum, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


def _parse_date(value):
    if value is None or isinstance(value, date):
        return value
    return date.fromisoformat(str(value))


class Loan(Base):
    """Model ORM untuk tabel `peminjaman` pada database MySQL."""

    __tablename__ = "peminjaman"
    __table_args__ = (
        CheckConstraint(
            "tanggal_batas_kembali >= tanggal_pinjam",
            name="chk_tgl_pinjam",
        ),
    )

    id_peminjaman: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    id_anggota: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("anggota.id_anggota", ondelete="RESTRICT"),
        nullable=False,
    )
    id_buku: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("buku.id_buku", ondelete="RESTRICT"),
        nullable=False,
    )
    tanggal_pinjam: Mapped[date] = mapped_column(
        Date, nullable=False
    )
    tanggal_batas_kembali: Mapped[date] = mapped_column(
        Date, nullable=False
    )
    status_peminjaman: Mapped[str] = mapped_column(
        Enum("Dipinjam", "Kembali", "Terlambat", name="status_peminjaman_enum"),
        nullable=False,
        default="Dipinjam",
    )

    member: Mapped["Member"] = relationship(
        "Member",
        back_populates="loans",
    )
    book: Mapped["Book"] = relationship(
        "Book",
        back_populates="loans",
    )
    pengembalian: Mapped["Return | None"] = relationship(
        "Return",
        back_populates="loan",
        uselist=False,
        passive_deletes=True,
    )

    def __init__(
        self,
        id_peminjaman=None,
        id_anggota=None,
        id_buku=None,
        tanggal_pinjam=None,
        tanggal_batas_kembali=None,
        status_peminjaman="Dipinjam",
    ):
        kwargs = {
            "id_anggota": id_anggota,
            "id_buku": id_buku,
            "tanggal_pinjam": _parse_date(tanggal_pinjam),
            "tanggal_batas_kembali": _parse_date(tanggal_batas_kembali),
            "status_peminjaman": status_peminjaman or "Dipinjam",
        }
        if id_peminjaman is not None:
            kwargs["id_peminjaman"] = id_peminjaman
        super().__init__(**kwargs)

    def __str__(self):
        return (
            f"Loan(id_peminjaman = {self.id_peminjaman}, id_anggota = {self.id_anggota}, "
            f"id_buku = {self.id_buku}, tanggal_pinjam = {self.tanggal_pinjam}, "
            f"tanggal_batas_kembali = {self.tanggal_batas_kembali}, "
            f"status_peminjaman = {self.status_peminjaman})"
        )
