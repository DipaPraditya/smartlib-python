from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class MemberPhone(Base):
    """Model ORM untuk tabel `anggota_telepon` (relasi 1-to-Many dengan `anggota`)."""

    __tablename__ = "anggota_telepon"

    id_anggota: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("anggota.id_anggota", ondelete="CASCADE"),
        primary_key=True,
    )
    nomor_telepon: Mapped[str] = mapped_column(
        String(25),
        primary_key=True,
    )

    member: Mapped["Member"] = relationship(
        "Member",
        back_populates="phones",
    )

    def __init__(self, id_anggota=None, nomor_telepon=None):
        super().__init__(id_anggota=id_anggota, nomor_telepon=nomor_telepon)
