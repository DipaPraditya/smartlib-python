from flask import Flask
from flask_cors import CORS

from routes.book_route import book_route
from routes.member_route import member_route
from routes.loan_route import loan_route
from routes.return_route import return_route
from routes.dashboard_route import dashboard_route

app = Flask(__name__)
CORS(app)

# Mendaftarkan route buku
app.register_blueprint(book_route)

#Mendaftarkan route anggota
app.register_blueprint(member_route)

#Mendaftarkan route peminjaman
app.register_blueprint(loan_route)

#Mendaftarkan route pengembalian
app.register_blueprint(return_route)

#Mendaftarkan route dashboard
app.register_blueprint(dashboard_route)

if __name__ == "__main__":
    app.run(debug=True, port=3000)