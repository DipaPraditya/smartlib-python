from flask import Blueprint, jsonify, request
from math import ceil
from entities.loan import Loan

loan_route = Blueprint("loan_route", __name__)

from dependencies import loan_service
from dependencies import member_service
from dependencies import book_service
from dependencies import transaction_service




def loan_to_dict(loan):
    return {
        "id_peminjaman": loan.id_peminjaman,
        "id_anggota": loan.id_anggota,
        "id_buku": loan.id_buku,
        "tanggal_pinjam": loan.tanggal_pinjam,
        "tanggal_batas_kembali": loan.tanggal_batas_kembali,
        "status_peminjaman": loan.status_peminjaman
    }


@loan_route.route("/peminjaman", methods=["GET"])
def get_all_loan():
    daftar_loan = loan_service.getAll()

    search = request.args.get("search", "").lower()
    filter_status = request.args.get("filter", "Semua Status")
    page = request.args.get("page", 1, type=int)
    data_per_page = request.args.get("data_per_page", 10, type=int)

    data_per_page = max(1, data_per_page)

    daftar_member = member_service.getAll()
    daftar_buku = book_service.getAll()

    data = []

    for loan in daftar_loan:

        member = None
        buku = None

        for m in daftar_member:
            if m.id_anggota == loan.id_anggota:
                member = m
                break
        
        for b in daftar_buku:
            if b.id_buku == loan.id_buku:
                buku = b
                break
        
        data.append({
            "id_peminjaman": loan.id_peminjaman,
            "id_anggota": loan.id_anggota,
            "id_buku": loan.id_buku,
            "nama_anggota": member.nama_anggota if member else "-",
            "judul_buku": buku.judul_buku if buku else "-",
            "tanggal_pinjam": loan.tanggal_pinjam,
            "tanggal_batas_kembali": loan.tanggal_batas_kembali,
            "status_peminjaman": loan.status_peminjaman
        })

    # PENCARIAN
    if search:
        data = [
            loan for loan in data
            if search in loan["nama_anggota"].lower()
            or search in loan["judul_buku"].lower()
        ]

    # FILTER STATUS
    if filter_status == "Dipinjam":
        data = [
            loan for loan in data
            if loan["status_peminjaman"] == "Dipinjam"
        ]

    elif filter_status == "Kembali":
        data = [
            loan for loan in data
            if loan["status_peminjaman"] == "Kembali"
        ]

    elif filter_status == "Terlambat":
        data = [
            loan for loan in data
            if loan["status_peminjaman"] == "Terlambat"
        ]

    # PAGINATION
    total_pages = max(1, ceil(len(data) / data_per_page))

    page = max(1, min(page, total_pages))

    start = (page - 1) * data_per_page
    data_halaman = data[start:start + data_per_page]

    return jsonify({
        "data": data_halaman,
        "totalPages": total_pages
    })

@loan_route.route("/peminjaman/<int:id_peminjaman>", methods=["GET"])
def get_loan_by_id(id_peminjaman):
    loan = loan_service.getById(id_peminjaman)

    if loan is None:
        return jsonify({"message": "Peminjaman tidak ditemukan"}), 404

    return jsonify(loan_to_dict(loan))

@loan_route.route("/peminjaman", methods=["POST"])
def add_loan():
    data = request.get_json()

    daftar_loan = loan_service.getAll()

    id_baru = max(
        (loan.id_peminjaman for loan in daftar_loan),
        default=0
    ) + 1

    peminjaman_baru = Loan(

        id_baru,
        int(data["id_anggota"]),
        int(data["id_buku"]),
        data["tanggal_pinjam"],
        data["tanggal_batas_kembali"],
        data["status_peminjaman"]
    )

    try:

        berhasil, pesan = transaction_service.addLoan(peminjaman_baru)

        if not berhasil:
            return jsonify({
                "message": pesan
            }), 400

        return jsonify({
            "message": pesan
        }), 201

    except ValueError as error:
        return jsonify({
            "message": str(error)
        }), 400

@loan_route.route("/peminjaman/<int:id_peminjaman>", methods=["DELETE"])
def delete_loan(id_peminjaman):

    hasil = transaction_service.deleteLoan(id_peminjaman)

    if hasil != "Peminjaman berhasil dihapus.":
        return jsonify({
            "message": hasil
        }), 400

    return jsonify({
        "message": hasil
    }), 200
