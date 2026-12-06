from flask import Blueprint, jsonify

from dependencies import (
    member_service,
    book_service,
    loan_service,
    return_service,
    transaction_service
)

dashboard_route = Blueprint("dashboard_route", __name__)


@dashboard_route.route("/dashboard/statistik", methods=["GET"])
def get_statistik():

    return jsonify({
        "total_anggota": member_service.getTotal(),
        "total_buku": book_service.getTotal(),
        "total_peminjaman": loan_service.getTotal(),
        "total_pengembalian": return_service.getTotal()
    })

@dashboard_route.route("/dashboard/buku-terpopuler", methods=["GET"])
def get_buku_terpopuler():

    try:
        data = transaction_service.getBukuTerpopuler(3)

        return jsonify({
            "data": data
        }), 200

    except Exception as error:
        return jsonify({
            "message": str(error)
        }), 500

@dashboard_route.route("/dashboard/aktivitas-terbaru", methods = ["GET"])
def get_aktivitas_terbaru():

    try:
        data = transaction_service.getAktivitasTerbaru(3)

        return jsonify({
            "data": data
        }), 200
    
    except Exception as error:
        return jsonify({
            "message": str(error)
        }), 500

@dashboard_route.route("/dashboard/statistik-bulanan", methods=["GET"])
def get_statistik_bulanan():

    try:
        data = transaction_service.getStatistikBulanan()

        return jsonify(data), 200

    except Exception as error:
        return jsonify({
            "message": str(error)
        }), 500