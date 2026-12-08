from sqlalchemy import desc, func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import joinedload
from sqlalchemy import text

from database import get_db_session
from entities.loan import Loan


class loanDAL:
    """Data Access Layer untuk entitas Loan menggunakan SQLAlchemy ORM."""

    def get_all_loans(self, session=None):
        """Mengambil seluruh data peminjaman beserta relasi member dan book."""
        stmt = (
            select(Loan)
            .options(joinedload(Loan.member), joinedload(Loan.book))
            .order_by(Loan.id_peminjaman)
        )

        if session is not None:
            return list(session.scalars(stmt).all())

        with get_db_session() as db:
            return list(db.scalars(stmt).all())

    def get_loan_by_id(self, id_peminjaman, session=None):
        """Mengambil satu peminjaman berdasarkan primary key id_peminjaman."""
        if session is not None:
            return session.get(Loan, id_peminjaman)

        with get_db_session() as db:
            return db.get(Loan, id_peminjaman)

    def get_loans_by_member(self, id_anggota, session=None):
        """Mengambil seluruh riwayat peminjaman milik anggota tertentu."""
        stmt = (
            select(Loan)
            .where(Loan.id_anggota == id_anggota)
            .order_by(Loan.id_peminjaman)
        )

        if session is not None:
            return list(session.scalars(stmt).all())

        with get_db_session() as db:
            return list(db.scalars(stmt).all())

    def get_loans_by_book(self, id_buku, session=None):
        """Mengambil seluruh riwayat peminjaman untuk buku tertentu."""
        stmt = (
            select(Loan)
            .where(Loan.id_buku == id_buku)
            .order_by(Loan.id_peminjaman)
        )

        if session is not None:
            return list(session.scalars(stmt).all())

        with get_db_session() as db:
            return list(db.scalars(stmt).all())

    def add_loan(self, loan, session=None):
        """Menambahkan record peminjaman baru ke database."""
        if session is not None:
            session.execute(
                text("CALL SP_PinjamBuku(:anggota, :buku)"),
                {
                    "anggota": loan.id_anggota,
                    "buku": loan.id_buku
                }
            )

            return True, "Peminjaman berhasil."

        try:
            with get_db_session() as db:
                db.execute(
                    text("CALL SP_PinjamBuku(:anggota, :buku)"),
                    {
                        "anggota": loan.id_anggota,
                        "buku": loan.id_buku
                    }
                )
                return True, "Peminjaman berhasil."
    
        except SQLAlchemyError as error:
            print("Gagal menambahkan peminjaman:", error)
            return False

    def update_loan(self, id_peminjaman, data, session=None):
        """Memperbarui record peminjaman berdasarkan id_peminjaman (Loan atau dict)."""
        fields = (
            "id_anggota",
            "id_buku",
            "tanggal_pinjam",
            "tanggal_batas_kembali",
            "status_peminjaman",
        )

        def _apply_update(db):
            loan = db.get(Loan, id_peminjaman)
            if loan is None:
                return False

            for field in fields:
                if isinstance(data, dict):
                    if field in data:
                        setattr(loan, field, data[field])
                else:
                    setattr(loan, field, getattr(data, field))
            db.flush()
            return True

        if session is not None:
            return _apply_update(session)

        try:
            with get_db_session() as db:
                return _apply_update(db)
        except SQLAlchemyError as error:
            print("Gagal memperbarui peminjaman:", error)
            return False

    def update_status(self, id_peminjaman, status_baru, session=None):
        """Memperbarui kolom status_peminjaman saja."""
        return self.update_loan(
            id_peminjaman,
            {"status_peminjaman": status_baru},
            session=session,
        )

    def delete_loan(self, id_peminjaman, session=None):
        """Menghapus record peminjaman berdasarkan id_peminjaman."""
        def _apply_delete(db):
            loan = db.get(Loan, id_peminjaman)
            if loan is None:
                return False
            db.delete(loan)
            db.flush()
            return True

        if session is not None:
            return _apply_delete(session)

        try:
            with get_db_session() as db:
                return _apply_delete(db)
        except SQLAlchemyError as error:
            print("Gagal menghapus peminjaman:", error)
            return False

    def get_total(self, session=None):
        """Menghitung total record peminjaman di database."""
        stmt = select(func.count(Loan.id_peminjaman))

        if session is not None:
            return session.scalar(stmt) or 0

        with get_db_session() as db:
            return db.scalar(stmt) or 0

    def get_popular_books(self, limit=3, session=None):
        """Mengambil daftar (id_buku, jumlah_dipinjam) terpopuler dengan GROUP BY."""
        stmt = (
            select(
                Loan.id_buku,
                func.count(Loan.id_peminjaman).label("jumlah_dipinjam"),
            )
            .group_by(Loan.id_buku)
            .order_by(desc("jumlah_dipinjam"))
            .limit(limit)
        )

        if session is not None:
            return [(row[0], row[1]) for row in session.execute(stmt).all()]

        with get_db_session() as db:
            return [(row[0], row[1]) for row in db.execute(stmt).all()]

    # Alias kompatibilitas dengan pemanggilan metode lama di Business Logic
    def getAll(self, session=None):
        return self.get_all_loans(session=session)

    def getById(self, id_peminjaman, session=None):
        return self.get_loan_by_id(id_peminjaman, session=session)

    def addLoan(self, loan, session=None):
        return self.add_loan(loan, session=session)

    def updateStatus(self, id_peminjaman, status_baru, session=None):
        return self.update_status(id_peminjaman, status_baru, session=session)

    def deleteLoan(self, id_loan, session=None):
        return self.delete_loan(id_loan, session=session)

    def getTotal(self, session=None):
        return self.get_total(session=session)

    def getBukuTerpopuler(self, limit=3, session=None):
        return self.get_popular_books(limit=limit, session=session)
