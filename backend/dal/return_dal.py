from sqlalchemy import delete, func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import joinedload

from database import get_db_session
from entities.loan import Loan
from entities.pengembalian import Return


class returnDAL:
    """Data Access Layer untuk entitas Return (tabel `pengembalian`) menggunakan SQLAlchemy ORM."""

    def get_all_returns(self, session=None):
        """Mengambil seluruh data pengembalian beserta relasi loan, member, dan book."""
        stmt = (
            select(Return)
            .options(
                joinedload(Return.loan).joinedload(Loan.member),
                joinedload(Return.loan).joinedload(Loan.book),
            )
            .order_by(Return.id_pengembalian)
        )

        if session is not None:
            return list(session.scalars(stmt).all())

        with get_db_session() as db:
            return list(db.scalars(stmt).all())

    def get_return_by_id(self, id_pengembalian, session=None):
        """Mengambil satu pengembalian berdasarkan primary key id_pengembalian."""
        if session is not None:
            return session.get(Return, id_pengembalian)

        with get_db_session() as db:
            return db.get(Return, id_pengembalian)

    def get_return_by_loan_id(self, id_peminjaman, session=None):
        """Mengambil data pengembalian berdasarkan foreign key id_peminjaman."""
        stmt = select(Return).where(Return.id_peminjaman == id_peminjaman)

        if session is not None:
            return session.scalars(stmt).first()

        with get_db_session() as db:
            return db.scalars(stmt).first()

    def add_return(self, pengembalian, session=None):
        """Menambahkan record pengembalian baru ke database."""
        if session is not None:
            session.add(pengembalian)
            session.flush()
            return True

        try:
            with get_db_session() as db:
                db.add(pengembalian)
                db.flush()
            return True
        except SQLAlchemyError as error:
            print("Gagal menambahkan pengembalian:", error)
            return False

    def update_status(self, id_pengembalian, status_baru, session=None):
        """Memperbarui status_pembayaran_denda pada pengembalian."""
        def _apply_update(db):
            pengembalian = db.get(Return, id_pengembalian)
            if pengembalian is None:
                return False
            pengembalian.status_pembayaran_denda = status_baru
            db.flush()
            return True

        if session is not None:
            return _apply_update(session)

        try:
            with get_db_session() as db:
                return _apply_update(db)
        except SQLAlchemyError as error:
            print("Gagal memperbarui status pengembalian:", error)
            return False

    def delete_return(self, id_pengembalian, session=None):
        """Menghapus record pengembalian berdasarkan id_pengembalian."""
        def _apply_delete(db):
            pengembalian = db.get(Return, id_pengembalian)
            if pengembalian is None:
                return False
            db.delete(pengembalian)
            db.flush()
            return True

        if session is not None:
            return _apply_delete(session)

        try:
            with get_db_session() as db:
                return _apply_delete(db)
        except SQLAlchemyError as error:
            print("Gagal menghapus pengembalian:", error)
            return False

    def delete_by_loan_id(self, id_peminjaman, session=None):
        """Menghapus record pengembalian berdasarkan id_peminjaman."""
        stmt = delete(Return).where(Return.id_peminjaman == id_peminjaman)

        if session is not None:
            result = session.execute(stmt)
            session.flush()
            return result.rowcount > 0

        try:
            with get_db_session() as db:
                result = db.execute(stmt)
                db.flush()
                return result.rowcount > 0
        except SQLAlchemyError as error:
            print("Gagal menghapus pengembalian:", error)
            return False

    def get_total(self, session=None):
        """Menghitung total record pengembalian di database."""
        stmt = select(func.count(Return.id_pengembalian))

        if session is not None:
            return session.scalar(stmt) or 0

        with get_db_session() as db:
            return db.scalar(stmt) or 0

    # Alias kompatibilitas dengan pemanggilan metode lama di Business Logic
    def getAll(self, session=None):
        return self.get_all_returns(session=session)

    def getById(self, id_pengembalian, session=None):
        return self.get_return_by_id(id_pengembalian, session=session)

    def getByLoanId(self, id_peminjaman, session=None):
        return self.get_return_by_loan_id(id_peminjaman, session=session)

    def addReturn(self, pengembalian, session=None):
        return self.add_return(pengembalian, session=session)

    def updateStatus(self, id_pengembalian, status_baru, session=None):
        return self.update_status(id_pengembalian, status_baru, session=session)

    def deleteReturn(self, id_pengembalian, session=None):
        return self.delete_return(id_pengembalian, session=session)

    def deleteByLoanId(self, id_peminjaman, session=None):
        return self.delete_by_loan_id(id_peminjaman, session=session)

    def getTotal(self, session=None):
        return self.get_total(session=session)
