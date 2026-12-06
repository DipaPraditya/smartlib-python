
class BookService:

    def __init__(self, book_dal, book_author_service):
        self.book_dal = book_dal
        self.book_author_service = book_author_service

    # Mengambil seluruh buku
    def getAll(self):
        return self.book_dal.getAll()

    # Mengambil buku berdasarkan ID
    def getById(self, id_buku):
        return self.book_dal.getById(id_buku)

    # Mengambil pengarang berdasarkan ID buku
    def getAuthors(self, id_buku):
        return self.book_author_service.getByBookId(id_buku)

    # Menambahkan buku dengan validasi
    def addBook(self, buku, daftar_pengarang):

        # Validasi jumlah salinan dan stok
        if buku.jumlah_salinan < 0 or buku.stok_tersedia < 0:
            return False

        if buku.stok_tersedia > buku.jumlah_salinan:
            return False

        # Validasi ISBN duplikat
        daftar_buku = self.book_dal.getAll()

        for data in daftar_buku:
            if data.isbn == buku.isbn:
                return False

        # Validasi pengarang sebelum menyimpan buku
        if not self.book_author_service.validasiPengarang(daftar_pengarang):
            return False

        # Simpan data buku
        berhasil = self.book_dal.addBook(buku)

        if not berhasil:
            return False

        # Simpan data pengarang
        berhasil = self.book_author_service.addAuthors(
            buku.id_buku,
            daftar_pengarang
        )

        # Jika gagal menyimpan pengarang, batalkan penambahan buku
        if not berhasil:
            self.book_dal.deleteBook(buku.id_buku)
            return False

        return True

    # Memperbarui data buku
    def updateBook(self, id_buku, buku_baru, daftar_pengarang):

        buku_lama = self.book_dal.getById(id_buku)

        if buku_lama is None:
            return False

        # Validasi jumlah salinan dan stok
        if buku_baru.jumlah_salinan < 0 or buku_baru.stok_tersedia < 0:
            return False

        if buku_baru.stok_tersedia > buku_baru.jumlah_salinan:
            return False

        # Validasi ISBN agar tidak digunakan buku lain
        daftar_buku = self.book_dal.getAll()

        for data in daftar_buku:
            if data.isbn == buku_baru.isbn and data.id_buku != id_buku:
                return False

        # Validasi pengarang
        if not self.book_author_service.validasiPengarang(daftar_pengarang):
            return False

        # Perbarui data buku
        berhasil = self.book_dal.updateBook(id_buku, buku_baru)

        if not berhasil:
            return False

        # Perbarui daftar pengarang
        return self.book_author_service.updateAuthors(
            id_buku,
            daftar_pengarang
        )

    # Menghapus buku
    def deleteBook(self, id_buku):

        buku = self.book_dal.getById(id_buku)

        if buku is None:
            return False

        if not self.book_author_service.deleteByBookId(id_buku):
            return False

        return self.book_dal.deleteBook(id_buku)

    # Mengurangi stok buku ketika dipinjam
    def kurangiStok(self, id_buku):

        buku = self.book_dal.getById(id_buku)

        if buku is None:
            return False

        if buku.stok_tersedia <= 0:
            return False

        return self.book_dal.kurangiStok(id_buku)

    # Menambahkan stok buku saat peminjaman dikembalikan atau dihapus
    def tambahStok(self, id_buku):

        buku = self.book_dal.getById(id_buku)

        if buku is None:
            return False

        if buku.stok_tersedia >= buku.jumlah_salinan:
            return False
        
        return self.book_dal.tambahStok(id_buku)

    def getTotal(self):

        return self.book_dal.getTotal()

