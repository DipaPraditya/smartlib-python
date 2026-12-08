from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError

from database import get_db_session
from entities.member import Member


class memberDAL:
    """Data Access Layer untuk entitas Member menggunakan SQLAlchemy ORM."""

    def get_all_members(self, session=None):
        """Mengambil seluruh data anggota dari database."""
        stmt = select(Member).order_by(Member.id_anggota)

        if session is not None:
            return list(session.scalars(stmt).all())

        with get_db_session() as db:
            return list(db.scalars(stmt).all())

    def get_member_by_id(self, id_anggota, session=None):
        """Mengambil satu anggota berdasarkan primary key id_anggota."""
        if session is not None:
            return session.get(Member, id_anggota)

        with get_db_session() as db:
            return db.get(Member, id_anggota)

    def get_member_by_number(self, nomor_anggota, session=None):
        """Mengambil satu anggota berdasarkan nomor_anggota."""
        stmt = select(Member).where(Member.nomor_anggota == nomor_anggota)

        if session is not None:
            return session.scalars(stmt).first()

        with get_db_session() as db:
            return db.scalars(stmt).first()

    def add_member(self, member, session=None):
        """Menambahkan record anggota baru ke database."""
        if session is not None:
            session.add(member)
            session.flush()
            return True

        try:
            with get_db_session() as db:
                db.add(member)
                db.flush()
            return True
        except SQLAlchemyError as error:
            print("Gagal menambahkan anggota:", error)
            return False

    def update_member(self, id_anggota, data, session=None):
        """Memperbarui record anggota berdasarkan id_anggota (menerima Member atau dict)."""
        fields = (
            "nomor_anggota",
            "nama_anggota",
            "email",
            "status_keaktifan",
        )

        def _apply_update(db):
            anggota = db.get(Member, id_anggota)
            if anggota is None:
                return False

            for field in fields:
                if isinstance(data, dict):
                    if field in data:
                        setattr(anggota, field, data[field])
                else:
                    setattr(anggota, field, getattr(data, field))
            db.flush()
            return True

        if session is not None:
            return _apply_update(session)

        try:
            with get_db_session() as db:
                return _apply_update(db)
        except SQLAlchemyError as error:
            print("Gagal memperbarui anggota:", error)
            return False

    def delete_member(self, id_anggota, session=None):
        """Menghapus record anggota berdasarkan id_anggota."""
        def _apply_delete(db):
            anggota = db.get(Member, id_anggota)
            if anggota is None:
                return False
            db.delete(anggota)
            db.flush()
            return True

        if session is not None:
            return _apply_delete(session)

        try:
            with get_db_session() as db:
                return _apply_delete(db)
        except SQLAlchemyError as error:
            print("Gagal menghapus anggota:", error)
            return False

    def get_total(self, session=None):
        """Menghitung total record anggota di database."""
        stmt = select(func.count(Member.id_anggota))

        if session is not None:
            return session.scalar(stmt) or 0

        with get_db_session() as db:
            return db.scalar(stmt) or 0

    # Alias kompatibilitas dengan pemanggilan metode lama di Business Logic
    def getAll(self, session=None):
        return self.get_all_members(session=session)

    def getById(self, id_anggota, session=None):
        return self.get_member_by_id(id_anggota, session=session)

    def addMember(self, member, session=None):
        return self.add_member(member, session=session)

    def updateMember(self, id_anggota, data_baru, session=None):
        return self.update_member(id_anggota, data_baru, session=session)

    def deleteMember(self, id_anggota, session=None):
        return self.delete_member(id_anggota, session=session)

    def getTotal(self, session=None):
        return self.get_total(session=session)
