from flask import Blueprint, jsonify, request
from math import ceil
from dependencies import transaction_service, loan_service

return_route = Blueprint("return_route", __name__)

@return_route.route("/peminjaman-aktif", methods=["GET"])
def getPeminjamanAktif():

    daftar_peminjaman = transaction_service.getAllActiveLoan()

    # Mengambil parameter pencarian, filter, dan pagination
    search = request.args.get("search", "").lower().strip()
    filter_status = request.args.get("filter", "Semua Status")

    page = request.args.get("page", 1, type=int)
    data_per_page = request.args.get("data_per_page", 7, type=int)

    # Pencarian berdasarkan nama anggota atau judul buku
    if search:
        daftar_peminjaman = [
            item for item in daftar_peminjaman
            if search in (item["nama_anggota"] or "").lower()
            or search in (item["judul_buku"] or "").lower()
        ]

    # Filter berdasarkan status peminjaman
    if filter_status == "Dipinjam":
        daftar_peminjaman = [
            item for item in daftar_peminjaman
            if item["status_peminjaman"] == "Dipinjam"
        ]

    elif filter_status == "Terlambat":
        daftar_peminjaman = [
            item for item in daftar_peminjaman
            if item["status_peminjaman"] == "Terlambat"
        ]

    # Pagination
    page = max(1, page)
    data_per_page = max(1, data_per_page)

    total_data = len(daftar_peminjaman)
    total_pages = max(1, ceil(total_data / data_per_page))

    page = min(page, total_pages)

    start = (page - 1) * data_per_page
    end = start + data_per_page

    data_halaman = daftar_peminjaman[start:end]

    return jsonify({
        "data": data_halaman,
        "currentPage": page,
        "totalPages": total_pages,
        "totalData": total_data
    })

@return_route.route("/hitung-denda", methods=["POST"])
def hitungDenda():

    data = request.get_json(silent=True) or {}

    id_peminjaman = data.get("id_peminjaman")
    tanggal_kembali = data.get("tanggal_kembali_aktual")

    loan = loan_service.getById(id_peminjaman)

    if loan is None:
        return jsonify({
            "message": "Peminjaman tidak ditemukan."
        }), 404

    hasil = transaction_service.hitungDenda(
        loan.tanggal_batas_kembali,
        tanggal_kembali
    )

    return jsonify(hasil)

@return_route.route("/pengembalian", methods=["GET"])
def getAllReturn():

    daftar_pengembalian = transaction_service.getAllReturn()

    search = request.args.get("search", "").lower().strip()
    filter_status = request.args.get("filter", "Semua Status")

    page = request.args.get("page", 1, type=int)
    data_per_page = request.args.get("data_per_page", 7, type=int)

    # Pencarian nama anggota atau judul buku
    if search:
        daftar_pengembalian = [
            item for item in daftar_pengembalian
            if search in (item["nama_anggota"] or "").lower()
            or search in (item["judul_buku"] or "").lower()
        ]

    # Filter status pembayaran
    if filter_status == "Lunas":
        daftar_pengembalian = [
            item for item in daftar_pengembalian
            if item["status_pembayaran_denda"] == "Lunas"
        ]

    elif filter_status == "Belum Lunas":
        daftar_pengembalian = [
            item for item in daftar_pengembalian
            if item["status_pembayaran_denda"] == "Belum Lunas"
        ]

    # Pagination
    page = max(1, page)
    data_per_page = max(1, data_per_page)

    total_data = len(daftar_pengembalian)
    total_pages = max(1, ceil(total_data / data_per_page))

    page = min(page, total_pages)

    start = (page - 1) * data_per_page
    end = start + data_per_page

    return jsonify({
        "data": daftar_pengembalian[start:end],
        "currentPage": page,
        "totalPages": total_pages,
        "totalData": total_data
    })

@return_route.route("/pengembalian", methods=["POST"])
def addReturn():

    data = request.get_json(silent=True) or {}

    id_peminjaman = data.get("id_peminjaman")
    status_pembayaran = data.get("status_pembayaran_denda", "Belum Lunas")
    tanggal_kembali = data.get("tanggal_kembali_aktual")

    if not id_peminjaman:
        return jsonify({
            "message": "ID peminjaman wajib diisi."
        }), 400

    try:
        hasil = transaction_service.addReturn(
            id_peminjaman,
            tanggal_kembali,
            status_pembayaran
        )

        # TransactionService mengembalikan pesan string
        if hasil != "Pengembalian berhasil diproses.":
            return jsonify({
                "message": hasil
            }), 400

        return jsonify({
            "message": hasil
        }), 201

    except (ValueError, TypeError) as error:
        return jsonify({
            "message": str(error)
        }), 400


@return_route.route("/pengembalian/<int:id_pengembalian>", methods=["DELETE"])
def deleteReturn(id_pengembalian):

    hasil = transaction_service.deleteReturn(id_pengembalian)

    if hasil != "Pengembalian berhasil dihapus.":
        return jsonify({
            "message": hasil
        }), 400

    return jsonify({
        "message": hasil
    }), 200