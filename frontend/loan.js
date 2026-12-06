// VARIABEL
const btnCariMember = document.getElementById("btn-cari-member")
const btnCariBuku = document.getElementById("btn-cari-buku");

const modalMember = document.getElementById("modal-member");
const modalBuku = document.getElementById("modal-buku");

const daftarBuku = document.getElementById("daftar-buku-modal");
const daftarAnggota = document.getElementById("daftar-member");
const daftarPeminjaman = document.getElementById("daftar-peminjaman");

const infoPaginationBuku = document.getElementById("info-pagination-buku");
const infoPaginationMember = document.getElementById("info-pagination-member");

const pageNumberBuku = document.getElementById("nomor-halaman-buku");
const btnPrevBuku = document.getElementById("btn-sebelumnya-buku");
const btnNextBuku = document.getElementById("btn-berikutnya-buku");

const pageNumberMember = document.getElementById("nomor-halaman-member");
const btnPrevMember = document.getElementById("btn-sebelumnya-member");
const btnNextMember = document.getElementById("btn-berikutnya-member");

const searchMember = document.getElementById("input-cari-member");
const searchBuku = document.getElementById("input-cari-buku");
const searchLoan = document.getElementById("cari-peminjaman");

const infoPaginationLoan = document.getElementById("nomor-halaman-loan");
const btnPrevLoan = document.getElementById("btn-sebelumnya-loan");
const btnNextLoan = document.getElementById("btn-berikutnya-loan");

const filterPeminjaman = document.getElementById("filter-peminjaman");

const btnTambahPeminjaman = document.getElementById("btn-buat-peminjaman");

let activePageBuku = 1;
let totalPageBuku = 1;


let activePageMember = 1;
let totalPageMember = 1;

let activePagePeminjaman = 1;
let totalPagePeminjaman = 1;

let idBook = null;
let idMember = null;

// Function
async function showBook(search = "", filter = "Semua Stok", sorting = "judul-asc", dataPerPage = 7) {
    try {
        
        const response = await fetch(
              `http://localhost:3000/buku?page=${activePageBuku}&search=${encodeURIComponent(search)}&filter=${encodeURIComponent(filter)}&sorting=${encodeURIComponent(sorting)}&data_per_page=${encodeURIComponent(dataPerPage)}`
            )

        if (!response.ok) {
            throw new Error("Gagal mengambil data buku dari server");
        }

        const hasil = await response.json();
        const buku = hasil.data;

        totalPageBuku = hasil.totalPages;

        updatePaginationBuku();

        daftarBuku.innerHTML = "";

        if(buku.length === 0){
            daftarBuku.innerHTML = `
                <tr>
                    <td colspan="9">Belum ada data buku.</td>
                </tr>
            `;

            return;
        }

        buku.forEach((item, index) => {
            const baris = document.createElement("tr");

            baris.innerHTML = `
                <td>${item.isbn ?? "-"}</td>
                <td>${item.judul_buku ?? "-"}</td>
                <td>${item.pengarang ?? "-"}</td>
                <td>${item.stok_tersedia ?? 0}</td>
                <td>
                    <button type="button" class="btn-pilih-buku" data-id ="${item.id_buku}" title="Pilih Buku">
                            <i class="fa-solid fa-plus"></i>
                    </button>
                </td>
            `;

            daftarBuku.appendChild(baris);
        });

        infoPaginationBuku.textContent = `Menampilkan ${buku.length} buku`;

    } catch (error) {
        console.error("Error menampilkan buku:", error);

        daftarBuku.innerHTML = `
            <tr>
                <td colspan="9">Gagal memuat data buku.</td>
            </tr>
        `;
    }
};


function updatePaginationBuku() {
    pageNumberBuku.textContent = `${activePageBuku} / ${totalPageBuku}`;

    btnPrevBuku.disabled = activePageBuku <= 1;
    btnNextBuku.disabled = activePageBuku >= totalPageBuku;
}

