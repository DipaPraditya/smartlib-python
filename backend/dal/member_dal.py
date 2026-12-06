from entities.member import Member


class memberDAL:

    def __init__(self):

        self._database_mock = [
            (1, "AGT001", "Manhatan Cafe", "Manhatan@gmail.com", 1),
            (2, "AGT002", "Oguri Cap", "Oguri@gmail.com", 1),
            (3, "AGT003", "Winning Ticket", "Winning@gmail.com", 1),
            (4, "AGT004", "Grass Wonder", "Grass@gmail.com", 1),
            (5, "AGT005", "GoldShip", "Goldship@gmail.com", 1),
            (6, "AGT006", "Rice Shower", "Rice@gmail.com", 1),
            (7, "AGT007", "Agnes Tachyon", "Agnes@gmail.com", 0)
        ]

    # Mengambil seluruh data anggota
    def getAll(self):

        daftar_member = []

        for row in self._database_mock:

            member = Member(
                id_anggota=row[0],
                nomor_anggota=row[1],
                nama_anggota=row[2],
                email=row[3],
                status_keaktifan=row[4]
            )

            daftar_member.append(member)

        return daftar_member

    # Mengambil anggota berdasarkan ID
    def getById(self, id_anggota):

        for row in self._database_mock:

            if row[0] == id_anggota:

                return Member(
                    id_anggota=row[0],
                    nomor_anggota=row[1],
                    nama_anggota=row[2],
                    email=row[3],
                    status_keaktifan=row[4]
                )

        return None

    # Menambahkan anggota
    def addMember(self, member):

        data_member = (
            member.id_anggota,
            member.nomor_anggota,
            member.nama_anggota,
            member.email,
            member.status_keaktifan
        )

        self._database_mock.append(data_member)

        return True

    # Memperbarui data anggota
    def updateMember(self, id_anggota, data_baru):

        for i, row in enumerate(self._database_mock):

            if row[0] == id_anggota:

                data_member = (
                    id_anggota,
                    data_baru.nomor_anggota,
                    data_baru.nama_anggota,
                    data_baru.email,
                    data_baru.status_keaktifan
                )

                self._database_mock[i] = data_member

                return True

        return False

    # Menghapus anggota
    def deleteMember(self, id_anggota):

        for i, row in enumerate(self._database_mock):

            if row[0] == id_anggota:

                del self._database_mock[i]

                return True

        return False

    def getTotal(self):
        
        return len(self._database_mock)