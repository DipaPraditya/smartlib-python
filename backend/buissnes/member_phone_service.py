class MemberPhoneService:

    def __init__(self, member_phone_dal):
        self.member_phone_dal = member_phone_dal

    # Mengambil daftar nomor telepon berdasarkan ID anggota
    def getByMemberId(self, id_anggota, session=None):
        return self.member_phone_dal.getByMemberId(id_anggota, session=session)

    # Validasi daftar nomor telepon
    def validasiTelepon(self, daftar_telepon):
        nomor_telepon = []

        for telepon in daftar_telepon:
            if not telepon.nomor_telepon or not telepon.nomor_telepon.strip():
                return False

            nomor = telepon.nomor_telepon.strip()

            if nomor in nomor_telepon:
                return False

            nomor_telepon.append(nomor)

        return True

    # Menambahkan daftar nomor telepon
    def addPhones(self, id_anggota, daftar_telepon, session=None):
        if not self.validasiTelepon(daftar_telepon):
            return False

        return self.member_phone_dal.addPhones(
            id_anggota,
            daftar_telepon,
            session=session,
        )

    # Memperbarui daftar nomor telepon
    def updatePhones(self, id_anggota, daftar_telepon, session=None):
        if not self.validasiTelepon(daftar_telepon):
            return False

        return self.member_phone_dal.updatePhones(
            id_anggota,
            daftar_telepon,
            session=session,
        )

    # Menghapus seluruh nomor telepon berdasarkan ID anggota
    def deleteByMemberId(self, id_anggota, session=None):
        return self.member_phone_dal.deleteByMemberId(id_anggota, session=session)
