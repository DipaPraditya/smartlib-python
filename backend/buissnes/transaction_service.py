from datetime import date
from entities.peminjaman import Return


class TransactionService:

    def __init__(
        self,
        loan_service,
        return_service,
        book_service,
        member_service
    ):
        self.loan_service = loan_service
        self.return_service = return_service
        self.book_service = book_service
        self.member_service = member_service

    def deleteBook(self, id_buku):
        book = self.book_service.getById(id_buku)

        if book is None:
            return False, "Data buku tidak ditemukan."

        daftar_loan = self.loan_service.getAll()

        for loan in daftar_loan:
            if loan.id_buku == id_buku:
                return False, "Buku tidak dapat dihapus karena memiliki riwayat peminjaman."

        berhasil = self.book_service.deleteBook(id_buku)

        if not berhasil:
            return False, "Gagal menghapus data buku."

        return True, "Buku berhasil dihapus."

    def deleteMember(self, id_anggota):
        member = self.member_service.getById(id_anggota)

        if member is None:
            return False, "Data anggota tidak ditemukan."

        daftar_loan = self.loan_service.getAll()

        for loan in daftar_loan:
            if loan.id_anggota == id_anggota:
                return False, "Anggota tidak dapat dihapus karena memiliki riwayat peminjaman."

        berhasil = self.member_service.deleteMember(id_anggota)

        if not berhasil:
            return False, "Gagal menghapus data anggota."

        return True, "Anggota berhasil dihapus."

    def addLoan(self, loan):
        member = self.member_service.getById(loan.id_anggota)

        if member is None:
            return False, "Anggota tidak ditemukan."

        if member.status_keaktifan != 1:
            return False, "Anggota tidak aktif dan tidak dapat melakukan peminjaman."

        book = self.book_service.getById(loan.id_buku)

        if book is None:
            return False, "Buku tidak ditemukan."

        if book.stok_tersedia <= 0:
            return False, "Stok buku habis."

        tanggal_pinjam = date.fromisoformat(str(loan.tanggal_pinjam))
        tanggal_batas = date.fromisoformat(str(loan.tanggal_batas_kembali))

        if tanggal_pinjam != date.today():
            return  False, "Tanggal peminjaman harus hari ini."

        if (tanggal_batas - tanggal_pinjam).days != 7:
            return False, "Batas pengembalian harus 7 hari setelah peminjaman."

        loan.status_peminjaman = "Dipinjam"

        if not self.loan_service.addLoan(loan):
            return False, "Gagal menyimpan data peminjaman."

        if not self.book_service.kurangiStok(loan.id_buku):
            self.loan_service.deleteLoan(loan.id_peminjaman)
            return False, "Gagal mengurangi stok buku. Peminjaman dibatalkan."

        return True, "Peminjaman berhasil ditambahkan."

    def deleteLoan(self, id_peminjaman):
        loan = self.loan_service.getById(id_peminjaman)

        if loan is None:
            return "Data peminjaman tidak ditemukan."

        pengembalian = self.return_service.getByLoanId(id_peminjaman)
        stok_ditambah = False

        if loan.status_peminjaman in ["Dipinjam", "Terlambat"]:
            if not self.book_service.tambahStok(loan.id_buku):
                return "Gagal mengembalikan stok buku."

            stok_ditambah = True

        if pengembalian is not None:
            if not self.return_service.deleteReturn(
                pengembalian.id_pengembalian
            ):
                if stok_ditambah:
                    self.book_service.kurangiStok(loan.id_buku)

                return "Gagal menghapus data pengembalian."

        if not self.loan_service.deleteLoan(id_peminjaman):
            if pengembalian is not None:
                self.return_service.addReturn(pengembalian)

            if stok_ditambah:
                self.book_service.kurangiStok(loan.id_buku)

            return "Gagal menghapus data peminjaman."

        return "Peminjaman berhasil dihapus."

    def addReturn(self, id_peminjaman, tanggal_kembali_aktual, status_pembayaran):

        loan = self.loan_service.getById(id_peminjaman)

        if loan is None:
            return False, "Data peminjaman tidak ditemukan."

        if loan.status_peminjaman not in ["Dipinjam", "Terlambat"]:
            return False, "Peminjaman ini tidak dapat dikembalikan."

        if self.return_service.getByLoanId(id_peminjaman) is not None:
            return False, "Peminjaman ini sudah memiliki data pengembalian."

        try:
            tanggal_aktual = date.fromisoformat(
                str(tanggal_kembali_aktual)
            )

            if tanggal_aktual > date.today():
                return False, "Tanggal pengembalian tidak boleh melebihi hari ini."

        except (ValueError, TypeError):
            return False, "Format tanggal pengembalian tidak valid."

        hasil_denda = self.hitungDenda(
            loan.tanggal_batas_kembali,
            tanggal_aktual
        )

        jumlah_hari_terlambat = hasil_denda["jumlah_hari_terlambat"]
        denda_terlambat = hasil_denda["denda_terlambat"]

        if denda_terlambat == 0:
            status_pembayaran = "Lunas"

        daftar_return = self.return_service.getAll()

        id_pengembalian = max(
            [item.id_pengembalian for item in daftar_return],
            default=0
        ) + 1

        pengembalian = Return(
            id_pengembalian,
            id_peminjaman,
            tanggal_aktual.isoformat(),
            jumlah_hari_terlambat,
            denda_terlambat,
            status_pembayaran
        )

        if not self.return_service.addReturn(pengembalian):
            return "Gagal menyimpan data pengembalian."

        status_awal = loan.status_peminjaman

        if not self.loan_service.updateStatus(id_peminjaman, "Kembali"):
            self.return_service.deleteReturn(id_pengembalian)
            return "Gagal memperbarui status peminjaman."

        if not self.book_service.tambahStok(loan.id_buku):

            rollback_status = self.loan_service.updateStatus(
                id_peminjaman,
                status_awal
            )

            rollback_return = self.return_service.deleteReturn(
                id_pengembalian
            )

            if not rollback_status or not rollback_return:
                return "Pengembalian gagal dan proses rollback tidak sepenuhnya berhasil."

            return "Gagal menambahkan stok buku. Seluruh perubahan berhasil dibatalkan."

        return True, "Pengembalian berhasil dicatat."

    def hitungDenda(self, tanggal_batas_kembali, tanggal_kembali_aktual):

        tanggal_batas = date.fromisoformat(
            str(tanggal_batas_kembali)
        )

        tanggal_aktual = date.fromisoformat(
            str(tanggal_kembali_aktual)
        )

        jumlah_hari_terlambat = max(
            0,
            (tanggal_aktual - tanggal_batas).days
        )

        denda_terlambat = jumlah_hari_terlambat * 1000

        return {
            "jumlah_hari_terlambat": jumlah_hari_terlambat,
            "denda_terlambat": denda_terlambat
        }

    def deleteReturn(self, id_pengembalian):
        pengembalian = self.return_service.getById(id_pengembalian)

        if pengembalian is None:
            return "Data pengembalian tidak ditemukan."

        loan = self.loan_service.getById(
            pengembalian.id_peminjaman
        )

        if loan is None:
            return "Data peminjaman tidak ditemukan."

        status_awal = loan.status_peminjaman

        if status_awal != "Kembali":
            return "Status peminjaman tidak valid untuk penghapusan pengembalian."

        today = date.today()
        tanggal_batas = date.fromisoformat(
            str(loan.tanggal_batas_kembali)
        )

        status_sebelumnya = (
            "Terlambat" if today > tanggal_batas else "Dipinjam"
        )

        if not self.book_service.kurangiStok(loan.id_buku):
            return "Gagal mengurangi stok buku."

        if not self.return_service.deleteReturn(id_pengembalian):
            rollback_stok = self.book_service.tambahStok(loan.id_buku)

            if not rollback_stok:
                return "Penghapusan gagal dan rollback stok tidak berhasil."

            return "Gagal menghapus data pengembalian."

        if not self.loan_service.updateStatus(
            loan.id_peminjaman,
            status_sebelumnya
        ):
            rollback_return = self.return_service.addReturn(pengembalian)
            rollback_stok = self.book_service.tambahStok(loan.id_buku)

            if not rollback_return or not rollback_stok:
                return "Penghapusan gagal dan rollback tidak sepenuhnya berhasil."

            return "Gagal memperbarui status peminjaman. Seluruh perubahan berhasil dibatalkan."

        return "Data pengembalian berhasil dihapus."

    def getAllReturn(self):

        daftar_pengembalian = self.return_service.getAll()
        daftar_peminjaman = self.loan_service.getAll()
        daftar_anggota = self.member_service.getAll()
        daftar_buku = self.book_service.getAll()

        hasil = []

        for pengembalian in daftar_pengembalian:

            peminjaman = next(
                (p for p in daftar_peminjaman
                if p.id_peminjaman == pengembalian.id_peminjaman),
                None
            )

            if peminjaman is None:
                continue

            anggota = next(
                (a for a in daftar_anggota
                if a.id_anggota == peminjaman.id_anggota),
                None
            )

            buku = next(
                (b for b in daftar_buku
                if b.id_buku == peminjaman.id_buku),
                None
            )

            hasil.append({
                "id_pengembalian": pengembalian.id_pengembalian,
                "id_peminjaman": pengembalian.id_peminjaman,
                "id_anggota": peminjaman.id_anggota,
                "nama_anggota": anggota.nama_anggota if anggota else "-",
                "judul_buku": buku.judul_buku if buku else "-",
                "tanggal_kembali_aktual": str(pengembalian.tanggal_kembali_aktual),
                "jumlah_hari_terlambat": pengembalian.jumlah_hari_terlambat,
                "denda_terlambat": pengembalian.denda_terlambat,
                "status_pembayaran_denda": pengembalian.status_pembayaran_denda
            })

        return hasil

    def getAllActiveLoan(self):

        daftar_peminjaman = self.loan_service.getAll()
        daftar_anggota = self.member_service.getAll()
        daftar_buku = self.book_service.getAll()

        hasil = []

        for peminjaman in daftar_peminjaman:

            if peminjaman.status_peminjaman not in ["Dipinjam", "Terlambat"]:
                continue

            anggota = next(
                (
                    a for a in daftar_anggota
                    if a.id_anggota == peminjaman.id_anggota
                ),
                None
            )

            buku = next(
                (
                    b for b in daftar_buku
                    if b.id_buku == peminjaman.id_buku
                ),
                None
            )

            hasil.append({
                "id_peminjaman": peminjaman.id_peminjaman,
                "id_anggota": peminjaman.id_anggota,
                "nomor_anggota": anggota.nomor_anggota if anggota else "-",
                "nama_anggota": anggota.nama_anggota if anggota else "-",
                "id_buku": peminjaman.id_buku,
                "isbn": buku.isbn if buku else "-",
                "judul_buku": buku.judul_buku if buku else "-",
                "tanggal_pinjam": str(peminjaman.tanggal_pinjam),
                "tanggal_batas_kembali": str(peminjaman.tanggal_batas_kembali),
                "status_peminjaman": peminjaman.status_peminjaman
            })

        return hasil

    def getAllReturn(self):

        daftar_pengembalian = self.return_service.getAll()
        daftar_peminjaman = self.loan_service.getAll()
        daftar_anggota = self.member_service.getAll()
        daftar_buku = self.book_service.getAll()

        hasil = []

        for pengembalian in daftar_pengembalian:

            peminjaman = next(
                (
                    p for p in daftar_peminjaman
                    if p.id_peminjaman == pengembalian.id_peminjaman
                ),
                None
            )

            if peminjaman is None:
                continue

            anggota = next(
                (
                    a for a in daftar_anggota
                    if a.id_anggota == peminjaman.id_anggota
                ),
                None
            )

            buku = next(
                (
                    b for b in daftar_buku
                    if b.id_buku == peminjaman.id_buku
                ),
                None
            )

            hasil.append({
                "id_pengembalian": pengembalian.id_pengembalian,
                "id_peminjaman": pengembalian.id_peminjaman,
                "nama_anggota": anggota.nama_anggota if anggota else "-",
                "judul_buku": buku.judul_buku if buku else "-",
                "tanggal_kembali_aktual": str(pengembalian.tanggal_kembali_aktual),
                "jumlah_hari_terlambat": pengembalian.jumlah_hari_terlambat,
                "denda_terlambat": pengembalian.denda_terlambat,
                "status_pembayaran_denda": pengembalian.status_pembayaran_denda
            })

        return hasil

    def getBukuTerpopuler(self, limit=3):

        daftar_populer = self.loan_service.getBukuTerpopuler(limit)

        hasil = []

        for item in daftar_populer:

            id_buku = item[0]
            jumlah_dipinjam = item[1]

            buku = self.book_service.getById(id_buku)

            if buku is None:
                continue
            
            data = {
                "id_buku": buku.id_buku,
                "judul_buku": buku.judul_buku,
                "jumlah_dipinjam": jumlah_dipinjam
            }

            hasil.append(data)

        return hasil

    def getAktivitasTerbaru(self, limit=8):

        hasil = []

        daftar_peminjaman = self.loan_service.getAll()

        daftar_anggota = self.member_service.getAll()
        daftar_buku = self.book_service.getAll()

        daftar_pengembalian = self.return_service.getAll()

        for peminjaman in daftar_peminjaman:

            anggota = next(
                (
                    a for a in daftar_anggota
                    if a.id_anggota == peminjaman.id_anggota
                ),
                None
            )

            buku = next(
                (
                    b for b in daftar_buku
                    if b.id_buku == peminjaman.id_buku
                ),
                None
            )

            hasil.append({
                "jenis_aktivitas": "Peminjaman",
                "nama_anggota": anggota.nama_anggota if anggota else "-",
                "judul_buku": buku.judul_buku if buku else "-",
                "tanggal_aktivitas": str(peminjaman.tanggal_pinjam)
            })

        for pengembalian in daftar_pengembalian:

            peminjaman = self.loan_service.getById(
                pengembalian.id_peminjaman
            )

            if peminjaman is None:
                continue

            anggota = next(
                (
                    a for a in daftar_anggota
                    if a.id_anggota == peminjaman.id_anggota
                ),
                None
            )

            buku = next(
                (
                    b for b in daftar_buku
                    if b.id_buku == peminjaman.id_buku
                ),
                None
            )

            hasil.append({
                "jenis_aktivitas": "Pengembalian",
                "nama_anggota": anggota.nama_anggota if anggota else "-",
                "judul_buku": buku.judul_buku if buku else "-",
                "tanggal_aktivitas": str(
                    pengembalian.tanggal_kembali_aktual
                )
            })

        hasil.sort(
            key=lambda item: item["tanggal_aktivitas"],
            reverse=True
        )

        # 7. Mengambil sejumlah aktivitas sesuai limit
        return hasil[:limit]


    def getStatistikBulanan(self):

        # 1. Mengambil tanggal sekarang
        sekarang = date.today()

        hasil = []

        # 2. Mengambil 6 bulan terakhir
        for i in range(5, -1, -1):

            bulan = sekarang.month - i
            tahun = sekarang.year

            # Jika bulan melewati Januari tahun sebelumnya
            while bulan <= 0:
                bulan += 12
                tahun -= 1

            hasil.append({
                "bulan": bulan,
                "tahun": tahun,
                "nama_bulan": date(tahun, bulan, 1).strftime("%b"),
                "peminjaman": 0,
                "pengembalian": 0
            })

        # 3. Mengambil data transaksi
        daftar_peminjaman = self.loan_service.getAll()
        daftar_pengembalian = self.return_service.getAll()

        # 4. Menghitung peminjaman
        for peminjaman in daftar_peminjaman:

            tanggal = date.fromisoformat(
                str(peminjaman.tanggal_pinjam)
            )

            for data in hasil:
                if (
                    tanggal.month == data["bulan"]
                    and tanggal.year == data["tahun"]
                ):
                    data["peminjaman"] += 1
                    break

        # 5. Menghitung pengembalian
        for pengembalian in daftar_pengembalian:

            tanggal = date.fromisoformat(
                str(pengembalian.tanggal_kembali_aktual)
            )

            for data in hasil:
                if (
                    tanggal.month == data["bulan"]
                    and tanggal.year == data["tahun"]
                ):
                    data["pengembalian"] += 1
                    break

        # 6. Membentuk hasil akhir
        return {
            "bulan": [
                data["nama_bulan"] + " " + str(data["tahun"])
                for data in hasil
            ],
            "peminjaman": [
                data["peminjaman"] for data in hasil
            ],
            "pengembalian": [
                data["pengembalian"] for data in hasil
            ]
        }