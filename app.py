# Mengimpor library yang dibutuhkan
from flask import Flask, render_template, jsonify, request
import sqlite3  # Database SQLite
from openpyxl import Workbook, load_workbook  # Membuat dan membaca file Excel
from openpyxl.styles import Font, PatternFill, Alignment  # Styling Excel
import os  # Mengelola file dan folder

# Membuat aplikasi Flask
app = Flask(__name__)

# ===============================
# KONEKSI DATABASE SQLITE
# ===============================
def get_db():
    # Menghubungkan ke database.db
    conn = sqlite3.connect("database.db")

    # Agar hasil query bisa dipanggil berdasarkan nama kolom
    conn.row_factory = sqlite3.Row

    return conn

# ===============================
# HALAMAN UTAMA
# ===============================
@app.route("/")
def home():

    # Menampilkan halaman index.html
    return render_template("index.html")

# ===============================
# AMBIL DATA PRODUK
# ===============================
@app.route("/produk")
def produk():

    # Membuka koneksi database
    db = get_db()

    # Membuat tabel produk jika belum ada
    db.execute("""
        CREATE TABLE IF NOT EXISTS produk (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT,
            harga TEXT
        )
    """)

    # Mengambil seluruh data produk
    data = db.execute("SELECT * FROM produk").fetchall()

    # Menyimpan perubahan dan menutup koneksi
    db.commit()
    db.close()

    # Mengubah data menjadi format JSON
    return jsonify([dict(row) for row in data])

# ===============================
# SIMPAN PESANAN
# ===============================
@app.route("/pesan", methods=["POST"])
def simpan_pesanan():

    try:

        # Mengambil data JSON dari frontend
        data = request.get_json()

        print("DATA MASUK:", data)

        # ======================
        # AMBIL DATA FORM
        # ======================

        # Mengambil data dari JSON
        nama = data.get("nama")
        jenis = data.get("jenis")
        alamat = data.get("alamat")
        nohp = data.get("nohp")
        metode = data.get("metode")
        hari = data.get("hari")
        tanggal = data.get("tanggal")
        jam = data.get("jam")
        harga = data.get("harga")
        request_tambahan = data.get("request")

        # ======================
        # DATABASE SQLITE
        # ======================

        db = get_db()

        # Membuat tabel pesanan jika belum ada
        db.execute("""
            CREATE TABLE IF NOT EXISTS pesanan (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                nama TEXT,
                jenis TEXT,
                alamat TEXT,
                nohp TEXT,
                metode TEXT,
                hari TEXT,
                tanggal TEXT,
                jam TEXT,
                harga TEXT,
                request_tambahan TEXT
            )
        """)

        # Menyimpan data pesanan ke database
        db.execute("""
            INSERT INTO pesanan
            (
                nama,
                jenis,
                alamat,
                nohp,
                metode,
                hari,
                tanggal,
                jam,
                harga,
                request_tambahan
            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (

            nama,
            jenis,
            alamat,
            nohp,
            metode,
            hari,
            tanggal,
            jam,
            harga,
            request_tambahan
        ))

        # Menyimpan perubahan ke database
        db.commit()

        # Menutup koneksi database
        db.close()

        # ======================
        # EXCEL
        # ======================

        # Menentukan lokasi file Excel
        file = os.path.join(os.getcwd(), "pesanan.xlsx")

        # Jika file belum ada
        if not os.path.exists(file):

            # Membuat workbook Excel baru
            wb = Workbook()
            ws = wb.active

            # Memberi nama sheet
            ws.title = "Data Pesanan"

            # Membuat header kolom
            headers = [
                "Nama",
                "Jenis Pesanan",
                "Alamat",
                "No HP",
                "Metode",
                "Hari",
                "Tanggal",
                "Jam",
                "Harga",
                "Request Tambahan"
            ]

            # Menambahkan header ke Excel
            ws.append(headers)

            # Styling header Excel
            for cell in ws[1]:

                # Tulisan tebal warna putih
                cell.font = Font(
                    bold=True,
                    color="FFFFFF"
                )

                # Warna background pink
                cell.fill = PatternFill(
                    start_color="D63384",
                    end_color="D63384",
                    fill_type="solid"
                )

                # Posisi teks di tengah
                cell.alignment = Alignment(
                    horizontal="center",
                    vertical="center"
                )

            # Mengatur lebar kolom
            ws.column_dimensions['A'].width = 25
            ws.column_dimensions['B'].width = 25
            ws.column_dimensions['C'].width = 35
            ws.column_dimensions['D'].width = 18
            ws.column_dimensions['E'].width = 15
            ws.column_dimensions['F'].width = 15
            ws.column_dimensions['G'].width = 18
            ws.column_dimensions['H'].width = 15
            ws.column_dimensions['I'].width = 18
            ws.column_dimensions['J'].width = 35

        else:

            # Membuka file Excel yang sudah ada
            wb = load_workbook(file)
            ws = wb.active

        # Menambahkan data pesanan ke Excel
        ws.append([
            nama,
            jenis,
            alamat,
            nohp,
            metode,
            hari,
            tanggal,
            jam,
            harga,
            request_tambahan
        ])

        # Menyimpan file Excel
        wb.save(file)

        # Mengirim respon berhasil
        return jsonify({
            "status": "success",
            "message": "Pesanan berhasil disimpan"
        })

    except Exception as e:

        # Menampilkan error pada terminal
        print("ERROR:", e)

        # Mengirim respon error
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

# ===============================
# MENJALANKAN SERVER
# ===============================
if __name__ == "__main__":

    # Menjalankan Flask dalam mode debug
    app.run(debug=True)