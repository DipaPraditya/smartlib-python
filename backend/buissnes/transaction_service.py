from datetime import date

from sqlalchemy.exc import SQLAlchemyError

from database import get_db_session
from entities.pengembalian import Return


class TransactionService:
    """Koordinator operasi lintas entitas dan transaksi SQLAlchemy."""

    def __init__(
        self,
        loan_service,
        return_service,
        book_service,
        member_service,
    ):
        self.loan_service = loan_service
        self.return_service = return_service
        self.book_service = book_service
        self.member_service = member_service

    def deleteBook(self, id_buku):
        book = self.book_service.getById(id_buku)

        if book is None:
            return False, "Data buku tidak ditemukan."

        if self.loan_service.getByBookId(id_buku):
            return False, "Buku tidak dapat dihapus karena memiliki riwayat peminjaman."

        berhasil = self.book_service.deleteBook(id_buku)

        if not berhasil:
            return False, "Gagal menghapus data buku."

        return True, "Buku berhasil dihapus."

    def deleteMember(self, id_anggota):
        member = self.member_service.getById(id_anggota)

        if member is None:
            return False, "Data anggota tidak ditemukan."

        if self.loan_service.getByMemberId(id_anggota):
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
            return False, "Tanggal peminjaman harus hari ini."

        if (tanggal_batas - tanggal_pinjam).days != 7:
            return False, "Batas pengembalian harus 7 hari setelah peminjaman."

        loan.status_peminjaman = "Dipinjam"

        # Insert peminjaman & kurangi stok buku dalam satu transaksi atomik
        try:
            with get_db_session() as session:
                buku_db = self.book_service.getById(loan.id_buku, session=session)
                stok_awal = buku_db.stok_tersedia

                if not self.loan_service.addLoan(loan, session=session):
                    raise ValueError("Gagal menyimpan data peminjaman.")

                # Cek apakah ada trigger MySQL yang sudah mengurangi stok setelah insert peminjaman
                session.refresh(buku_db)
                sudah_dikurangi_trigger = buku_db.stok_tersedia == stok_awal - 1

                if not sudah_dikurangi_trigger:
                    if not self.book_service.kurangiStok(loan.id_buku, session=session):
                        raise ValueError(
                            "Gagal mengurangi stok buku. Peminjaman dibatalkan."
                        )

            return True, "Peminjaman berhasil ditambahkan."
        except ValueError as error:
            return False, str(error)
        except SQLAlchemyError as error:
            return False, f"Terjadi kesalahan database saat memproses peminjaman: {error}"

    def deleteLoan(self, id_peminjaman):
        try:
            with get_db_session() as session:
                loan = self.loan_service.getById(id_peminjaman, session=session)
                if loan is None:
                    return "Data peminjaman tidak ditemukan."

                pengembalian = self.return_service.getByLoanId(
                    id_peminjaman, session=session
                )

                if loan.status_peminjaman in ["Dipinjam", "Terlambat"]:
                    buku_db = self.book_service.getById(loan.id_buku, session=session)
                    if buku_db is not None and buku_db.stok_tersedia < buku_db.jumlah_salinan:
                        if not self.book_service.tambahStok(loan.id_buku, session=session):
                            raise ValueError("Gagal mengembalikan stok buku.")

                if pengembalian is not None:
                    if not self.return_service.deleteReturn(
                        pengembalian.id_pengembalian, session=session
                    ):
                        raise ValueError("Gagal menghapus data pengembalian.")

                if not self.loan_service.deleteLoan(id_peminjaman, session=session):
                    raise ValueError("Gagal menghapus data peminjaman.")

            return "Peminjaman berhasil dihapus."
        except ValueError as error:
            return str(error)
        except SQLAlchemyError as error:
            return f"Terjadi kesalahan database saat menghapus peminjaman: {error}"

    def addReturn(self, id_peminjaman, tanggal_kembali_aktual, status_pembayaran):
        loan = self.loan_service.getById(id_peminjaman)

        if loan is None:
            return False, "Data peminjaman tidak ditemukan."

        if loan.status_peminjaman not in ["Dipinjam", "Terlambat"]:
            return False, "Peminjaman ini tidak dapat dikembalikan."

        if self.return_service.getByLoanId(id_peminjaman) is not None:
            return False, "Peminjaman ini sudah memiliki data pengembalian."

        try:
            tanggal_aktual = date.fromisoformat(str(tanggal_kembali_aktual))
            if tanggal_aktual > date.today():
                return False, "Tanggal pengembalian tidak boleh melebihi hari ini."
        except (ValueError, TypeError):
            return False, "Format tanggal pengembalian tidak valid."

        hasil_denda = self.hitungDenda(
            loan.tanggal_batas_kembali,
            tanggal_aktual,
        )

        jumlah_hari_terlambat = hasil_denda["jumlah_hari_terlambat"]
        denda_terlambat = hasil_denda["denda_terlambat"]

        if denda_terlambat == 0:
            status_pembayaran = "Lunas"

        pengembalian = Return(
            id_pengembalian=None,
            id_peminjaman=id_peminjaman,
            tanggal_kembali_aktual=tanggal_aktual,
            jumlah_hari_terlambat=jumlah_hari_terlambat,
            denda_terlambat=denda_terlambat,
            status_pembayaran_denda=status_pembayaran,
        )

        # Simpan pengembalian, perbarui status peminjaman, dan pulihkan stok dalam 1 transaksi
        try:
            with get_db_session() as session:
                buku_db = self.book_service.getById(loan.id_buku, session=session)
                if buku_db is None:
                    raise ValueError("Data buku terkait peminjaman tidak ditemukan.")

                stok_awal = buku_db.stok_tersedia

                if not self.return_service.addReturn(pengembalian, session=session):
                    raise ValueError("Gagal menyimpan data pengembalian.")

                if not self.loan_service.updateStatus(
                    id_peminjaman, "Kembali", session=session
                ):
                    raise ValueError("Gagal memperbarui status peminjaman.")

                # Refresh objek ORM buku untuk mengecek apakah trigger MySQL sudah menambah stok
                session.refresh(buku_db)
                sudah_ditambah_trigger = buku_db.stok_tersedia == stok_awal + 1

                if not sudah_ditambah_trigger:
                    if stok_awal >= buku_db.jumlah_salinan:
                        raise ValueError(
                            f"Stok tersedia buku '{buku_db.judul_buku}' sudah penuh "
                            f"({buku_db.stok_tersedia}/{buku_db.jumlah_salinan}). "
                            "Pastikan stok buku sudah berkurang saat peminjaman dibuat."
                        )

                    if not self.book_service.tambahStok(loan.id_buku, session=session):
                        raise ValueError(
                            "Gagal menambahkan stok buku. Seluruh perubahan berhasil dibatalkan."
                        )

            return True, "Pengembalian berhasil dicatat."
        except ValueError as error:
            return False, str(error)
        except SQLAlchemyError as error:
            return False, f"Terjadi kesalahan database saat mencatat pengembalian: {error}"

    def hitungDenda(self, tanggal_batas_kembali, tanggal_kembali_aktual):
        tanggal_batas = date.fromisoformat(str(tanggal_batas_kembali))
        tanggal_aktual = date.fromisoformat(str(tanggal_kembali_aktual))

        jumlah_hari_terlambat = max(0, (tanggal_aktual - tanggal_batas).days)
        denda_terlambat = jumlah_hari_terlambat * 1000

        return {
            "jumlah_hari_terlambat": jumlah_hari_terlambat,
            "denda_terlambat": denda_terlambat,
        }

    def deleteReturn(self, id_pengembalian):
        try:
            with get_db_session() as session:
                pengembalian = self.return_service.getById(
                    id_pengembalian, session=session
                )
                if pengembalian is None:
                    return False, "Data pengembalian tidak ditemukan."

                loan = self.loan_service.getById(
                    pengembalian.id_peminjaman, session=session
                )
                if loan is None:
                    return False, "Data peminjaman tidak ditemukan."

                if loan.status_peminjaman != "Kembali":
                    return (
                        False,
                        "Status peminjaman tidak valid untuk penghapusan pengembalian.",
                    )

                today = date.today()
                tanggal_batas = date.fromisoformat(str(loan.tanggal_batas_kembali))
                status_sebelumnya = (
                    "Terlambat" if today > tanggal_batas else "Dipinjam"
                )

                buku_db = self.book_service.getById(loan.id_buku, session=session)
                stok_awal = buku_db.stok_tersedia

                if not self.return_service.deleteReturn(
                    id_pengembalian, session=session
                ):
                    raise ValueError("Gagal menghapus data pengembalian.")

                if not self.loan_service.updateStatus(
                    loan.id_peminjaman, status_sebelumnya, session=session
                ):
                    raise ValueError(
                        "Gagal memperbarui status peminjaman. Seluruh perubahan berhasil dibatalkan."
                    )

                session.refresh(buku_db)
                sudah_dikurangi_trigger = buku_db.stok_tersedia == stok_awal - 1

                if not sudah_dikurangi_trigger:
                    if not self.book_service.kurangiStok(loan.id_buku, session=session):
                        raise ValueError("Gagal mengurangi stok buku.")

            return True, "Data pengembalian berhasil dihapus."
        except ValueError as error:
            return False, str(error)
        except SQLAlchemyError as error:
            return False, f"Terjadi kesalahan database saat menghapus pengembalian: {error}"

    def getAllActiveLoan(self):
        daftar_peminjaman = self.loan_service.getAll()

        hasil = []
        for peminjaman in daftar_peminjaman:
            if peminjaman.status_peminjaman not in ["Dipinjam", "Terlambat"]:
                continue

            anggota = peminjaman.member
            buku = peminjaman.book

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
                "status_peminjaman": peminjaman.status_peminjaman,
            })

        return hasil

    def getAllReturn(self):
        daftar_pengembalian = self.return_service.getAll()

        hasil = []
        for pengembalian in daftar_pengembalian:
            peminjaman = pengembalian.loan
            if peminjaman is None:
                continue

            anggota = peminjaman.member
            buku = peminjaman.book

            hasil.append({
                "id_pengembalian": pengembalian.id_pengembalian,
                "id_peminjaman": pengembalian.id_peminjaman,
                "id_anggota": peminjaman.id_anggota,
                "nama_anggota": anggota.nama_anggota if anggota else "-",
                "judul_buku": buku.judul_buku if buku else "-",
                "tanggal_kembali_aktual": str(pengembalian.tanggal_kembali_aktual),
                "jumlah_hari_terlambat": pengembalian.jumlah_hari_terlambat,
                "denda_terlambat": float(pengembalian.denda_terlambat),
                "status_pembayaran_denda": pengembalian.status_pembayaran_denda,
            })

        return hasil

    def getBukuTerpopuler(self, limit=3):
        with get_db_session() as session:
            daftar_populer = self.loan_service.getBukuTerpopuler(
                limit, session=session
            )
            hasil = []
            for id_buku, jumlah_dipinjam in daftar_populer:
                buku = self.book_service.getById(id_buku, session=session)
                if buku is None:
                    continue
                hasil.append({
                    "id_buku": buku.id_buku,
                    "judul_buku": buku.judul_buku,
                    "jumlah_dipinjam": jumlah_dipinjam,
                })

        return hasil

    def getAktivitasTerbaru(self, limit=8):
        with get_db_session() as session:
            daftar_peminjaman = self.loan_service.getAll(session=session)
            daftar_pengembalian = self.return_service.getAll(session=session)

        hasil = []
        for peminjaman in daftar_peminjaman:
            anggota = peminjaman.member
            buku = peminjaman.book
            hasil.append({
                "jenis_aktivitas": "Peminjaman",
                "nama_anggota": anggota.nama_anggota if anggota else "-",
                "judul_buku": buku.judul_buku if buku else "-",
                "tanggal_aktivitas": str(peminjaman.tanggal_pinjam),
            })

        for pengembalian in daftar_pengembalian:
            peminjaman = pengembalian.loan
            if peminjaman is None:
                continue
            anggota = peminjaman.member
            buku = peminjaman.book
            hasil.append({
                "jenis_aktivitas": "Pengembalian",
                "nama_anggota": anggota.nama_anggota if anggota else "-",
                "judul_buku": buku.judul_buku if buku else "-",
                "tanggal_aktivitas": str(pengembalian.tanggal_kembali_aktual),
            })

        hasil.sort(
            key=lambda item: item["tanggal_aktivitas"],
            reverse=True,
        )
        return hasil[:limit]

    def getStatistikBulanan(self):
        sekarang = date.today()
        hasil = []

        for i in range(5, -1, -1):
            bulan = sekarang.month - i
            tahun = sekarang.year

            while bulan <= 0:
                bulan += 12
                tahun -= 1

            hasil.append({
                "bulan": bulan,
                "tahun": tahun,
                "nama_bulan": date(tahun, bulan, 1).strftime("%b"),
                "peminjaman": 0,
                "pengembalian": 0,
            })

        with get_db_session() as session:
            daftar_peminjaman = self.loan_service.getAll(session=session)
            daftar_pengembalian = self.return_service.getAll(session=session)

        for peminjaman in daftar_peminjaman:
            tanggal = date.fromisoformat(str(peminjaman.tanggal_pinjam))
            for data in hasil:
                if tanggal.month == data["bulan"] and tanggal.year == data["tahun"]:
                    data["peminjaman"] += 1
                    break

        for pengembalian in daftar_pengembalian:
            tanggal = date.fromisoformat(str(pengembalian.tanggal_kembali_aktual))
            for data in hasil:
                if tanggal.month == data["bulan"] and tanggal.year == data["tahun"]:
                    data["pengembalian"] += 1
                    break

        return {
            "bulan": [
                data["nama_bulan"] + " " + str(data["tahun"])
                for data in hasil
            ],
            "peminjaman": [data["peminjaman"] for data in hasil],
            "pengembalian": [data["pengembalian"] for data in hasil],
        }
