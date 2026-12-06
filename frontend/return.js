const daftarPengembalian = document.getElementById("daftar-transaksi");

const infoPaginationReturn = document.getElementById("info-pagination");
const btnPrevReturn = document.getElementById("btn-sebelumnya");
const btnNextReturn = document.getElementById("btn-berikutnya");

const search = document.getElementById("cari-transaksi");
const filter = document.getElementById("filter-transaksi");

const tabPeminjaman = document.getElementById("tab-peminjaman");
const tabPengembalian = document.getElementById("tab-pengembalian");

const headPeminjaman = document.getElementById("head-tabel-peminjaman");
const headPengembalian = document.getElementById("head-tabel-pengembalian");

const judulTabel = document.getElementById("judul-tabel");
const jumlahData = document.getElementById("jumlah-data");

const emptySelection = document.getElementById("empty-selection");
const returnInformation = document.getElementById("return-information");
const paymentInformation = document.getElementById("payment-information");

const namaAnggota = document.getElementById("nama-anggota");
const nomorAnggota = document.getElementById("nomor-anggota");

const judulBuku = document.getElementById("judul-buku");
const isbnBuku = document.getElementById("isbn-buku");

const tanggalPinjam = document.getElementById("tanggal-pinjam");
const tanggalBatasKembali = document.getElementById("tanggal-batas-kembali");
const tanggalKembaliAktual = document.getElementById("tanggal-kembali-aktual");
const jumlahHariTerlambat = document.getElementById("jumlah-hari-terlambat");
const dendaTerlambat = document.getElementById("denda-terlambat");

const detailTotalDenda = document.getElementById("detail-total-denda");
const detailStatusPembayaran = document.getElementById("detail-status-pembayaran");
const btnSimpanPembayaran = document.getElementById("btn-simpan-pembayaran");

const btnProsesPengembalian = document.getElementById("btn-proses-pengembalian");
const statusPembayaran = document.getElementById("status-pembayaran");


let selectedLoanId = null;

let activePageReturn = 1;
let totalPageReturn = 1;

let modeTabel = "peminjaman";

// Menampilkan data sesuai tab yang dipilih
async function showTables(search = "", filter = "Semua Status", dataPerPage = 7) {

    try {

        let endpoint = "";

        if (modeTabel === "peminjaman") {
            endpoint = "peminjaman-aktif";
        } else {
            endpoint = "pengembalian";
        }

        const response = await fetch(
            `http://localhost:3000/${endpoint}?page=${activePageReturn}&search=${encodeURIComponent(search)}&filter=${encodeURIComponent(filter)}&data_per_page=${dataPerPage}`
        );

        if (!response.ok) {
            throw new Error("Gagal mengambil data transaksi");
        }

        const hasil = await response.json();

        const transaksi = hasil.data ?? hasil;

        totalPageReturn = hasil.totalPages ?? 1;

        updatePaginationReturn();

        daftarPengembalian.innerHTML = "";

        if (transaksi.length === 0) {

            daftarPengembalian.innerHTML = `
                <tr>
                    <td colspan="8">
                        ${modeTabel === "peminjaman"
                            ? "Tidak ada peminjaman aktif."
                            : "Belum ada data pengembalian."}
                    </td>
                </tr>
            `;

            return;
        }

        transaksi.forEach((item, index) => {

            const row = document.createElement("tr");

            if (modeTabel === "peminjaman") {

                row.innerHTML = `
                    <td>${(activePageReturn - 1) * 7 + index + 1}</td>
                    <td>${item.nama_anggota ?? "-"}</td>
                    <td>${item.judul_buku ?? "-"}</td>
                    <td>${item.tanggal_pinjam ?? "-"}</td>
                    <td>${item.tanggal_batas_kembali ?? "-"}</td>
                    <td>${item.status_peminjaman ?? "-"}</td>
                    <td>
                        <button type="button" class="btn-hapus-peminjaman" data-id ="${item.id_peminjaman}" title="Hapus Peminjaman">
                                <i class="fa-solid fa-trash"></i>
                        </button>
                    </td>
                `;

            } else {

                row.innerHTML = `
                    <td>${(activePageReturn - 1) * 7 + index + 1}</td>
                    <td>${item.nama_anggota ?? "-"}</td>
                    <td>${item.judul_buku ?? "-"}</td>
                    <td>${item.tanggal_kembali_aktual ?? "-"}</td>
                    <td>${item.jumlah_hari_terlambat ?? 0} hari</td>
                    <td>${formatRupiah(item.denda_terlambat ?? 0)}</td>
                    <td>${item.status_pembayaran_denda ?? "-"}</td>
                    <td>
                        <button type="button" class="btn-hapus-pengembalian" data-id ="${item.id_pengembalian}" title="Hapus Pengembalian">
                            <i class="fa-solid fa-trash"></i>
                        </button>
                    </td>
                `;
            }

            if (modeTabel === "peminjaman") {

                row.style.cursor = "pointer";

                row.addEventListener("click", () => {
                    tampilkanInformasiPeminjaman(item);
                });
            }else {

                row.addEventListener("click", () => {
                    tampilkanInformasiPengembalian(item);
                });
            }

            daftarPengembalian.appendChild(row);
        });

    } catch (error) {

        console.error("Error menampilkan transaksi:", error);

        daftarPengembalian.innerHTML = `
            <tr>
                <td colspan="8">Gagal memuat data transaksi.</td>
            </tr>
        `;
    }
}

