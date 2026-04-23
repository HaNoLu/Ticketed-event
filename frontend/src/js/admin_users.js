document.addEventListener("DOMContentLoaded", function() {
    loadusers();

    document.getElementById('userTableBody').addEventListener('click', function(e) {
        if (e.target.closest('.view-user-btn')) {
            const userid = e.target.closest('.view-user-btn').dataset.id;
            opendetailmodal(userid);
        }
        if (e.target.closest('.toggle-status-btn')) {
            const userid = e.target.closest('.toggle-status-btn').dataset.id;
            toggleuserstatus(userid);
        }
        if (e.target.closest('.change-role-btn')) {
            const userid = e.target.closest('.change-role-btn').dataset.id;
            openchangerolemodal(userid);
        }
        if (e.target.closest('.delete-user-btn')) {
            const userid = e.target.closest('.delete-user-btn').dataset.id;
            deleteuser(userid);
        }
    });

    document.getElementById('roleFilter').addEventListener('change', function() {
        currentpage = 1;
        renderusertable();
    });

    document.getElementById('searchInput').addEventListener('input', function() {
        currentpage = 1;
        renderusertable();
    });

    document.getElementById('btnSubmitAddUser').addEventListener('click', addnewuser);
    document.getElementById('btnSubmitChangeRole').addEventListener('click', submitchangerole);
});

let globalusers = [];
let currentpage = 1;
const itemsperpage = 10;

async function loadusers() {
    const tablebody = document.getElementById('userTableBody');
    tablebody.innerHTML = '<tr><td colspan="5" class="text-center p-5"><div class="spinner-border text-success"></div></td></tr>';

    try {
        const response = await apiFetch('/api/v1/admin/users');
        const result = await response.json();
        if (response.ok) {
            globalusers = result.data;
            renderusertable();
        } else {
            tablebody.innerHTML = '<tr><td colspan="5" class="text-center p-5 text-danger">Lỗi tải dữ liệu.</td></tr>';
        }
    } catch (error) {
        console.error("Lỗi:", error);
    }
}

function renderusertable() {
    const tablebody = document.getElementById('userTableBody');
    tablebody.innerHTML = '';

    const rolevalue = document.getElementById('roleFilter').value;
    const searchtext = document.getElementById('searchInput').value.toLowerCase().trim();

    const filteredusers = globalusers.filter(u => {
        const matchrole = rolevalue === 'all' || u.role === rolevalue;
        const matchsearch = searchtext === '' ||
                            u.name.toLowerCase().includes(searchtext) ||
                            u.email.toLowerCase().includes(searchtext) ||
                            u.phone_number.includes(searchtext);
        return matchrole && matchsearch;
    });

    if (filteredusers.length === 0) {
        tablebody.innerHTML = '<tr><td colspan="5" class="text-center p-5 text-muted">Không tìm thấy người dùng.</td></tr>';
        renderpagination(0);
        return;
    }

    const totalpages = Math.ceil(filteredusers.length / itemsperpage);
    if (currentpage > totalpages) currentpage = totalpages;

    const startindex = (currentpage - 1) * itemsperpage;
    const paginatedusers = filteredusers.slice(startindex, startindex + itemsperpage);

    paginatedusers.forEach(u => {
        let rolebadge = '';
        if (u.role === 'admin') rolebadge = '<span class="badge bg-danger">Quản trị viên</span>';
        else if (u.role === 'organizer') rolebadge = '<span class="badge bg-primary">Ban tổ chức</span>';
        else rolebadge = '<span class="badge bg-secondary">Khách hàng</span>';

        let statusbadge = u.status
            ? '<span class="badge bg-success bg-opacity-10 text-success border border-success"><i class="fas fa-circle me-1" style="font-size: 8px;"></i> Hoạt động</span>'
            : '<span class="badge bg-danger bg-opacity-10 text-danger border border-danger"><i class="fas fa-lock me-1" style="font-size: 10px;"></i> Bị khóa</span>';

        let lockicon = u.status ? 'fa-unlock text-success' : 'fa-lock text-danger';

        const rowhtml = `
            <tr>
                <td class="text-muted fw-bold">${u.id_str}</td>
                <td>
                    <div class="d-flex align-items-center">
                        <img src="${u.avatar}" class="rounded-circle me-3" style="width: 40px; height: 40px; object-fit: cover;">
                        <div>
                            <div class="fw-bold text-dark">${u.name}</div>
                            <div class="text-muted" style="font-size: 12px;">${u.email}</div>
                        </div>
                    </div>
                </td>
                <td>${rolebadge}</td>
                <td>${statusbadge}</td>
                <td>
                    <button class="btn btn-sm btn-outline-info me-1 view-user-btn" data-id="${u.id}"><i class="fas fa-eye"></i></button>
                    <button class="btn btn-sm btn-outline-warning me-1 change-role-btn" data-id="${u.id}"><i class="fas fa-user-shield"></i></button>
                    <button class="btn btn-sm btn-outline-secondary me-1 toggle-status-btn" data-id="${u.id}"><i class="fas ${lockicon}"></i></button>
                    <button class="btn btn-sm btn-outline-danger delete-user-btn" data-id="${u.id}"><i class="fas fa-trash"></i></button>
                </td>
            </tr>
        `;
        tablebody.insertAdjacentHTML('beforeend', rowhtml);
    });

    renderpagination(totalpages);
}

