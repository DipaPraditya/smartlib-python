from sqlalchemy.exc import SQLAlchemyError

from database import get_db_session


class BookService:

    def __init__(self, book_dal, book_author_service):
        self.book_dal = book_dal
        self.book_author_service = book_author_service

    # Mengambil seluruh buku
    def getAll(self, session=None):
        return self.book_dal.get_all_books(session=session)

    # Mengambil buku berdasarkan ID
    def getById(self, id_buku, session=None):
        return self.book_dal.get_book_by_id(id_buku, session=session)

    # Mengambil pengarang berdasarkan ID buku
    def getAuthors(self, id_buku, session=None):
        return self.book_author_service.getByBookId(id_buku, session=session)

    # Menambahkan buku dengan validasi dalam satu transaksi

    def addBook(self, buku, daftar_pengarang):

        if self.book_dal.get_book_by_isbn(buku.isbn) is not None:
            return False, "ISBN duplikat"

        if not self.book_author_service.validasiPengarang(daftar_pengarang):
            return False, "Data pengarang tidak valid"

        if buku.stok_tersedia > buku.jumlah_salinan:
            return False, "Stok tersedia melebihi jumlah salinan"

        try:
            with get_db_session() as session:

                if not self.book_dal.add_book(buku, session=session):
                    raise ValueError("Gagal menyimpan buku")

                if not self.book_author_service.addAuthors(
                    buku.id_buku,
                    daftar_pengarang,
                    session=session,
                ):
                    raise ValueError("Gagal menyimpan pengarang")

            return True, "Buku berhasil ditambahkan"

        except SQLAlchemyError as error:
            print("Kesalahan database:", error)
            return False, "Terjadi kesalahan database"

        except ValueError as error:
            print("Kesalahan proses:", error)
            return False, str(error)

    # Memperbarui data buku dalam satu transaksi
    def updateBook(self, id_buku, buku_baru, daftar_pengarang):
        if buku_baru.jumlah_salinan < 0 or buku_baru.stok_tersedia < 0:
            return False

        if buku_baru.stok_tersedia > buku_baru.jumlah_salinan:
            return False

        buku_lama = self.book_dal.get_book_by_id(id_buku)
        if buku_lama is None:
            return False

        # Validasi ISBN agar tidak digunakan buku lain
        buku_isbn = self.book_dal.get_book_by_isbn(buku_baru.isbn)
        if buku_isbn is not None and buku_isbn.id_buku != id_buku:
            return False

        if not self.book_author_service.validasiPengarang(daftar_pengarang):
            return False

        try:
            with get_db_session() as session:
                if not self.book_dal.update_book(id_buku, buku_baru, session=session):
                    raise ValueError("Gagal memperbarui buku.")

                if not self.book_author_service.updateAuthors(
                    id_buku,
                    daftar_pengarang,
                    session=session,
                ):
                    raise ValueError("Gagal memperbarui pengarang.")

            return True
        except (SQLAlchemyError, ValueError):
            return False

    # Menghapus buku
    def deleteBook(self, id_buku, session=None):
        if session is not None:
            buku = self.book_dal.get_book_by_id(id_buku, session=session)
            if buku is None:
                return False
            if not self.book_author_service.deleteByBookId(id_buku, session=session):
                return False
            return self.book_dal.delete_book(id_buku, session=session)

        try:
            with get_db_session() as db:
                buku = self.book_dal.get_book_by_id(id_buku, session=db)
                if buku is None:
                    return False
                if not self.book_author_service.deleteByBookId(id_buku, session=db):
                    raise ValueError("Gagal menghapus pengarang.")
                if not self.book_dal.delete_book(id_buku, session=db):
                    raise ValueError("Gagal menghapus buku.")
            return True
        except (SQLAlchemyError, ValueError):
            return False

    # Mengurangi stok buku ketika dipinjam
    def kurangiStok(self, id_buku, session=None):
        buku = self.book_dal.get_book_by_id(id_buku, session=session)

        if buku is None:
            return False

        if buku.stok_tersedia <= 0:
            return False

        return self.book_dal.decrease_stock(id_buku, session=session)

    # Menambahkan stok buku saat peminjaman dikembalikan atau dihapus
    def tambahStok(self, id_buku, session=None):
        buku = self.book_dal.get_book_by_id(id_buku, session=session)

        if buku is None:
            return False

        if buku.stok_tersedia >= buku.jumlah_salinan:
            return False

        return self.book_dal.increase_stock(id_buku, session=session)

    def getTotal(self, session=None):
        return self.book_dal.get_total(session=session)