function aturTabAktif() {

    tabPeminjaman.classList.toggle(
        "active",
        modeTabel === "peminjaman"
    );

    tabPengembalian.classList.toggle(
        "active",
        modeTabel === "pengembalian"
    );
}

function aturTampilanTabel() {

    if (modeTabel === "peminjaman") {

        headPeminjaman.classList.remove("is-hidden");
        headPengembalian.classList.add("is-hidden");

        judulTabel.textContent = "Daftar Peminjaman Aktif";
        jumlahData.textContent = "Peminjaman yang belum dikembalikan";

    } else {

        headPeminjaman.classList.add("is-hidden");
        headPengembalian.classList.remove("is-hidden");

        judulTabel.textContent = "Riwayat Pengembalian";
        jumlahData.textContent = "Seluruh riwayat pengembalian buku";
    }
}

function aturFilterTransaksi() {

    if (modeTabel === "peminjaman") {
        filter.innerHTML = `
            <option value="Semua Status">Semua Status</option>
            <option value="Dipinjam">Dipinjam</option>
            <option value="Terlambat">Terlambat</option>
        `;
    } else {
        filter.innerHTML = `
            <option value="Semua Status">Semua Status</option>
            <option value="Lunas">Lunas</option>
            <option value="Belum Lunas">Belum Lunas</option>
        `;
    }

    filter.value = "Semua Status";
}

function tampilkanInformasiPeminjaman(item) {

    selectedLoanId = item.id_peminjaman;

    // Menyembunyikan kondisi belum memilih
    emptySelection.style.display = "none";

    // Menampilkan informasi peminjaman
    returnInformation.style.display = "block";

    // Menyembunyikan informasi pembayaran
    paymentInformation.style.display = "none";

    // Mengisi identitas anggota
    namaAnggota.textContent = item.nama_anggota ?? "-";
    nomorAnggota.textContent = `Nomor anggota: ${item.nomor_anggota ?? "-"}`;

    // Mengisi identitas buku
    judulBuku.textContent = item.judul_buku ?? "-";
    isbnBuku.textContent = `ISBN: ${item.isbn ?? "-"}`;

    // Mengisi tanggal peminjaman
    tanggalPinjam.value = item.tanggal_pinjam ?? "-";
    tanggalBatasKembali.value = item.tanggal_batas_kembali ?? "-";

    tanggalKembaliAktual.value = tanggalHariIni();
    tampilkanPerhitunganDenda(item);
}

