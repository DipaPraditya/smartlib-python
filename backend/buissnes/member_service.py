class MemberService:

    def __init__(self, member_dal, member_phone_service):
        self.member_dal = member_dal
        self.member_phone_service = member_phone_service

    # Mengambil seluruh anggota
    def getAll(self):
        return self.member_dal.getAll()

    # Mengambil anggota berdasarkan ID
    def getById(self, id_anggota):
        return self.member_dal.getById(id_anggota)

    # Mengambil nomor telepon berdasarkan ID anggota
    def getPhones(self, id_anggota):
        return self.member_phone_service.getByMemberId(id_anggota)

    # Menambahkan anggota dengan validasi
    def addMember(self, member, daftar_telepon):

        # Validasi nomor anggota duplikat
        daftar_member = self.member_dal.getAll()

        for data in daftar_member:
            if data.nomor_anggota == member.nomor_anggota:
                return False

        # Validasi nomor telepon sebelum menyimpan anggota
        if not self.member_phone_service.validasiTelepon(daftar_telepon):
            return False

        # Simpan data anggota
        berhasil = self.member_dal.addMember(member)

        if not berhasil:
            return False

        # Simpan data nomor telepon
        berhasil = self.member_phone_service.addPhones(
            member.id_anggota,
            daftar_telepon
        )

        # Jika gagal menyimpan nomor telepon, batalkan penambahan anggota
        if not berhasil:
            self.member_dal.deleteMember(member.id_anggota)
            return False

        return True

    # Memperbarui data anggota
    def updateMember(self, id_anggota, member_baru, daftar_telepon):

        member_lama = self.member_dal.getById(id_anggota)

        if member_lama is None:
            return False

        # Validasi nomor anggota agar tidak digunakan anggota lain
        daftar_member = self.member_dal.getAll()

        for data in daftar_member:
            if data.nomor_anggota == member_baru.nomor_anggota and data.id_anggota != id_anggota:
                return False

        # Validasi nomor telepon
        if not self.member_phone_service.validasiTelepon(daftar_telepon):
            return False

        # Perbarui data anggota
        berhasil = self.member_dal.updateMember(id_anggota, member_baru)

        if not berhasil:
            return False

        # Perbarui daftar nomor telepon
        return self.member_phone_service.updatePhones(
            id_anggota,
            daftar_telepon
        )

    # Menghapus anggota
    def deleteMember(self, id_anggota):

        member = self.member_dal.getById(id_anggota)

        if member is None:
            return False

        if not self.member_phone_service.deleteByMemberId(id_anggota):
            return False

        return self.member_dal.deleteMember(id_anggota)

    def getTotal(self):

        return self.member_dal.getTotal()