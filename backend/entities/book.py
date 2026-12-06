class Book:
    def __init__(
        self,
        id_buku,
        judul_buku,
        isbn,
        penerbit,
        tahun_terbit,
        jumlah_salinan,
        stok_tersedia
    ):
        self.id_buku = id_buku
        self.judul_buku = judul_buku
        self.isbn = isbn
        self.penerbit = penerbit
        self.tahun_terbit = tahun_terbit
        self.jumlah_salinan = jumlah_salinan
        self.stok_tersedia = stok_tersedia