async function getBook(id){

    try {
        const response = await fetch(`http://localhost:3000/buku/${id}`);
        if (!response.ok) throw new Error("Gagal mengambil data buku");

        const buku = await response.json();
        
        idBook = id;

        document.getElementById("judul-buku").textContent = buku.judul_buku ?? "-";
        document.getElementById("pengarang-buku").textContent = buku.pengarang ?? "-";
        document.getElementById("stok-buku").textContent = buku.stok_tersedia ?? "-";


    } catch (error) {
        console.error(error);
        alert(error.message);
    }
}

async function showMember(search = "", filter = "semua", sorting = "nomor-asc", dataPerPage = 7) {
    
    try {
        const response = await fetch(
            `http://localhost:3000/anggota?page=${activePageMember}&search=${encodeURIComponent(search)}&filter=${encodeURIComponent(filter)}&sorting=${encodeURIComponent(sorting)}&data_per_page=${encodeURIComponent(dataPerPage)}`
        )

        if(!response.ok){
            throw new Error("Gagal mengambil data anggota");
        }

        const hasil = await response.json();
        const member = hasil.data;
        totalPageMember = hasil.totalPages;

        updatePaginationMember();

        daftarAnggota.innerHTML = "";
        if(member.length === 0){

            daftarAnggota.innerHTML = `
                <tr>
                    <td colspan="9">Belum ada data anggota.</td>
                </tr>
            `;

            return;
        }

        member.forEach((item, index) => {
            
            const row = document.createElement("tr");
            const statusAktif = item.status_keaktifan == 1 ? "Aktif" : "Tidak Aktif";

            row.innerHTML = `
                <td> ${item.nomor_anggota ?? "-"}</td>
                <td> ${item.nama_anggota ?? "-"}</td>
                <td> ${statusAktif}</td>
                <td>
                    <button type="button" class="btn-pilih-member" data-id ="${item.id_anggota}" title="Pilih Member">
                            <i class="fa-solid fa-plus"></i>
                    </button>
                </td>
            `;

            daftarAnggota.appendChild(row);
        });

        infoPaginationMember.textContent = `Menampilkan ${member.length} Member`;

    } catch (err) {
        console.error(err);

        daftarAnggota.innerHTML = `
             <tr>
                <td colspan="4">Belum ada data anggota.</td>
            </tr>
        `
    }

}

function updatePaginationMember() {
    pageNumberMember.textContent = `${activePageMember} / ${totalPageMember}`;

    btnPrevMember.disabled = activePageMember <= 1;
    btnNextMember.disabled = activePageMember >= totalPageMember;
}

async function getMember(id){

    try {
        const response = await fetch(`http://localhost:3000/anggota/${id}`);
        if (!response.ok) throw new Error("Gagal mengambil data member");

        const member = await response.json();
        
        idMember = id;

        document.getElementById("nama-member").textContent = member.nama_anggota ?? "-";
        document.getElementById("nomor-member").textContent = member.nomor_anggota ?? "-";
        document.getElementById("status-member").textContent = member.statusAktif == 1 ? "Aktif" : "Tidak Aktif";


    } catch (error) {
        console.error(error);
        alert(error.message);
    }
}