async function prosesPengembalian() {

    if (selectedLoanId === null) {
        alert("Pilih peminjaman terlebih dahulu.");
        return;
    }

    const tanggalAktual = tanggalKembaliAktual.value;

    if (!tanggalAktual) {
        alert("Tanggal kembali aktual harus diisi.");
        return;
    }

    const konfirmasi = confirm(
        "Apakah kamu yakin ingin memproses pengembalian buku ini?"
    );

    if (!konfirmasi) return;

    try {

        const response = await fetch(
            "http://localhost:3000/pengembalian",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    id_peminjaman: selectedLoanId,
                    tanggal_kembali_aktual: tanggalAktual,
                    status_pembayaran_denda: statusPembayaran.value
                })
            }
        );

        const hasil = await response.json();

        if (!response.ok) {
            throw new Error(hasil.message || "Gagal memproses pengembalian.");
        }

        alert(hasil.message || "Pengembalian berhasil diproses.");

        // Reset panel informasi
        selectedLoanId = null;

        emptySelection.style.display = "block";
        returnInformation.style.display = "none";
        paymentInformation.style.display = "none";

        // Perbarui tabel
        activePageReturn = 1;
        showTables(search.value.trim(), filter.value);

    } catch (error) {

        console.error("Error pengembalian:", error);
        alert(error.message);
    }
}

function updatePaginationReturn() {

    infoPaginationReturn.textContent =
        `Halaman ${activePageReturn} / ${totalPageReturn}`;

    btnPrevReturn.disabled = activePageReturn <= 1;
    btnNextReturn.disabled = activePageReturn >= totalPageReturn;
}

function tampilkanInformasiPengembalian(item) {

    // Simpan ID pengembalian yang dipilih
    selectedLoanId = item.id_peminjaman;

    // Sembunyikan kondisi belum memilih
    emptySelection.style.display = "none";

    // Sembunyikan form pengembalian baru
    returnInformation.style.display = "none";

    // Tampilkan informasi pembayaran
    paymentInformation.style.display = "block";

    // Identitas anggota
    namaAnggota.textContent = item.nama_anggota ?? "-";
    nomorAnggota.textContent =
        `Nomor anggota: ${item.nomor_anggota ?? "-"}`;

    // Identitas buku
    judulBuku.textContent = item.judul_buku ?? "-";
    isbnBuku.textContent =
        `ISBN: ${item.isbn ?? "-"}`;

    // Informasi denda
    detailTotalDenda.textContent =
        formatRupiah(item.denda_terlambat ?? 0);

    // Status pembayaran
    detailStatusPembayaran.value =
        item.status_pembayaran_denda ?? "Belum Lunas";
}

function tanggalHariIni() {

    const sekarang = new Date();

    const tahun = sekarang.getFullYear();
    const bulan = String(sekarang.getMonth() + 1).padStart(2, "0");
    const tanggal = String(sekarang.getDate()).padStart(2, "0");

    return `${tahun}-${bulan}-${tanggal}`;
}

async function tampilkanPerhitunganDenda(item) {

    const tanggalAktual = tanggalHariIni();

    tanggalKembaliAktual.value = tanggalAktual;

    try {

        const response = await fetch(
            "http://localhost:3000/hitung-denda",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    id_peminjaman: item.id_peminjaman,
                    tanggal_kembali_aktual: tanggalAktual
                })
            }
        );

        if (!response.ok) {
            throw new Error("Gagal menghitung denda.");
        }

        const hasil = await response.json();

        jumlahHariTerlambat.textContent =
            `${hasil.jumlah_hari_terlambat} hari`;

        dendaTerlambat.textContent =
            formatRupiah(hasil.denda_terlambat);

    } catch (error) {

        console.error(error);

        jumlahHariTerlambat.textContent = "-";
        dendaTerlambat.textContent = "-";
    }
}

function formatRupiah(angka) {

    return new Intl.NumberFormat("id-ID", {
        style: "currency",
        currency: "IDR",
        maximumFractionDigits: 0
    }).format(angka);
}

