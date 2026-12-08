class ReturnService:

    def __init__(self, return_dal):
        self.return_dal = return_dal

    def getAll(self, session=None):
        return self.return_dal.get_all_returns(session=session)

    def getById(self, id_pengembalian, session=None):
        return self.return_dal.get_return_by_id(id_pengembalian, session=session)

    def getByLoanId(self, id_peminjaman, session=None):
        return self.return_dal.get_return_by_loan_id(id_peminjaman, session=session)

    def addReturn(self, pengembalian, session=None):
        return self.return_dal.add_return(pengembalian, session=session)

    def updateStatusPembayaran(self, id_pengembalian, status_baru, session=None):
        pengembalian = self.return_dal.get_return_by_id(id_pengembalian, session=session)

        if pengembalian is None:
            return False, "Data pengembalian tidak ditemukan."

        if status_baru not in ["Lunas", "Belum Lunas"]:
            return False, "Status pembayaran tidak valid."

        if pengembalian.denda_terlambat == 0:
            return False, "Pengembalian ini tidak memiliki denda."

        berhasil = self.return_dal.update_status(
            id_pengembalian,
            status_baru,
            session=session,
        )

        if berhasil:
            return True, "Status pembayaran berhasil diperbarui."

        return False, "Gagal memperbarui status pembayaran."

    def deleteReturn(self, id_pengembalian, session=None):
        return self.return_dal.delete_return(id_pengembalian, session=session)

    def getTotal(self, session=None):
        return self.return_dal.get_total(session=session)
