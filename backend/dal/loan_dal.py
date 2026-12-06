from entities.loan import Loan

class loanDAL:

    def __init__(self):

        self._database_mock = [
                # JULI 2026
                (1, 1, 1, "2026-07-02", "2026-07-09", "Kembali"),
                (2, 2, 2, "2026-07-10", "2026-07-17", "Kembali"),

                # AGUSTUS 2026
                (3, 3, 3, "2026-08-03", "2026-08-10", "Kembali"),
                (4, 4, 4, "2026-08-15", "2026-08-22", "Kembali"),

                # SEPTEMBER 2026
                (5, 5, 5, "2026-09-01", "2026-09-08", "Kembali"),
                (6, 6, 6, "2026-09-12", "2026-09-19", "Kembali"),

                # OKTOBER 2026
                (7, 2, 1, "2026-10-01", "2026-10-08", "Kembali"),
                (8, 3, 2, "2026-10-15", "2026-10-22", "Kembali"),

                # NOVEMBER 2026
                (9, 4, 6, "2026-11-01", "2026-11-08", "Kembali"),
                (10, 5, 7, "2026-11-10", "2026-11-17", "Kembali"),
                (11, 3, 4, "2026-11-20", "2026-11-27", "Terlambat"),
                (12, 4, 5, "2026-11-25", "2026-12-02", "Terlambat"),

                # DESEMBER 2026
                (13, 2, 1, "2026-12-01", "2026-12-08", "Dipinjam"),
                (14, 5, 2, "2026-12-03", "2026-12-10", "Dipinjam"),
                (15, 6, 3, "2026-12-04", "2026-12-11", "Dipinjam"),
        ]

    def getAll(self):

        daftar_loan = []

        for row in self._database_mock:

            loan = Loan(
                id_peminjaman = row[0],
                id_anggota = row[1],
                id_buku = row[2],
                tanggal_pinjam = row[3],
                tanggal_batas_kembali = row[4],
                status_peminjaman = row[5]
            )

            daftar_loan.append(loan)

        return daftar_loan

    def getById(self, id_peminjaman):

        for row in self._database_mock:
            if(row[0] == id_peminjaman):
                return Loan(*row)

        return None

    def addLoan(self, loan):
        try:
            data_loan = (
                loan.id_peminjaman,
                loan.id_anggota,
                loan.id_buku,
                loan.tanggal_pinjam,
                loan.tanggal_batas_kembali,
                loan.status_peminjaman,
            )

            self._database_mock.append(data_loan)

            return True

        except Exception as error:
            print("Gagal menambahkan peminjaman:", error)
            return False

    def updateStatus(self, id_peminjaman, status_baru):

        for index, row in enumerate(self._database_mock):
            if row[0] == id_peminjaman:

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

    def deleteLoan(self, id_loan):

        for i, row in enumerate(self._database_mock): 

            if row[0] == id_loan:
                del self._database_mock[i]

                return True

        return False

    def getTotal(self):
        
        return len(self._database_mock)

    def getBukuTerpopuler(self, limit=3):

        jumlah_peminjaman = {}

        # Menghitung jumlah peminjaman setiap buku
        for row in self._database_mock:

            id_buku = row[2]

            if id_buku not in jumlah_peminjaman:
                jumlah_peminjaman[id_buku] = 0

            jumlah_peminjaman[id_buku] += 1

        # Mengurutkan berdasarkan jumlah peminjaman terbanyak
        daftar_populer = sorted(
            jumlah_peminjaman.items(),
            key=lambda item: item[1],
            reverse=True
        )

        return daftar_populer[:limit]
