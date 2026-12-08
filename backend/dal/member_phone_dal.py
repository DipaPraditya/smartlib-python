from sqlalchemy import delete, select
from sqlalchemy.exc import SQLAlchemyError

from database import get_db_session
from entities.member_phone import MemberPhone


class memberPhoneDAL:
    """Data Access Layer untuk entitas MemberPhone menggunakan SQLAlchemy ORM."""

    def getByMemberId(self, id_anggota, session=None):
        """Mengambil semua nomor telepon berdasarkan ID anggota."""
        stmt = select(MemberPhone).where(MemberPhone.id_anggota == id_anggota)

        if session is not None:
            return list(session.scalars(stmt).all())

        with get_db_session() as db:
            return list(db.scalars(stmt).all())

    def addPhones(self, id_anggota, daftar_telepon, session=None):
        """Menambahkan daftar nomor telepon untuk anggota."""
        def _apply_add(db):
            for row in daftar_telepon:
                nomor = (
                    row.nomor_telepon
                    if hasattr(row, "nomor_telepon")
                    else str(row)
                )
                db.add(
                    MemberPhone(
                        id_anggota=id_anggota,
                        nomor_telepon=nomor.strip(),
                    )
                )
            db.flush()
            return True

        if session is not None:
            return _apply_add(session)

        try:
            with get_db_session() as db:
                return _apply_add(db)
        except SQLAlchemyError as error:
            print("Gagal menambahkan nomor telepon:", error)
            return False

    def deleteByMemberId(self, id_anggota, session=None):
        """Menghapus semua nomor telepon berdasarkan ID anggota."""
        stmt = delete(MemberPhone).where(MemberPhone.id_anggota == id_anggota)

        if session is not None:
            session.execute(stmt)
            session.flush()
            return True

        try:
            with get_db_session() as db:
                db.execute(stmt)
                db.flush()
            return True
        except SQLAlchemyError as error:
            print("Gagal menghapus nomor telepon:", error)
            return False

    def updatePhones(self, id_anggota, daftar_telepon, session=None):
        """Mengganti seluruh daftar nomor telepon anggota dalam satu transaksi."""
        def _apply_update(db):
            db.execute(
                delete(MemberPhone).where(MemberPhone.id_anggota == id_anggota)
            )
            for row in daftar_telepon:
                nomor = (
                    row.nomor_telepon
                    if hasattr(row, "nomor_telepon")
                    else str(row)
                )
                db.add(
                    MemberPhone(
                        id_anggota=id_anggota,
                        nomor_telepon=nomor.strip(),
                    )
                )
            db.flush()
            return True

        if session is not None:
            return _apply_update(session)

        try:
            with get_db_session() as db:
                return _apply_update(db)
        except SQLAlchemyError as error:
            print("Gagal memperbarui nomor telepon:", error)
            return False
