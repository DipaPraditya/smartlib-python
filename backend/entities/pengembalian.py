from datetime import date
from decimal import Decimal

from sqlalchemy import CheckConstraint, Date, Enum, ForeignKey, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


def _parse_date(value):
    if value is None or isinstance(value, date):
        return value
    return date.fromisoformat(str(value))


class Return(Base):
    """Model ORM untuk tabel `pengembalian` pada database MySQL."""

    __tablename__ = "pengembalian"
    __table_args__ = (
        CheckConstraint("jumlah_hari_terlambat >= 0", name="chk_hari_denda"),
        CheckConstraint("denda_terlambat >= 0", name="chk_denda"),
    )

    id_pengembalian: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    id_peminjaman: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("peminjaman.id_peminjaman", ondelete="RESTRICT"),
        unique=True,
        nullable=False,
    )
    tanggal_kembali_aktual: Mapped[date] = mapped_column(
        Date, nullable=False
    )
    jumlah_hari_terlambat: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0
    )
    denda_terlambat: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False, default=0
    )
    status_pembayaran_denda: Mapped[str] = mapped_column(
        Enum("Lunas", "Belum Lunas", name="status_pembayaran_denda_enum"),
        nullable=False,
        default="Belum Lunas",
    )

    loan: Mapped["Loan"] = relationship(
        "Loan",
        back_populates="pengembalian",
    )

    def __init__(
        self,
        id_pengembalian=None,
        id_peminjaman=None,
        tanggal_kembali_aktual=None,
        jumlah_hari_terlambat=0,
        denda_terlambat=0,
        status_pembayaran_denda="Belum Lunas",
    ):
        kwargs = {
            "id_peminjaman": id_peminjaman,
            "tanggal_kembali_aktual": _parse_date(tanggal_kembali_aktual),
            "jumlah_hari_terlambat": jumlah_hari_terlambat,
            "denda_terlambat": denda_terlambat,
            "status_pembayaran_denda": status_pembayaran_denda or "Belum Lunas",
        }
        if id_pengembalian is not None:
            kwargs["id_pengembalian"] = id_pengembalian
        super().__init__(**kwargs)
