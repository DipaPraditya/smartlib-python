from datetime import date


class LoanService:

    def __init__(self, loan_dal):
        self.loan_dal = loan_dal

    def getAll(self, session=None):
        daftar_loan = self.loan_dal.get_all_loans(session=session)
        today = date.today()
        ada_perubahan = False

        for loan in daftar_loan:
            if loan.status_peminjaman == "Dipinjam":
                tanggal_batas = date.fromisoformat(str(loan.tanggal_batas_kembali))
                if today > tanggal_batas:
                    self.loan_dal.update_status(
                        loan.id_peminjaman,
                        "Terlambat",
                        session=session,
                    )
                    ada_perubahan = True

        if ada_perubahan:
            return self.loan_dal.get_all_loans(session=session)
        return daftar_loan

    def getById(self, id_loan, session=None):
        return self.loan_dal.get_loan_by_id(id_loan, session=session)

    def getByMemberId(self, id_anggota, session=None):
        return self.loan_dal.get_loans_by_member(id_anggota, session=session)

    def getByBookId(self, id_buku, session=None):
        return self.loan_dal.get_loans_by_book(id_buku, session=session)

    def addLoan(self, loan, session=None):
        return self.loan_dal.add_loan(loan, session=session)

    def updateStatus(self, id_peminjaman, statusBaru, session=None):
        return self.loan_dal.update_status(id_peminjaman, statusBaru, session=session)

    def deleteLoan(self, id_peminjaman, session=None):
        return self.loan_dal.delete_loan(id_peminjaman, session=session)

    def getTotal(self, session=None):
        return self.loan_dal.get_total(session=session)

    def getBukuTerpopuler(self, limit=3, session=None):
        return self.loan_dal.get_popular_books(limit=limit, session=session)
