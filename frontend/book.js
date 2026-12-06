// Mengambil elemen HTML
const daftarBuku = document.getElementById("daftar-buku");

const searching = document.getElementById("cari-buku");
const filterStok = document.getElementById("filter-buku");
const sorting = document.getElementById("pengurutan-buku");

const pageNumber = document.getElementById("nomor-halaman-book");
const btnPrev = document.getElementById("btn-sebelumnya-book");
const btnNext = document.getElementById("btn-berikutnya-book");

const formBook = document.getElementById("form-buku");
const formDataBuku = document.getElementById("form-data-buku");
const judulForm = document.getElementById("judul-form");

const btnAddBook = document.getElementById("btn-tambah-buku");
const btnCancelBook = document.getElementById("btn-batal-buku");

//varibel
let idEdit = null;
let activePage = 1;
let totalPage = 1;
let dataPerPage = 10;

//function
function reloadTable(){
    showBook(searching.value.trim(), filterStok.value, sorting.value);
}

function updatePagination(){
    pageNumber.textContent = `${activePage} / ${totalPage}`;
    btnPrev.disabled = activePage <= 1;
    btnNext.disabled = activePage >= totalPage; 
}

async function showBook(search = "", filter = "Semua Stok", sorting = "judul-asc") {
    try {
        
        const response = await fetch(
              `http://localhost:3000/buku?page=${activePage}&search=${encodeURIComponent(search)}&filter=${encodeURIComponent(filter)}&sorting=${encodeURIComponent(sorting)}`
            )

        if (!response.ok) {
            throw new Error("Gagal mengambil data buku dari server");
        }

        const hasil = await response.json();
        const buku = hasil.data;
        totalPage = hasil.totalPages;

        if(activePage > totalPage){
            activePage = totalPage;
            return showBook(search, filter, sorting);
        }

        updatePagination();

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
                <td>${index + 1}</td>
                <td>${item.judul_buku ?? "-"}</td>
                <td>${item.isbn ?? "-"}</td>
                <td>${item.pengarang ?? "-"}</td>
                <td>${item.penerbit ?? "-"}</td>
                <td>${item.tahun_terbit ?? "-"}</td>
                <td>${item.jumlah_salinan ?? 0}</td>
                <td>${item.stok_tersedia ?? 0}</td>
                <td>
                    <button type="button" class="btn-edit-buku"  data-id="${item.id_buku}" title="Edit Buku">
                            <i class="fa-solid fa-pen-to-square"></i>
                    </button>

                    <button type="button" class="btn-hapus-buku" data-id ="${item.id_buku}" title="Hapus Buku">
                            <i class="fa-solid fa-trash"></i>
                    </button>
                </td>
            `;

            daftarBuku.appendChild(baris);
        });

    } catch (error) {
        console.error("Error menampilkan buku:", error);

        daftarBuku.innerHTML = `
            <tr>
                <td colspan="9">Gagal memuat data buku.</td>
            </tr>
        `;
    }
};

async function saveBook(event) {
    event.preventDefault();

    const bookValue = {
        judul_buku: document.getElementById("judul-buku").value.trim() || "-",
        isbn: document.getElementById("isbn").value.trim(),
        pengarang: document.getElementById("pengarang").value.trim() || null,
        penerbit: document.getElementById("penerbit").value.trim() || null,
        tahun_terbit: document.getElementById("tahun-terbit").value || null,
        jumlah_salinan: Number (document.getElementById("jumlah-salinan").value || 0),
        stok_tersedia: Number (document.getElementById("stok-tersedia").value || 0)
    };

    const isEdit = idEdit !==null;
    const url = isEdit ? `http://localhost:3000/buku/${idEdit}` : `http://localhost:3000/buku`;

    try {
        
        const response = await fetch (url, {
            method: isEdit ? "PUT" : "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(bookValue)
        });

        const results = await response.json();
        

        if(!response.ok){
            if(response.status === 409){
                alert(results.message);
                document.getElementById("isbn").focus();
                return;
            }

            if(response.status === 400){
                alert(results.message);
                document.getElementById("stok-tersedia").focus();
                return;
            }

            throw new Error(results.message || "Gagal menambahkan buku.");
        }

        alert("Buku Berhasil Ditambahkan");
        formDataBuku.reset();
        formBook.hidden = true;

        showBook(
            searching.value.trim(),
            filterStok.value,
            sorting.value
        );

    } catch (error) {
        console.error(error);
        alert("Gagal menyimpan buku: " + error.message);
    }
};


function openAddForm(){
    idEdit = null;
    formDataBuku.reset();
    judulForm.textContent = "Tambah Buku";
    formBook.hidden = false;
};

async function deleteBook(idDelete){
    
    const validation = confirm("Yakin ingin menghapus buku ini?");
    if(!validation){
        return;
    }
    
    try {
        const url = `http://localhost:3000/buku/${idDelete}`
        
        const response = await fetch(url, {
            method: "DELETE"
        });

        const results = await response.json();

        if(!response.ok){
            throw new Error(results.message || "Gagal menambahkan buku.");
        }

        alert(results.message);
        showBook(searching.value.trim(), filterStok.value, sorting.value);
        
    } catch (error) {
        console.error(error);
        alert("Gagal menghapus buku: " + error.message);
    }
}

async function openEditForm(id) {
    
    try {
        const response = await fetch(`http://localhost:3000/buku/${id}`);
        if (!response.ok) throw new Error("Gagal mengambil data buku");

        const buku = await response.json();

        idEdit = id;
        judulForm.textContent = "Edit Buku";

        document.getElementById("judul-buku").value = buku.judul_buku ?? "";
        document.getElementById("isbn").value = buku.isbn ?? "";
        document.getElementById("pengarang").value = buku.pengarang ?? "";
        document.getElementById("penerbit").value = buku.penerbit ?? "";
        document.getElementById("tahun-terbit").value = buku.tahun_terbit ?? "";
        document.getElementById("jumlah-salinan").value = buku.jumlah_salinan ?? 0;
        document.getElementById("stok-tersedia").value = buku.stok_tersedia ?? 0;

        formBook.hidden = false;

    } catch (error) {
        console.error(error);
        alert(error.message);
    }
};

function closeForm(){
    idEdit = null;
    formDataBuku.reset();
    judulForm.textContent = "Tambah Buku";
    formBook.hidden = true;
};

function tampilkanTanggalSekarang() {
    const sekarang = new Date();

    const formatTanggal = sekarang.toLocaleDateString("id-ID", {
        day: "2-digit",
        month: "2-digit",
        year: "numeric"
    });

    document.getElementById("tanggal-sekarang").textContent = formatTanggal;
}


// KEY

//tools
searching.addEventListener("input", () => {
    showBook(searching.value.trim(), filterStok.value, sorting.value);
});

filterStok.addEventListener("change", () =>{
    showBook(searching.value.trim(), filterStok.value, sorting.value);
});

sorting.addEventListener("change", () =>{
    showBook(searching.value.trim(), filterStok.value, sorting.value);
});


//add book
btnAddBook.addEventListener("click", openAddForm);

btnCancelBook.addEventListener("click", closeForm);

formBook.addEventListener("click", (event) => {
    if (event.target === formBook && formBook.hidden == false) {
       closeForm();
    }
});

//save book
formDataBuku.addEventListener("submit", saveBook);

//aksi
daftarBuku.addEventListener("click", (event) => {
    const btnEdit = event.target.closest(".btn-edit-buku");
    if (btnEdit) {
        openEditForm(btnEdit.dataset.id);
    }
});

daftarBuku.addEventListener("click", (event) => {
    const btnDelete = event.target.closest(".btn-hapus-buku");
    if (btnDelete) {
        deleteBook(btnDelete.dataset.id);
    }
});

//pagination
btnPrev.addEventListener("click", () => {
    if (activePage > 1) {
        activePage--;
        reloadTable();
    }
});

btnNext.addEventListener("click", () => {
    if (activePage < totalPage) {
        activePage++;
        reloadTable();
    }
});


//CALL
showBook();
tampilkanTanggalSekarang();