async function showLoan(search = "", filter = "Semua Status", dataPerPage = 7) {
    
    try {

        const response = await fetch(
            `http://localhost:3000/peminjaman?page=${activePagePeminjaman}&search=${encodeURIComponent(search)}&filter=${encodeURIComponent(filter)}&data_per_page=${encodeURIComponent(dataPerPage)}`
        )

        if(!response.ok){
            throw new Error("Gagal mengambil data peminjaman");
        }

        const hasil = await response.json();
        const peminjaman = hasil.data;
        totalPagePeminjaman = hasil.totalPages;

        updatePaginationLoan();

        daftarPeminjaman.innerHTML = "";

        if(peminjaman.length === 0){
            daftarPeminjaman.innerHTML = `
                <tr>
                    <td colspan="9">Belum ada data Peminjaman.</td>
                </tr>
            `;

            return;
        }

        peminjaman.forEach((item, index) => {
            
            const row = document.createElement("tr");

            row.innerHTML = `
                <td>${index + 1}</td>
                <td> ${item.nama_anggota?? "-"}</td>
                <td> ${item.judul_buku ?? "-"}</td>
                <td> ${item.tanggal_pinjam}</td>
                <td> ${item.tanggal_batas_kembali}</td>
                <td>
                    <span class="status-peminjaman status-${item.status_peminjaman.toLowerCase()}">
                        ${item.status_peminjaman}
                    </span>
                </td>
                <td>
                    <button type="button" class="btn-hapus-peminjaman" data-id ="${item.id_peminjaman}" title="Hapus Peminjaman">
                            <i class="fa-solid fa-trash"></i>
                    </button>
                </td>
            `;

            daftarPeminjaman.appendChild(row);
        });
        
    } catch (error) {
        console.error(error);
        console.error("Error menampilkan peminjaman:", error);

        daftarAnggota.innerHTML = `
             <tr>
                <td colspan="7">Belum ada data peminjaman.</td>
            </tr>
        `
    }
}

function updatePaginationLoan(){

    infoPaginationLoan.textContent = `${activePagePeminjaman} / ${totalPagePeminjaman}`;
    btnPrevLoan.disabled = activePagePeminjaman <= 1;
    btnNextLoan.disabled = activePagePeminjaman >= totalPagePeminjaman;
}

function isiTanggalPeminjaman(){

    const hariIni = new Date();

    const batasPengembalian = new Date(hariIni);
    batasPengembalian.setDate(hariIni.getDate() + 7);

        const formatTanggal = (tanggal) => {
        const tahun = tanggal.getFullYear();
        const bulan = String(tanggal.getMonth() + 1).padStart(2, "0");
        const hari = String(tanggal.getDate()).padStart(2, "0");

        return `${tahun}-${bulan}-${hari}`;
    };

    document.getElementById("tanggal-pinjam").value = formatTanggal(hariIni);

    document.getElementById("tanggal-kembali").value = formatTanggal(batasPengembalian);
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

async function savePeminjaman() {
    if (!idMember) {
        alert("Silakan pilih anggota terlebih dahulu.");
        return false;
    }

    if (!idBook) {
        alert("Silakan pilih buku terlebih dahulu.");
        return false;
    }

    console.log(idMember);
    console.log(idBook);
    
    const loanValue = {
        id_anggota: idMember,
        id_buku: idBook,
        tanggal_pinjam: document.getElementById("tanggal-pinjam").value,
        tanggal_batas_kembali: document.getElementById("tanggal-kembali").value,
        status_peminjaman: "Dipinjam"
    };

    if (!loanValue.tanggal_pinjam || !loanValue.tanggal_batas_kembali) {
        alert("Tanggal peminjaman tidak boleh kosong.");
        return false;
    }

    try {
        const response = await fetch("http://localhost:3000/peminjaman", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(loanValue)
        });

        const results = await response.json();

        if (!response.ok) {
            throw new Error(results.message || "Gagal menambahkan peminjaman.");
        }

        alert("Peminjaman berhasil dibuat!");
        return true;

    } catch (error) {
        console.error("Error menyimpan peminjaman:", error);
        alert("Gagal menyimpan peminjaman: " + error.message);
        return false;
    }
}

// Tampilkan langsung saat halaman dibuka
tampilkanTanggalSekarang();

// Periksa setiap 1 menit apakah tanggal sudah berganti
setInterval(() => {
    tampilkanTanggalSekarang();
}, 60000);


//Hapus Peminjaman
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

        showLoan(searchLoan.value.trim(), filterPeminjaman.value);

    } catch (error) {

        console.error("Error menghapus peminjaman:", error);
        alert(error.message);
    }
}

// EVENT

