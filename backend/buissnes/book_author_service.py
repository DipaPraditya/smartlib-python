class BookAuthorService:

    def __init__(self, book_author_dal):
        self.book_author_dal = book_author_dal

    # Mengambil daftar pengarang berdasarkan ID buku
    def getByBookId(self, id_buku, session=None):
        return self.book_author_dal.getByBookId(id_buku, session=session)

    # Validasi daftar pengarang
    def validasiPengarang(self, daftar_pengarang):
        nama_pengarang = []

        for pengarang in daftar_pengarang:
            if not pengarang.pengarang or not pengarang.pengarang.strip():
                return False

            nama = pengarang.pengarang.strip().lower()

            if nama in nama_pengarang:
                return False

            nama_pengarang.append(nama)

        return True

    # Menambahkan daftar pengarang
    def addAuthors(self, id_buku, daftar_pengarang, session=None):
        if not self.validasiPengarang(daftar_pengarang):
            return False

        return self.book_author_dal.addAuthors(
            id_buku,
            daftar_pengarang,
            session=session,
        )

    # Memperbarui daftar pengarang
    def updateAuthors(self, id_buku, daftar_pengarang, session=None):
        if not self.validasiPengarang(daftar_pengarang):
            return False

        return self.book_author_dal.updateAuthors(
            id_buku,
            daftar_pengarang,
            session=session,
        )

    # Menghapus seluruh pengarang berdasarkan ID buku
    def deleteByBookId(self, id_buku, session=None):
        return self.book_author_dal.deleteByBookId(id_buku, session=session)