//Hapus Peminjaman
// Hapus Peminjaman
async function deleteLoan(id) {

    const konfirmasi = confirm(
        "Apakah kamu yakin ingin menghapus data peminjaman ini?"
    );

    if (!konfirmasi) return;

    try {

        const response = await fetch(
            `http://localhost:3000/peminjaman/${id}`,
            {
                method: "DELETE"
            }
        );

        const hasil = await response.json();

        if (!response.ok) {
            throw new Error(
                hasil.message || "Gagal menghapus peminjaman."
            );
        }

        alert(hasil.message || "Peminjaman berhasil dihapus.");

        activePageReturn = 1;
        selectedLoanId = null;

        emptySelection.style.display = "block";
        returnInformation.style.display = "none";
        paymentInformation.style.display = "none";

        showTables(search.value.trim(), filter.value);

    } catch (error) {

        console.error("Error menghapus peminjaman:", error);
        alert(error.message);
    }
}

// Hapus Pengembalian
async function deleteReturn(id) {

    const konfirmasi = confirm(
        "Apakah kamu yakin ingin menghapus data pengembalian ini?"
    );

    if (!konfirmasi) return;

    try {

        const response = await fetch(
            `http://localhost:3000/pengembalian/${id}`,
            {
                method: "DELETE"
            }
        );

        const hasil = await response.json();

        if (!response.ok) {
            throw new Error(
                hasil.message || "Gagal menghapus pengembalian."
            );
        }

        alert(hasil.message || "Pengembalian berhasil dihapus.");

        activePageReturn = 1;
        selectedLoanId = null;

        emptySelection.style.display = "block";
        returnInformation.style.display = "none";
        paymentInformation.style.display = "none";

        showTables(
            search.value.trim(),
            filter.value
        );

    } catch (error) {

        console.error("Error menghapus pengembalian:", error);
        alert(error.message);
    }
}

function tampilkanTanggalSekarang() {
    const sekarang = new Date();

    const formatTanggal = sekarang.toLocaleDateString("id-ID", {
        day: "2-digit",
        month: "2-digit",
        year: "numeric"
    });

    document.getElementById("tanggal-sekarang").textContent = formatTanggal;
}

// EVENT TAB PEMINJAMAN
tabPeminjaman.addEventListener("click", () => {

    modeTabel = "peminjaman";
    activePageReturn = 1;
    selectedLoanId = null;

    aturTabAktif();
    aturFilterTransaksi();
    aturTampilanTabel();

    emptySelection.style.display = "block";
    returnInformation.style.display = "none";
    paymentInformation.style.display = "none";

    showTables(search.value.trim(), filter.value);
});

tabPengembalian.addEventListener("click", () => {

    modeTabel = "pengembalian";
    activePageReturn = 1;
    selectedLoanId = null;

    aturTabAktif();
    aturFilterTransaksi();
    aturTampilanTabel();

    emptySelection.style.display = "block";
    returnInformation.style.display = "none";
    paymentInformation.style.display = "none";

    showTables(search.value.trim(), filter.value);
});

// EVENT PAGINATION
btnPrevReturn.addEventListener("click", () => {

    if (activePageReturn > 1) {

        activePageReturn--;

        showTables(search.value.trim(), filter.value);
    }
});

btnNextReturn.addEventListener("click", () => {

    if (activePageReturn < totalPageReturn) {

        activePageReturn++;

        showTables(search.value.trim(), filter.value);
    }
});

// EVENT SEARCH
search.addEventListener("input", () => {

    activePageReturn = 1;

    showTables(search.value.trim(), filter.value);
});

// EVENT FILTER
filter.addEventListener("change", () => {

    activePageReturn = 1;

    showTables(search.value.trim(), filter.value);
});

//Proses Pengembalian
btnProsesPengembalian.addEventListener("click", prosesPengembalian);

// EVENT HAPUS TRANSAKSI
daftarPengembalian.addEventListener("click", (event) => {

    const btnHapusLoan = event.target.closest(
        ".btn-hapus-peminjaman"
    );

    const btnHapusReturn = event.target.closest(
        ".btn-hapus-pengembalian"
    );

    if (btnHapusLoan) {

        event.stopPropagation();

        const id = btnHapusLoan.dataset.id;

        deleteLoan(id);

    } else if (btnHapusReturn) {

        event.stopPropagation();

        const id = btnHapusReturn.dataset.id;

        deleteReturn(id);
    }

});



// CALL
aturFilterTransaksi();
aturTampilanTabel();
aturTabAktif();
showTables(search.value.trim(), filter.value);
tampilkanTanggalSekarang();