//Pagination
btnPrevBuku.addEventListener("click", () => {
    if (activePageBuku > 1) {
        activePageBuku--;
        showBook();
    }
});

btnNextBuku.addEventListener("click", () => {
    if (activePageBuku < totalPageBuku) {
        activePageBuku++;
        showBook();
    }
});


btnPrevMember.addEventListener("click", () => {
    if (activePageMember > 1) {
        activePageMember--;
        showMember();
    }
});

btnNextMember.addEventListener("click", () => {
    if (activePageMember < totalPageMember) {
        activePageMember++;
        showMember();
    }
});

btnNextLoan.addEventListener("click", () => {
    if (activePagePeminjaman < totalPagePeminjaman) {
        activePagePeminjaman ++;
        showLoan(searchLoan.value.trim(), filterPeminjaman.value);
    }
});

btnPrevLoan.addEventListener("click", () =>{
    if (activePagePeminjaman > 1){
        activePagePeminjaman --;
        showLoan(searchLoan.value.trim(), filterPeminjaman.value);
    }
})

// Buka modal anggota
btnCariMember.addEventListener("click", function () {
    modalMember.classList.add("active");
    activePageMember = 1;
    showMember();
});


// Buka modal buku
btnCariBuku.addEventListener("click", function () {
    modalBuku.classList.add("active");
    activePageBuku = 1;
    showBook();
});

const tutupModalMember = document.getElementById("tutup-modal-member");
const tutupModalBuku = document.getElementById("tutup-modal-buku");

// Tutup modal anggota
tutupModalMember.addEventListener("click", function () {
    modalMember.classList.remove("active");
    searchMember.value = "";
    activePageMember = 1;
});

// Tutup modal buku
tutupModalBuku.addEventListener("click", function () {
    modalBuku.classList.remove("active");
    searchBuku.value = "";
    activePageBuku = 1;
});

modalMember.addEventListener("click", function (event) {
    if (event.target === modalMember) {
        modalMember.classList.remove("active");
        searchMember.value = "";
        activePageMember = 1;
    }
});

// Tutup modal buku ketika background diklik
modalBuku.addEventListener("click", function (event) {
    if (event.target === modalBuku) {
        modalBuku.classList.remove("active");
        searchBuku.value = "";
        activePageBuku = 1;
    }
});

// pilih buku
daftarBuku.addEventListener("click", (event) => {
    const btnPilihBuku = event.target.closest(".btn-pilih-buku");
    if(btnPilihBuku){
        getBook(btnPilihBuku.dataset.id);
        modalBuku.classList.remove("active");
    }
});

// pilih member
daftarAnggota.addEventListener("click", (event) => {
    const btnPilihMember = event.target.closest(".btn-pilih-member");
    if(btnPilihMember){
        getMember(btnPilihMember.dataset.id);
        modalMember.classList.remove("active");
    }
});

// cari member
searchMember.addEventListener("input", () => {
    showMember(searchMember.value.trim());
});

//cari buku
searchBuku.addEventListener("input", () => {
    showBook(searchBuku.value.trim());
});


//cari peminjaman
searchLoan.addEventListener("input", () => {
    showLoan(searchLoan.value.trim());
} )

//filter peminjaman
filterPeminjaman.addEventListener("change", () => {
    showLoan(searchLoan.value.trim(), filterPeminjaman.value);
})

//tambah peminajaman
btnTambahPeminjaman.addEventListener("click", async (event)=>{
    event.preventDefault();

    const berhasil = await savePeminjaman();

    if (berhasil) {
        activePagePeminjaman = 1;
        showLoan();
    }
})

// Hapus Peminjaman
daftarPeminjaman.addEventListener("click", (event) => {

    const btnHapus = event.target.closest(".btn-hapus-peminjaman");

    if (btnHapus) {
        const id = btnHapus.dataset.id;
        deleteLoan(id);
    }

});

//call
showLoan();
isiTanggalPeminjaman();
tampilkanTanggalSekarang();
