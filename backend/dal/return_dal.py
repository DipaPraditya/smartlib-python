from entities.peminjaman import Return

class returnDAL:

    def __init__(self):
        self._database_mock = [
            # JULI
            (1, 1, "2026-07-08", 0, 0, "Lunas"),
            (2, 2, "2026-07-20", 3, 15000, "Lunas"),

            # AGUSTUS
            (3, 3, "2026-08-09", 0, 0, "Lunas"),
            (4, 4, "2026-08-25", 3, 15000, "Belum Lunas"),

            # SEPTEMBER
            (5, 5, "2026-09-07", 0, 0, "Lunas"),
            (6, 6, "2026-09-21", 2, 10000, "Lunas"),

            # OKTOBER
            (7, 7, "2026-10-07", 0, 0, "Lunas"),
            (8, 8, "2026-10-24", 2, 10000, "Belum Lunas"),

            # NOVEMBER
            (9, 9, "2026-11-07", 0, 0, "Lunas"),
            (10, 10, "2026-11-20", 3, 15000, "Belum Lunas"),
        ]

    def getAll(self):
        daftar_pengembalian = []

        for row in self._database_mock:
            pengembalian = Return(*row)
            daftar_pengembalian.append(pengembalian)

        return daftar_pengembalian

    def getById(self, id_pengembalian):
        for row in self._database_mock:
            if row[0] == id_pengembalian:
                return Return(*row)

        return None

    def addReturn(self, pengembalian):
        try:
            data_pengembalian = (
                pengembalian.id_pengembalian,
                pengembalian.id_peminjaman,
                pengembalian.tanggal_kembali_aktual,
                pengembalian.jumlah_hari_terlambat,
                pengembalian.denda_terlambat,
                pengembalian.status_pembayaran_denda
            )

            self._database_mock.append(data_pengembalian)
            return True

        except Exception as error:
            print("Gagal menambahkan pengembalian:", error)
            return False

    def updateStatus(self, id_pengembalian, status_baru):
        for index, row in enumerate(self._database_mock):
            if row[0] == id_pengembalian:
                data_baru = (
                    row[0], 
                    row[1], 
                    row[2],
                    row[3], 
                    row[4], 
                    status_baru
                )

                self._database_mock[index] = data_baru
                return True

        return False

    def deleteReturn(self, id_pengembalian):
        for index, row in enumerate(self._database_mock):
            if row[0] == id_pengembalian:
                del self._database_mock[index]
                return True

        return False

    def getByLoanId(self, id_peminjaman):
        for row in self._database_mock:
            if row[1] == id_peminjaman:
                return Return(*row)

        return None

    def deleteByLoanId(self, id_peminjaman):

        for index, row in enumerate(self._database_mock):
            if row[1] == id_peminjaman:
                del self._database_mock[index]
                return True

        return False

    def getTotal(self):

        return len(self._database_mock)