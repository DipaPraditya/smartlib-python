from datetime import date, timedelta

class LoanService :

    def __init__(self, loan_dal):
        self.loan_dal = loan_dal
    
    def getAll(self):

        daftar_loan = self.loan_dal.getAll()

        today = date.today()

        for loan in daftar_loan:

            if loan.status_peminjaman == "Dipinjam":

                tanggal_batas = date.fromisoformat(
                str(loan.tanggal_batas_kembali)
            )

                if today > tanggal_batas:

                    self.loan_dal.updateStatus(
                        loan.id_peminjaman,
                        "Terlambat"
                    )
        
        return self.loan_dal.getAll()

    def getById(self, id_loan):
        return self.loan_dal.getById(id_loan)

    def addLoan(self, loan):
        return self.loan_dal.addLoan(loan)

    def updateStatus(self, id_peminjaman, statusBaru):
        return self.loan_dal.updateStatus(id_peminjaman, statusBaru)

    def deleteLoan(self, id_peminjaman):
        return self.loan_dal.deleteLoan(id_peminjaman)

    def getTotal(self):

        return self.loan_dal.getTotal()

    def getBukuTerpopuler(self, limit=3):

        return self.loan_dal.getBukuTerpopuler(limit)