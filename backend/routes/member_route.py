from flask import Blueprint, jsonify, request
from math import ceil
from entities.member import Member
from entities.member_phone import MemberPhone 

from dependencies import member_service
from dependencies import transaction_service

member_route = Blueprint("member_route", __name__)


def member_to_dict(member):

    daftar_nomor_telepon = member_service.getPhones(member.id_anggota)

    return {
        "id_anggota": member.id_anggota,
        "nomor_anggota": member.nomor_anggota,
        "nama_anggota": member.nama_anggota,
        "email": member.email,
        "nomor_telepon": ", ".join(
            telepon.nomor_telepon for telepon in daftar_nomor_telepon
        ),
        "status_keaktifan": member.status_keaktifan
    }


# Mengubah input nomor telepon menjadi daftar objek memberPhone
def buat_daftar_telepon(id_member, data_telepon):

    if isinstance(data_telepon, str):
        daftar_nomor = data_telepon.split(",")

    elif isinstance(data_telepon, list):
        daftar_nomor = data_telepon

    else:
        daftar_nomor = []

    return [
        MemberPhone(id_member, nomor_telepon.strip())
        for nomor_telepon in daftar_nomor
        if isinstance(nomor_telepon, str) and nomor_telepon.strip()
    ]

@member_route.route("/anggota/", methods=["GET"])
def get_all_anggota():

    page = request.args.get("page", default=1, type=int)
    search = request.args.get("search", default="").lower()
    filter_status = request.args.get("filter", default="semua")
    sorting = request.args.get("sorting", default="nomor-asc")
    data_per_page = request.args.get("data_per_page", 10, type=int)

    # Mengambil seluruh anggota
    daftar_anggota = member_service.getAll()

    # SEARCH
    if search:
        daftar_anggota = [
            anggota for anggota in daftar_anggota
            if search in (anggota.nomor_anggota or "").lower()
            or search in (anggota.nama_anggota or "").lower()
        ]

    # FILTER
    if filter_status == "1":
        daftar_anggota = [
            anggota for anggota in daftar_anggota
            if anggota.status_keaktifan == 1
        ]

    elif filter_status == "0":
        daftar_anggota = [
            anggota for anggota in daftar_anggota
            if anggota.status_keaktifan == 0
        ]

    # SORTING
    if sorting == "nomor-asc":
        daftar_anggota.sort(key=lambda anggota: anggota.nomor_anggota or "")

    elif sorting == "nomor-desc":
        daftar_anggota.sort(
            key=lambda anggota: anggota.nomor_anggota or "",
            reverse=True
        )

    elif sorting == "nama-asc":
        daftar_anggota.sort(
            key=lambda anggota: (anggota.nama_anggota or "").lower()
        )

    elif sorting == "nama-desc":
        daftar_anggota.sort(
            key=lambda anggota: (anggota.nama_anggota or "").lower(),
            reverse=True
        )

    # PAGINATION
    total_data = len(daftar_anggota)
    total_pages = max(1, ceil(total_data / data_per_page))

    page = max(1, min(page, total_pages))

    start = (page - 1) * data_per_page
    end = start + data_per_page

    data_halaman = daftar_anggota[start:end]

    # KONVERSI KE JSON
    hasil = [member_to_dict(anggota) for anggota in data_halaman]

    return jsonify({
        "data": hasil,
        "totalPages": total_pages
    }), 200

@member_route.route("/anggota/<int:id_anggota>", methods=["GET"])
def get_member_by_id(id_anggota):
    anggota = member_service.getById(id_anggota)

    if anggota is None:
        return jsonify({"message": "Member tidak ditemukan"}), 404

    return jsonify(member_to_dict(anggota))

@member_route.route("/anggota/", methods=["POST"])
def add_member():

    data = request.get_json()

    daftar_anggota = member_service.getAll()

    id_baru = max(
        (anggota.id_anggota for anggota in daftar_anggota),
        default=0
    ) + 1

    anggota_baru = Member(
        id_baru,
        data["nomor_anggota"],
        data["nama_anggota"],
        data["email"],
        int(data["status_keaktifan"])
    )

    daftar_nomor_telepon = buat_daftar_telepon(
        id_baru,
        data.get("nomor_telepon", "")
    )


    try:

        # Memanggil Service untuk menyimpan buku dan pengarang
        hasil = member_service.addMember(
            anggota_baru,
            daftar_nomor_telepon
        )
        
        if not hasil:
            return jsonify({
                "message": "Gagal menambahkan anggota"
            }), 400

        return jsonify({
            "message": "Anggota berhasil ditambahkan"
        }), 201

    except ValueError as error:
        return jsonify({
            "message": str(error)
        }), 400

@member_route.route("/anggota/<int:id_anggota>", methods=["PUT"])
def update_member(id_anggota):

    data = request.get_json()

    # 1. Cari anggota berdasarkan ID
    anggota_lama = member_service.getById(id_anggota)

    if anggota_lama is None:
        return jsonify({
            "message": "Anggota tidak ditemukan"
        }), 404

    # 2. Buat objek anggota baru dengan data terbaru
    anggota_baru = Member(
        id_anggota,
        data["nomor_anggota"],
        data["nama_anggota"],
        data["email"],
        int(data["status_keaktifan"])
    )

    daftar_nomor_telepon = buat_daftar_telepon(
        id_anggota,
        data.get("nomor_telepon", "")
    )

    # 3. Kirim ke Service untuk diperbarui
    try:
        hasil = member_service.updateMember(
            id_anggota,
            anggota_baru,
            daftar_nomor_telepon
        )

        if not hasil:
            return jsonify({
                "message": "Gagal memperbarui anggota"
            }), 400

        return jsonify({
            "message": "Anggota berhasil diperbarui"
        }), 200

    except ValueError as error:
        return jsonify({
            "message": str(error)
        }), 400

@member_route.route("/anggota/<int:id_anggota>", methods=["DELETE"])
def delete_member(id_anggota):
    berhasil, pesan = transaction_service.deleteMember(id_anggota)

    if not berhasil:
        return jsonify({
            "message": pesan
        }), 404

    return jsonify({
        "message": pesan
    }), 200