class Loan:
    
    def __init__ (self, id_peminjaman, id_anggota, id_buku, 
                tanggal_pinjam, tanggal_batas_kembali, status_peminjaman):
        
        self.id_peminjaman = id_peminjaman
        self.id_anggota = id_anggota
        self.id_buku = id_buku
        self.tanggal_pinjam = tanggal_pinjam
        self.tanggal_batas_kembali = tanggal_batas_kembali
        self.status_peminjaman = status_peminjaman

    def __str__ (self):

        return(

            f"Loan(id_peminjaman = {self.id_peminjaman}, id_anggota = {self.id_anggota}, "
            f"id_buku = {self.id_buku}, tanggal_pinjam  = {self.tanggal_pinjam}, "
            f"tanggal_batas_kembali = {self.tanggal_batas_kembali}, "
            f"status_peminjaman = {self.status_peminjaman})"
        )
    
