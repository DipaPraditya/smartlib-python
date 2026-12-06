from entities.book import Book


class bookDAL:

    def __init__(self):

        self._database_mock = [
            (1, "9786020312347", "10 Dosa Besar Penahan Doksli", "Gramedia", 2005, 5, 4),
            (2, "9786020315677", "Kitab Rongawi Anti Suki", "Gramedia", 2009, 6, 5),
            (3, "9786020523317", "Filosofi Teras", "Kompas", 2018, 3, 2),
            (4, "9786020412345", "Monyet Hijau Banyumas", "Gramedia", 2019, 5, 4),
            (5, "9786020334567", "Islam Ala Prabowo", "Gramedia", 2014, 4, 3),
            (6, "9786020456789", "Dilan 2077 Cyberpunk", "Gramedia", 2014, 4, 4),
            (7, "9786020678912", "Madilog", "Malaka Project", 2018, 3, 3),
        ]

    # Mengambil seluruh data buku
    def getAll(self):

        daftar_buku = []

        for row in self._database_mock:

            buku = Book(
                id_buku=row[0],
                isbn=row[1],
                judul_buku=row[2],
                penerbit=row[3],
                tahun_terbit=row[4],
                jumlah_salinan=row[5],
                stok_tersedia=row[6]
            )

            daftar_buku.append(buku)

        return daftar_buku

    # Mengambil buku berdasarkan ID
    def getById(self, id_buku):

        for row in self._database_mock:

            if row[0] == id_buku:

                return Book(
                    id_buku=row[0],
                    isbn=row[1],
                    judul_buku=row[2],
                    penerbit=row[3],
                    tahun_terbit=row[4],
                    jumlah_salinan=row[5],
                    stok_tersedia=row[6]
                )

        return None

    # Menambahkan buku
    def addBook(self, buku):

        data_buku = (
            buku.id_buku,
            buku.isbn,
            buku.judul_buku,
            buku.penerbit,
            buku.tahun_terbit,
            buku.jumlah_salinan,
            buku.stok_tersedia
        )

        self._database_mock.append(data_buku)

        return True

    # Memperbarui data buku
    def updateBook(self, id_buku, data_baru):

        for i, row in enumerate(self._database_mock):

            if row[0] == id_buku:

                data_buku = (
                    id_buku,
                    data_baru.isbn,
                    data_baru.judul_buku,
                    data_baru.penerbit,
                    data_baru.tahun_terbit,
                    data_baru.jumlah_salinan,
                    data_baru.stok_tersedia
                )

                self._database_mock[i] = data_buku

                return True

        return False

    # Menghapus buku
    def deleteBook(self, id_buku):

        for i, row in enumerate(self._database_mock):

            if row[0] == id_buku:

                del self._database_mock[i]

                return True

        return False

    # Mengurangi stok buku ketika dipinjam
    def kurangiStok(self, id_buku):

        for i, row in enumerate(self._database_mock):

            if row[0] == id_buku:

                if row[6] <= 0:
                    return False

                data_baru = list(row)
                data_baru[6] -= 1

                self._database_mock[i] = tuple(data_baru)

                return True

        return False

    # Menambahkan stok buku saat peminjaman dikembalikan atau dihapus
    def tambahStok(self, id_buku):
        
        for i, row in enumerate(self._database_mock):

            if row[0] == id_buku:

                if row[6] >= row[5]:
                    return False

                data_baru = list(row)
                data_baru[6] += 1

                self._database_mock[i] = tuple(data_baru)

                return True

        return False
                
    def getTotal(self):
        
        return len(self._database_mock)
