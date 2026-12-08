from sqlalchemy import delete, select
from sqlalchemy.exc import SQLAlchemyError

from database import get_db_session
from entities.book_author import BookAuthor


class bookAuthorDAL:
    """Data Access Layer untuk entitas BookAuthor menggunakan SQLAlchemy ORM."""

    def getByBookId(self, id_buku, session=None):
        """Mengambil semua pengarang berdasarkan ID buku."""
        stmt = select(BookAuthor).where(BookAuthor.id_buku == id_buku)

        if session is not None:
            return list(session.scalars(stmt).all())

        with get_db_session() as db:
            return list(db.scalars(stmt).all())

    def addAuthors(self, id_buku, daftar_pengarang, session=None):
        """Menambahkan daftar pengarang untuk sebuah buku."""
        def _apply_add(db):
            for pengarang in daftar_pengarang:
                nama = (
                    pengarang.pengarang
                    if hasattr(pengarang, "pengarang")
                    else str(pengarang)
                )
                db.add(BookAuthor(id_buku=id_buku, pengarang=nama.strip()))
            db.flush()
            return True

        if session is not None:
            return _apply_add(session)

        try:
            with get_db_session() as db:
                return _apply_add(db)
        except SQLAlchemyError as error:
            print("Gagal menambahkan pengarang:", error)
            return False

    def deleteByBookId(self, id_buku, session=None):
        """Menghapus semua pengarang berdasarkan ID buku."""
        stmt = delete(BookAuthor).where(BookAuthor.id_buku == id_buku)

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
            print("Gagal menghapus pengarang:", error)
            return False

    def updateAuthors(self, id_buku, daftar_pengarang, session=None):
        """Mengganti seluruh daftar pengarang sebuah buku dalam satu transaksi."""
        def _apply_update(db):
            db.execute(delete(BookAuthor).where(BookAuthor.id_buku == id_buku))
            for pengarang in daftar_pengarang:
                nama = (
                    pengarang.pengarang
                    if hasattr(pengarang, "pengarang")
                    else str(pengarang)
                )
                db.add(BookAuthor(id_buku=id_buku, pengarang=nama.strip()))
            db.flush()
            return True

        if session is not None:
            return _apply_update(session)

        try:
            with get_db_session() as db:
                return _apply_update(db)
        except SQLAlchemyError as error:
            print("Gagal memperbarui pengarang:", error)
            return False
