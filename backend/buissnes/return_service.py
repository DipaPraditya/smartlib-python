class ReturnService:

    def __init__(self, return_dal):
        self.return_dal = return_dal

    def getAll(self):
        return self.return_dal.getAll()

    def getById(self, id_pengembalian):
        return self.return_dal.getById(id_pengembalian)

    def getByLoanId(self, id_peminjaman):
        return self.return_dal.getByLoanId(id_peminjaman)

    def addReturn(self, pengembalian):
        return self.return_dal.addReturn(pengembalian)

    def updateStatusPembayaran(self, id_pengembalian, status_baru):
        pengembalian = self.return_dal.getById(id_pengembalian)

        if pengembalian is None:
            return False, "Data pengembalian tidak ditemukan."

        if status_baru not in ["Lunas", "Belum Lunas"]:
            return False, "Status pembayaran tidak valid."

        if pengembalian.denda_terlambat == 0:
            return False, "Pengembalian ini tidak memiliki denda."

        berhasil = self.return_dal.updateStatus(
            id_pengembalian,
            status_baru
        )

        if berhasil:
            return True, "Status pembayaran berhasil diperbarui."

        return False, "Gagal memperbarui status pembayaran."

    def deleteReturn(self, id_pengembalian):
        return self.return_dal.deleteReturn(id_pengembalian)

    def getTotal(self):

        return self.return_dal.getTotal()