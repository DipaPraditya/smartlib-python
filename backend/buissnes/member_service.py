from sqlalchemy.exc import SQLAlchemyError

from database import get_db_session


class MemberService:

    def __init__(self, member_dal, member_phone_service):
        self.member_dal = member_dal
        self.member_phone_service = member_phone_service

    # Mengambil seluruh anggota
    def getAll(self, session=None):
        return self.member_dal.get_all_members(session=session)

    # Mengambil anggota berdasarkan ID
    def getById(self, id_anggota, session=None):
        return self.member_dal.get_member_by_id(id_anggota, session=session)

    # Mengambil nomor telepon berdasarkan ID anggota
    def getPhones(self, id_anggota, session=None):
        return self.member_phone_service.getByMemberId(id_anggota, session=session)

    # Menambahkan anggota dengan validasi dalam satu transaksi
    def addMember(self, member, daftar_telepon):
        # Validasi nomor anggota duplikat langsung via query DAL
        if self.member_dal.get_member_by_number(member.nomor_anggota) is not None:
            return False, "Nomor member sudah dipakai"

        if not self.member_phone_service.validasiTelepon(daftar_telepon):
            return False, "Nomor telepon tidak valid"

        try:
            with get_db_session() as session:
                if not self.member_dal.add_member(member, session=session):
                    raise ValueError("Gagal menyimpan anggota.")

                if not self.member_phone_service.addPhones(
                    member.id_anggota,
                    daftar_telepon,
                    session=session,
                ):
                    raise ValueError("Gagal menyimpan nomor telepon.")

            return True
        except (SQLAlchemyError, ValueError):
            return False

    # Memperbarui data anggota dalam satu transaksi
    def updateMember(self, id_anggota, member_baru, daftar_telepon):
        member_lama = self.member_dal.get_member_by_id(id_anggota)
        if member_lama is None:
            return False, "Member tidak ditemukan"

        # Validasi nomor anggota agar tidak digunakan anggota lain
        member_nomor = self.member_dal.get_member_by_number(member_baru.nomor_anggota)
        if member_nomor is not None and member_nomor.id_anggota != id_anggota:
            return False, "Nomor member sudah dipakai"

        if not self.member_phone_service.validasiTelepon(daftar_telepon):
            return False, "Nomor Telepon tidak valid"

        try:
            with get_db_session() as session:
                if not self.member_dal.update_member(
                    id_anggota, member_baru, session=session
                ):
                    raise ValueError("Gagal memperbarui anggota.")

                if not self.member_phone_service.updatePhones(
                    id_anggota,
                    daftar_telepon,
                    session=session,
                ):
                    raise ValueError("Gagal memperbarui nomor telepon.")

            return True
        except (SQLAlchemyError, ValueError):
            return False

    # Menghapus anggota
    def deleteMember(self, id_anggota, session=None):
        if session is not None:
            member = self.member_dal.get_member_by_id(id_anggota, session=session)
            if member is None:
                return False
            if not self.member_phone_service.deleteByMemberId(id_anggota, session=session):
                return False
            return self.member_dal.delete_member(id_anggota, session=session)

        try:
            with get_db_session() as db:
                member = self.member_dal.get_member_by_id(id_anggota, session=db)
                if member is None:
                    return False
                if not self.member_phone_service.deleteByMemberId(id_anggota, session=db):
                    raise ValueError("Gagal menghapus nomor telepon.")
                if not self.member_dal.delete_member(id_anggota, session=db):
                    raise ValueError("Gagal menghapus anggota.")
            return True
        except (SQLAlchemyError, ValueError):
            return False

    def getTotal(self, session=None):
        return self.member_dal.get_total(session=session)
