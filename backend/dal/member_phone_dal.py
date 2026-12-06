from entities.member_phone import MemberPhone


class memberPhoneDAL:

    def __init__(self):

        self._database_mock = [
            (1, "081234567890"),
            (1, "085678901234"),
            (2, "082345678901"),
            (3, "083456789012"),
            (4, "084567890123"),
            (5, "085678901234"),
            (6, "086789012345"),
            (7, "087890123456"),
            (7, "089590123456"),

        ]

    # Mengambil semua nomor telepon berdasarkan ID anggota
    def getByMemberId(self, id_anggota):

        daftar_telepon = []

        for row in self._database_mock:

            if row[0] == id_anggota:

                telepon = MemberPhone(
                    id_anggota=row[0],
                    nomor_telepon=row[1]
                )

                daftar_telepon.append(telepon)

        return daftar_telepon

    # Menambahkan nomor telepon untuk anggota
    def addPhones(self, id_anggota, daftar_telepon):

        try:
            for row in daftar_telepon:

                data_telepon = (
                    id_anggota,
                    row.nomor_telepon
                )

                self._database_mock.append(data_telepon)

            return True

        except Exception as error:
            print("Gagal menambahkan nomor telepon:", error)
            return False

    # Menghapus semua nomor telepon berdasarkan ID anggota
    def deleteByMemberId(self, id_anggota):

        self._database_mock = [
            row for row in self._database_mock
            if row[0] != id_anggota
        ]

        return True

    # Mengganti daftar nomor telepon anggota
    def updatePhones(self, id_anggota, daftar_telepon):

        self.deleteByMemberId(id_anggota)

        return self.addPhones(id_anggota, daftar_telepon)
