from entities.book_author import BookAuthor

class bookAuthorDAL:

    def __init__(self):

        self._database_mock = [
            (1, "Andrea"),
            (1, "Rusdi"),
            (1, "Mas Gatot"),
            (2, "Henry"),
            (3, "James"),
            (3, "Tere Liye"),
            (4, "Pididi"),
            (5, "Fery Irwandi"),
            (6, "James"),
            (7, "Tere Liye")
        ]

    # Mengambil semua pengarang berdasarkan ID buku
    def getByBookId(self, id_buku):

        daftar_pengarang = []

        for row in self._database_mock:

            if row[0] == id_buku:

                pengarang = BookAuthor(
                    id_buku=row[0],
                    pengarang=row[1]
                )

                daftar_pengarang.append(pengarang)

        return daftar_pengarang

    # Menambahkan pengarang untuk sebuah buku
    def addAuthors(self, id_buku, daftar_pengarang):

        try:
            for pengarang in daftar_pengarang:

                data_pengarang = (
                    id_buku,
                    pengarang.pengarang
                )

                self._database_mock.append(data_pengarang)

            return True

        except Exception as error:
            print("Gagal menambahkan pengarang:", error)
            return False

    # Menghapus semua pengarang berdasarkan ID buku
    def deleteByBookId(self, id_buku):

        self._database_mock = [
            row for row in self._database_mock
            if row[0] != id_buku
        ]

        return True

    # Mengganti daftar pengarang sebuah buku
    def updateAuthors(self, id_buku, daftar_pengarang):

        self.deleteByBookId(id_buku)

        return self.addAuthors(id_buku, daftar_pengarang)
