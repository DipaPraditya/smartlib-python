
from flask import Blueprint, jsonify, request
from math import ceil

from entities.book import Book
from entities.book_author import BookAuthor

from dependencies import book_service
from dependencies import transaction_service

book_route = Blueprint("book_route", __name__)


# Mengubah objek buku menjadi dictionary JSON
def book_to_dict(book):

    daftar_pengarang = book_service.getAuthors(book.id_buku)

    return {
        "id_buku": book.id_buku,
        "isbn": book.isbn,
        "judul_buku": book.judul_buku,
        "pengarang": ", ".join(
            author.pengarang for author in daftar_pengarang
        ),
        "penerbit": book.penerbit,
        "tahun_terbit": book.tahun_terbit,
        "jumlah_salinan": book.jumlah_salinan,
        "stok_tersedia": book.stok_tersedia
    }


# Mengubah input pengarang menjadi daftar objek BookAuthor
def buat_daftar_pengarang(id_buku, data_pengarang):

    if isinstance(data_pengarang, str):
        daftar_nama = data_pengarang.split(",")

    elif isinstance(data_pengarang, list):
        daftar_nama = data_pengarang

    else:
        daftar_nama = []

    return [
        BookAuthor(id_buku, nama.strip())
        for nama in daftar_nama
        if isinstance(nama, str) and nama.strip()
    ]


# GET: Mengambil seluruh data buku
@book_route.route("/buku", methods=["GET"])
def get_all_books():

    daftar_buku = book_service.getAll()

    search = request.args.get("search", "").lower()
    filter_stok = request.args.get("filter", "Semua Stok")
    sorting = request.args.get("sorting", "judul-asc")
    page = request.args.get("page", 1, type=int)
    data_per_page = request.args.get("data_per_page", 10, type=int)

    # Mengubah objek buku menjadi dictionary
    data = [book_to_dict(buku) for buku in daftar_buku]

    # Pencarian berdasarkan judul atau ISBN
    if search:
        data = [
            buku for buku in data
            if search in (buku["judul_buku"] or "").lower()
            or search in (buku["isbn"] or "").lower()
        ]

    # Filter stok buku
    if filter_stok == "Tersedia":
        data = [
            buku for buku in data
            if buku["stok_tersedia"] > 0
        ]

    elif filter_stok == "Stok Habis":
        data = [
            buku for buku in data
            if buku["stok_tersedia"] == 0
        ]

    # Pengurutan buku
    if sorting == "judul-asc":
        data.sort(
            key=lambda buku: (buku["judul_buku"] or "").lower()
        )

    elif sorting == "judul-desc":
        data.sort(
            key=lambda buku: (buku["judul_buku"] or "").lower(),
            reverse=True
        )

    elif sorting == "stok-desc":
        data.sort(
            key=lambda buku: buku["stok_tersedia"],
            reverse=True
        )

    # Pagination
    data_per_page = max(1, data_per_page)

    total_pages = max(
        1,
        ceil(len(data) / data_per_page)
    )

    page = max(1, min(page, total_pages))

    start = (page - 1) * data_per_page
    data_halaman = data[start:start + data_per_page]

    return jsonify({
        "data": data_halaman,
        "totalPages": total_pages
    })


# GET: Mengambil buku berdasarkan ID
@book_route.route("/buku/<int:id_buku>", methods=["GET"])
def get_book_by_id(id_buku):

    buku = book_service.getById(id_buku)

    if buku is None:
        return jsonify({
            "message": "Buku tidak ditemukan"
        }), 404

    return jsonify(book_to_dict(buku))


# POST: Menambahkan buku
@book_route.route("/buku", methods=["POST"])
def add_book():

    data = request.get_json(silent=True) or {}

    try:
        daftar_buku = book_service.getAll()

        id_baru = max(
            (buku.id_buku for buku in daftar_buku),
            default=0
        ) + 1

        # Membuat objek buku tanpa atribut pengarang
        buku_baru = Book(
            id_buku=id_baru,
            judul_buku=data["judul_buku"],
            isbn=data["isbn"],
            penerbit=data["penerbit"],
            tahun_terbit=int(data["tahun_terbit"]),
            jumlah_salinan=int(data["jumlah_salinan"]),
            stok_tersedia=int(data["stok_tersedia"])
        )

        # Membuat daftar pengarang secara terpisah
        daftar_pengarang = buat_daftar_pengarang(
            id_baru,
            data.get("pengarang", "")
        )

        # Memanggil Service untuk menyimpan buku dan pengarang
        hasil = book_service.addBook(
            buku_baru,
            daftar_pengarang
        )

        if not hasil:
            return jsonify({
                "message": "Gagal menambahkan buku"
            }), 400

        return jsonify({
            "message": "Buku berhasil ditambahkan"
        }), 201

    except (ValueError, KeyError, TypeError) as error:
        return jsonify({
            "message": str(error)
        }), 400


# PUT: Memperbarui data buku
@book_route.route("/buku/<int:id_buku>", methods=["PUT"])
def update_book(id_buku):

    data = request.get_json(silent=True) or {}

    # Memeriksa apakah buku tersedia
    buku_lama = book_service.getById(id_buku)

    if buku_lama is None:
        return jsonify({
            "message": "Buku tidak ditemukan"
        }), 404

    try:
        # Membuat objek buku tanpa atribut pengarang
        buku_baru = Book(
            id_buku=id_buku,
            judul_buku=data["judul_buku"],
            isbn=data["isbn"],
            penerbit=data["penerbit"],
            tahun_terbit=int(data["tahun_terbit"]),
            jumlah_salinan=int(data["jumlah_salinan"]),
            stok_tersedia=int(data["stok_tersedia"])
        )

        # Membuat daftar pengarang secara terpisah
        daftar_pengarang = buat_daftar_pengarang(
            id_buku,
            data.get("pengarang", "")
        )

        # Memanggil Service untuk memperbarui buku dan pengarang
        hasil = book_service.updateBook(
            id_buku,
            buku_baru,
            daftar_pengarang
        )

        if not hasil:
            return jsonify({
                "message": "Gagal memperbarui buku"
            }), 400

        return jsonify({
            "message": "Buku berhasil diperbarui"
        }), 200

    except (ValueError, KeyError, TypeError) as error:
        return jsonify({
            "message": str(error)
        }), 400


# DELETE: Menghapus buku
@book_route.route("/buku/<int:id_buku>", methods=["DELETE"])
def delete_book(id_buku):

    hasil, pesan = transaction_service.deleteBook(id_buku)

    if not hasil:
        return jsonify({
            "message": pesan
        }), 404

    return jsonify({
        "message": pesan
    }), 200
