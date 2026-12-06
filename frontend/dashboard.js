// Mengambil elemen statistik
const totalAnggota = document.getElementById("total-anggota");
const totalBuku = document.getElementById("total-buku");
const totalPeminjaman = document.getElementById("total-peminjaman");
const totalPengembalian = document.getElementById("total-pengembalian");

// Mengambil elemen tanggal
const tanggalSekarang = document.getElementById("tanggal-sekarang");


// Menampilkan statistik dashboard
async function tampilkanStatistik() {

    try {

        const response = await fetch(
            "http://localhost:3000/dashboard/statistik"
        );

        if (!response.ok) {
            throw new Error("Gagal mengambil statistik dashboard.");
        }

        const hasil = await response.json();

        totalAnggota.textContent = hasil.total_anggota;
        totalBuku.textContent = hasil.total_buku;
        totalPeminjaman.textContent = hasil.total_peminjaman;
        totalPengembalian.textContent = hasil.total_pengembalian;

    } catch (error) {

        console.error("Error statistik:", error);

    }
}


// Menampilkan tanggal sekarang
function tampilkanTanggal() {

    const sekarang = new Date();

    tanggalSekarang.textContent = sekarang.toLocaleDateString(
        "id-ID",
        {
            day: "2-digit",
            month: "long",
            year: "numeric"
        }
    );
}

// Mengambil dan menampilkan buku terpopuler
async function tampilkanBukuTerpopuler() {

    const daftarBuku = document.getElementById("daftar-buku");

    try {

        const response = await fetch(
            "http://localhost:3000/dashboard/buku-terpopuler"
        );

        if (!response.ok) {
            throw new Error("Gagal mengambil data buku terpopuler.");
        }

        const hasil = await response.json();

        daftarBuku.innerHTML = "";

        // Jika belum ada data peminjaman
        if (hasil.data.length === 0) {

            daftarBuku.innerHTML = `
                <p>Belum ada data peminjaman buku.</p>
            `;

            return;
        }

        // Mengambil jumlah peminjaman tertinggi
        const jumlahTertinggi = hasil.data[0].jumlah_dipinjam;

        // Menampilkan setiap buku
        hasil.data.forEach((buku, index) => {

            const persentase = jumlahTertinggi > 0
                ? (buku.jumlah_dipinjam / jumlahTertinggi) * 100
                : 0;

            const item = document.createElement("div");

            item.className = "item-buku";

            item.innerHTML = `
                <div class="info-buku">

                    <div class="peringkat">${index + 1}</div>

                    <div class="detail-buku">
                        <h3>${buku.judul_buku}</h3>
                        <p>${buku.jumlah_dipinjam} kali dipinjam</p>
                    </div>

                </div>

                <div class="bar">
                    <div class="isi-bar"
                         style="width: ${persentase}%;">
                    </div>
                </div>
            `;

            daftarBuku.appendChild(item);

        });

    } catch (error) {

        console.error("Error buku terpopuler:", error);

        daftarBuku.innerHTML = `
            <p>Gagal memuat buku terpopuler.</p>
        `;

    }
}

// Menampilkan aktivitas terbaru pada dashboard
async function tampilkanAktivitasTerbaru() {

    const daftarAktivitas = document.getElementById(
        "daftar-aktivitas"
    );

    try {

        const response = await fetch(
            "http://localhost:3000/dashboard/aktivitas-terbaru"
        );

        if (!response.ok) {
            throw new Error("Gagal mengambil aktivitas terbaru.");
        }

        const hasil = await response.json();

        // Mengosongkan isi tabel
        daftarAktivitas.innerHTML = "";

        // Jika belum ada aktivitas
        if (hasil.data.length === 0) {
            daftarAktivitas.innerHTML = `
                <tr>
                    <td colspan="4">Belum ada aktivitas.</td>
                </tr>
            `;
            return;
        }

        // Menampilkan setiap aktivitas
        hasil.data.forEach(aktivitas => {

            const baris = document.createElement("tr");

            baris.innerHTML = `
                <td>${aktivitas.jenis_aktivitas}</td>
                <td>${aktivitas.nama_anggota}</td>
                <td>${aktivitas.judul_buku}</td>
                <td>${aktivitas.tanggal_aktivitas}</td>
            `;

            daftarAktivitas.appendChild(baris);
        });

    } catch (error) {

        console.error("Error aktivitas terbaru:", error);

        daftarAktivitas.innerHTML = `
            <tr>
                <td colspan="4">Gagal memuat aktivitas.</td>
            </tr>
        `;
    }
}

// Menampilkan grafik transaksi 6 bulan terakhir
async function tampilkanGrafikTransaksi() {

    const canvas = document.getElementById("grafik-transaksi");

    try {

        const response = await fetch(
            "http://localhost:3000/dashboard/statistik-bulanan"
        );

        if (!response.ok) {
            throw new Error("Gagal mengambil statistik bulanan.");
        }

        const hasil = await response.json();

        // Membuat grafik
        new Chart(canvas, {

            type: "bar",

            data: {
                labels: hasil.bulan,

                datasets: [
                    {
                        label: "Peminjaman",
                        data: hasil.peminjaman,
                        backgroundColor: "#16A085"
                    },
                    {
                        label: "Pengembalian",
                        data: hasil.pengembalian,
                        backgroundColor: "#f39c12"
                    }
                ]
            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                plugins: {
                    legend: {
                        position: "top"
                    }
                },

                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0
                        }
                    }
                }
            }
        });

    } catch (error) {

        console.error("Error grafik transaksi:", error);
    }
}

// Menjalankan fungsi ketika halaman dibuka
tampilkanStatistik();
tampilkanTanggal();
tampilkanBukuTerpopuler();
tampilkanAktivitasTerbaru();
tampilkanGrafikTransaksi();