function renderpagination(totalpages) {
    const container = document.getElementById('paginationContainer');
    if (totalpages <= 1) { container.innerHTML = ''; return; }

    let html = '';
    const prevdisabled = currentpage === 1 ? 'disabled' : '';
    html += `<li class="page-item ${prevdisabled}"><a class="page-link text-success" href="#" onclick="changepage(${currentpage - 1}, event)">Trước</a></li>`;

    let maxpages = 5;
    let startpage = currentpage - Math.floor(maxpages / 2);
    let endpage = currentpage + Math.floor(maxpages / 2);

    if (startpage < 1) {
        startpage = 1;
        endpage = Math.min(totalpages, maxpages);
    }
    if (endpage > totalpages) {
        endpage = totalpages;
        startpage = Math.max(1, totalpages - maxpages + 1);
    }

    if (startpage > 1) html += `<li class="page-item disabled"><span class="page-link text-muted">...</span></li>`;

    for (let i = startpage; i <= endpage; i++) {
        if (i === currentpage) {
            html += `<li class="page-item active"><a class="page-link" style="background-color: #00b14f; border-color: #00b14f;" href="#" onclick="changepage(${i}, event)">${i}</a></li>`;
        } else {
            html += `<li class="page-item"><a class="page-link text-success" href="#" onclick="changepage(${i}, event)">${i}</a></li>`;
        }
    }

    if (endpage < totalpages) html += `<li class="page-item disabled"><span class="page-link text-muted">...</span></li>`;

    const nextdisabled = currentpage === totalpages ? 'disabled' : '';
    html += `<li class="page-item ${nextdisabled}"><a class="page-link text-success" href="#" onclick="changepage(${currentpage + 1}, event)">Sau</a></li>`;

    container.innerHTML = html;
}

window.changepage = function(page, event) {
    event.preventDefault();
    if (page < 1 || page > Math.ceil(globalusers.length / itemsperpage)) return;
    currentpage = page;
    renderusertable();
}

function opendetailmodal(userid) {
    const u = globalusers.find(x => x.id == userid);
    if (!u) return;
    document.getElementById('detailAvatar').src = u.avatar;
    document.getElementById('detailName').innerText = u.name;
    document.getElementById('detailRole').innerText = u.role.toUpperCase();
    document.getElementById('detailId').innerText = u.id_str;
    document.getElementById('detailUsername').innerText = u.username;
    document.getElementById('detailEmail').innerText = u.email;
    document.getElementById('detailPhone').innerText = u.phone_number;
    document.getElementById('detailDob').innerText = u.dob;
    document.getElementById('detailStatus').innerText = u.status ? "Hoạt động" : "Bị khóa";

    new bootstrap.Modal(document.getElementById('detailUserModal')).show();
}

async function toggleuserstatus(userid) {
    if (!confirm("Bạn có chắc chắn muốn thay đổi trạng thái tài khoản này?")) return;
    try {
        const response = await apiFetch(`/api/v1/admin/users/${userid}/status`, { method: 'PUT' });
        const result = await response.json();
        if (response.ok) {
            alert(result.message);
            loadusers();
        } else alert("Lỗi: " + result.message);
    } catch (e) { console.error(e); }
}

async function deleteuser(userid) {
    if (!confirm("Bạn có chắc chắn muốn XÓA VĨNH VIỄN người dùng này không? Hành động này không thể hoàn tác!")) return;
    try {
        const response = await apiFetch(`/api/v1/admin/users/${userid}`, { method: 'DELETE' });
        const result = await response.json();
        if (response.ok) {
            alert(result.message);
            loadusers();
        } else {
            alert("Lỗi: " + result.message);
        }
    } catch (e) { console.error(e); }
}

function openchangerolemodal(userid) {
    document.getElementById('changeRoleUserId').value = userid;
    new bootstrap.Modal(document.getElementById('changeRoleModal')).show();
}

async function submitchangerole() {
    const userid = document.getElementById('changeRoleUserId').value;
    const newrole = document.getElementById('newRoleSelect').value;
    if (!confirm("Xác nhận đổi quyền người dùng này?")) return;

    try {
        const response = await apiFetch(`/api/v1/admin/users/${userid}/role`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ role: newrole })
        });
        const result = await response.json();
        if (response.ok) {
            alert(result.message);
            bootstrap.Modal.getInstance(document.getElementById('changeRoleModal')).hide();
            loadusers();
        } else alert("Lỗi:ĐÃ CÓ GIAO DỊCH HOẶC SỰ KIỆN PHÁT SINH TRÊN TÀI KHOẢN NÀY,KHÔNG THỂ THAY ĐỔI VAI TRÒ! " );
    } catch (e) { console.error(e); }
}
//error?
async function addnewuser() {
    const formData = new FormData();
    formData.append('name', document.getElementById('addName').value);
    formData.append('username', document.getElementById('addUsername').value);
    formData.append('email', document.getElementById('addEmail').value);
    formData.append('phone', document.getElementById('addPhone').value);
    formData.append('password', document.getElementById('addPassword').value);
    formData.append('dob', document.getElementById('addDob').value);
    formData.append('role', document.getElementById('addRole').value);

    const fileInput = document.getElementById('addAvatar');
    if (fileInput.files.length > 0) {
        formData.append('avatar', fileInput.files[0]);
    }

    try {
        const response = await apiFetch('/api/v1/admin/users', {
            method: 'POST',
            body: formData
        });
        const result = await response.json();
        if (response.ok) {
            alert(result.message);
            bootstrap.Modal.getInstance(document.getElementById('addUserModal')).hide();
            document.getElementById('addUserForm').reset();
            loadusers();
        } else {
            alert("Lỗi: " + result.message);
        }
    } catch (e) {
        console.error(e);
    }
}