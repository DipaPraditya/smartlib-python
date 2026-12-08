from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError

from database import get_db_session
from entities.book import Book


class bookDAL:
    """Data Access Layer untuk entitas Book menggunakan SQLAlchemy ORM."""

    def get_all_books(self, session=None):
        """Mengambil seluruh data buku dari database."""
        stmt = select(Book).order_by(Book.id_buku)

        if session is not None:
            return list(session.scalars(stmt).all())

        with get_db_session() as db:
            return list(db.scalars(stmt).all())

    def get_book_by_id(self, id_buku, session=None):
        """Mengambil satu buku berdasarkan primary key id_buku."""
        if session is not None:
            return session.get(Book, id_buku)

        with get_db_session() as db:
            return db.get(Book, id_buku)

    def get_book_by_isbn(self, isbn, session=None):
        """Mengambil satu buku berdasarkan ISBN."""
        stmt = select(Book).where(Book.isbn == isbn)

        if session is not None:
            return session.scalars(stmt).first()

        with get_db_session() as db:
            return db.scalars(stmt).first()

    def add_book(self, book, session=None):
        """Menambahkan record buku baru ke database."""
        if session is not None:
            session.add(book)
            session.flush()
            return True

        try:
            with get_db_session() as db:
                db.add(book)
                db.flush()
            return True
        except SQLAlchemyError as error:
            print("Gagal menambahkan buku:", error)
            return False

    def update_book(self, id_buku, data, session=None):
        """Memperbarui record buku berdasarkan id_buku (menerima objek Book atau dict)."""
        fields = (
            "isbn",
            "judul_buku",
            "penerbit",
            "tahun_terbit",
            "jumlah_salinan",
            "stok_tersedia",
        )

        def _apply_update(db):
            buku = db.get(Book, id_buku)
            if buku is None:
                return False

            for field in fields:
                if isinstance(data, dict):
                    if field in data:
                        setattr(buku, field, data[field])
                else:
                    setattr(buku, field, getattr(data, field))
            db.flush()
            return True

        if session is not None:
            return _apply_update(session)

        try:
            with get_db_session() as db:
                return _apply_update(db)
        except SQLAlchemyError as error:
            print("Gagal memperbarui buku:", error)
            return False

    def delete_book(self, id_buku, session=None):
        """Menghapus record buku berdasarkan id_buku."""
        def _apply_delete(db):
            buku = db.get(Book, id_buku)
            if buku is None:
                return False
            db.delete(buku)
            db.flush()
            return True

        if session is not None:
            return _apply_delete(session)

        try:
            with get_db_session() as db:
                return _apply_delete(db)
        except SQLAlchemyError as error:
            print("Gagal menghapus buku:", error)
            return False

    def decrease_stock(self, id_buku, session=None):
        """Mengurangi stok_tersedia sebanyak 1 pada database."""
        def _apply(db):
            buku = db.get(Book, id_buku)
            if buku is None:
                return False
            buku.stok_tersedia -= 1
            db.flush()
            return True

        if session is not None:
            return _apply(session)

        try:
            with get_db_session() as db:
                return _apply(db)
        except SQLAlchemyError as error:
            print("Gagal mengurangi stok buku:", error)
            return False

    def increase_stock(self, id_buku, session=None):
        """Menambah stok_tersedia sebanyak 1 pada database."""
        def _apply(db):
            buku = db.get(Book, id_buku)
            if buku is None:
                return False
            buku.stok_tersedia += 1
            db.flush()
            return True

        if session is not None:
            return _apply(session)

        try:
            with get_db_session() as db:
                return _apply(db)
        except SQLAlchemyError as error:
            print("Gagal menambah stok buku:", error)
            return False

    def get_total(self, session=None):
        """Menghitung total record buku di database."""
        stmt = select(func.count(Book.id_buku))

        if session is not None:
            return session.scalar(stmt) or 0

        with get_db_session() as db:
            return db.scalar(stmt) or 0

    # Alias agar tetap kompatibel dengan pemanggilan metode lama di Business Logic
    def getAll(self, session=None):
        return self.get_all_books(session=session)

    def getById(self, id_buku, session=None):
        return self.get_book_by_id(id_buku, session=session)

    def addBook(self, buku, session=None):
        return self.add_book(buku, session=session)

    def updateBook(self, id_buku, data_baru, session=None):
        return self.update_book(id_buku, data_baru, session=session)

    def deleteBook(self, id_buku, session=None):
        return self.delete_book(id_buku, session=session)

    def kurangiStok(self, id_buku, session=None):
        return self.decrease_stock(id_buku, session=session)

    def tambahStok(self, id_buku, session=None):
        return self.increase_stock(id_buku, session=session)

    def getTotal(self, session=None):
        return self.get_total(session=session)
