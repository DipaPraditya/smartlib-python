
// tabel
const btnPrev = document.getElementById("btn-sebelumnya-anggota");
const btnNext = document.getElementById("btn-berikutnya-anggota");
const pageNumber = document.getElementById("nomor-halaman-anggota");
const daftarAnggota = document.getElementById("daftar-anggota");

// tools
const search = document.getElementById("cari-anggota");
const filter = document.getElementById("filter-aktif");
const sorting = document.getElementById("pengurutan-anggota");

//add form
const formMember = document.getElementById("form-anggota");
const formDataMember = document.getElementById("form-data-anggota");
const btnAddAnggota = document.getElementById("btn-tambah-anggota");
const btnCancelAnggota = document.getElementById("btn-batal-anggota");
const judulForm = document.getElementById("judul-form");

//variabel
let activePage = 1;
let totalPages = 1;
let totalperPages = 10;

let idEdit = null;

function updatePagination(){
    pageNumber.textContent = `${activePage} / ${totalPages}`;
    btnPrev.disabled = activePage <= 1;
    btnNext.disabled = activePage >= totalPages;
}

function reloadTable(){
    showMembers(search.value.trim(), filter.value, sorting.value);
}

async function showMembers(search = "", filter = "semua", sorting = "nomor-asc") {
    
    try {
        const response = await fetch(
            `http://localhost:3000/anggota?page=${activePage}&search=${encodeURIComponent(search)}&filter=${encodeURIComponent(filter)}&sorting=${encodeURIComponent(sorting)}`
        )

        if(!response.ok){
            throw new Error("Gagal mengambil data anggota");
        }

        const hasil = await response.json();
        const member = hasil.data;
        totalPages = hasil.totalPages;
        
        if(activePage > totalPages){
            activePage = totalPages;
            return showMembers(search, filter, sorting);
        }

        updatePagination();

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
                <td> ${index + 1}</td>
                <td> ${item.nomor_anggota ?? "-"}</td>
                <td> ${item.nama_anggota ?? "-"}</td>
                <td> ${item.email ?? "-"}</td>
                <td> ${item.nomor_telepon ?? "-"}</td>
                <td> ${statusAktif}</td>
                <td>
                    <button type="button" class="btn-edit-anggota"  data-id="${item.id_anggota}" title="Edit Anggota">
                            <i class="fa-solid fa-pen-to-square"></i>
                    </button>

                    <button type="button" class="btn-hapus-anggota" data-id ="${item.id_anggota}" title="Hapus Anggota">
                            <i class="fa-solid fa-trash"></i>
                    </button>
                </td>
            `;

            daftarAnggota.appendChild(row);
        });

    } catch (err) {
        console.error(err);

        daftarAnggota.innerHTML = `
             <tr>
                <td colspan="9">Gagal memuat data anggota.</td>
            </tr>
        `
    }
};

async function saveMember(event){

    event.preventDefault();

    const memberValue = {
        nomor_anggota: document.getElementById("nomor-anggota").value.trim(),
        nama_anggota: document.getElementById("nama-anggota").value.trim() ,
        email: document.getElementById("email").value.trim(),
        nomor_telepon: document.getElementById("nomor-telepon").value.trim(),
        status_keaktifan: Number(document.getElementById("status-aktif").value)
    }

    const isEdit = idEdit !== null;
    const url = idEdit != null ? `http://localhost:3000/anggota/${idEdit}` : `http://localhost:3000/anggota/`;

    try {
        
        const response = await fetch (url, {
            
            method: isEdit ? "PUT" : "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(memberValue)
        });

        const results = await response.json();

        if(!response.ok){

            throw new Error(results.message || "Gagal menambahkan anggota");
            console.log(results.message);
        }

        alert("Anggota Berhasil Diperbarui");
        formDataMember.reset();
        formMember.hidden = true;

        showMembers(search.value.trim(), filter.value, sorting.value);

    } catch (error) {
        console.error(error);
        alert("Gagal menyimpan anggota: " + error.message);
    }
}


function openAddForm(){
    formDataMember.reset();
    formMember.hidden = false;
    judulForm.textContent = "Tambah Anggota";
    idEdit = null;
};

async function openEditForm(id){

    try {

        const response = await fetch(`http://localhost:3000/anggota/${id}`);

        console.log(response);
        if(!response.ok) throw new Error("Gagal Mengambil data Anggota");

        const member = await response.json();

        idEdit = id;
        judulForm.textContent = "Edit Anggota"
        
        document.getElementById("nama-anggota").value = member.nama_anggota;
        document.getElementById("nomor-anggota").value = member.nomor_anggota;
        document.getElementById("email").value = member.email;
        document.getElementById("nomor-telepon").value = member.nomor_telepon;
        document.getElementById("status-aktif").value = member.status_keaktifan;

        formMember.hidden = false;
        
    } catch (error) {
        console.error(error);
        alert(error.message);
    }
};

function closeForm(){
    formDataMember.reset();
    formMember.hidden = true;
    idEdit = null;
    judulForm.textContent = "Tambah Anggota";
}

async function deleteForm(idDelete){
    const validation = confirm("Yakin ingin mengahapus data ini");

    if(!validation){
        return;
    }

    try {
        
        const url = `http://localhost:3000/anggota/${idDelete}`

        const response = await fetch(url, {
            method: "DELETE"
        });

        const results = await response.json();

        if(!response.ok){
           throw new Error(
                results.message || `HTTP ${response.status}`
            );
        }

        alert(results.message);
        showMembers(search.value.trim(), filter.value, sorting.value);
        
    } catch (error) {
        
        console.error(error);
        alert("Gagal menghapus member: " + error.message);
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


// KEY //

//tools
search.addEventListener("input", () => {
    showMembers(search.value.trim(), filter.value, sorting.value);
});

filter.addEventListener("change", () =>{
    showMembers(search.value.trim(), filter.value, sorting.value);
});

sorting.addEventListener("change", () =>{
    showMembers(search.value.trim(), filter.value, sorting.value);
});

//paggination
btnPrev.addEventListener("click", () => {
    if (activePage > 1) {
        activePage--;
        reloadTable();
    }
});

btnNext.addEventListener("click", () => {
    
    if (activePage < totalPages) {
        activePage++;
        reloadTable();
    }
});

//Add anggota
btnAddAnggota.addEventListener("click", openAddForm);
btnCancelAnggota.addEventListener("click", closeForm);

//save Anggota
formDataMember.addEventListener("submit", saveMember);

//aksi
daftarAnggota.addEventListener("click", (event) => {
    const btnEdit = event.target.closest(".btn-edit-anggota");
    if (btnEdit) {
        openEditForm(btnEdit.dataset.id);
    }
});

daftarAnggota.addEventListener("click", (event)=>{
    const btnEdit = event.target.closest(".btn-hapus-anggota");
    if(btnEdit){
        deleteForm(btnEdit.dataset.id);
    }
});

//CALL//
showMembers();
tampilkanTanggalSekarang();