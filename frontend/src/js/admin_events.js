// doi load xong html
document.addEventListener("DOMContentLoaded", function() {
    loadEvents();

    // xu ly click bang
    document.getElementById('eventTableBody').addEventListener('click', function(e) {
        if (e.target.closest('.view-event-btn')) {
            const eventId = e.target.closest('.view-event-btn').dataset.id;
            openEventDetailModal(eventId);
        }
        if (e.target.closest('.approve-btn')) {
            const eventId = e.target.closest('.approve-btn').dataset.id;
            updateEventStatus(eventId, 'approve');
        }
        if (e.target.closest('.reject-btn')) {
            const eventId = e.target.closest('.reject-btn').dataset.id;
            updateEventStatus(eventId, 'reject');
        }
    });

    // loc theo trang thai
    document.getElementById('statusFilter').addEventListener('change', function() {
        currentPage = 1;
        renderEventTable();
    });

    // tim kiem
    document.getElementById('searchInput').addEventListener('input', function() {
        currentPage = 1;
        renderEventTable();
    });
});

let globalEvents = [];
let currentPage = 1;
const itemsPerPage = 10;

// tai du lieu
async function loadEvents() {
    const tableBody = document.getElementById('eventTableBody');
    tableBody.innerHTML = '<tr><td colspan="6" class="text-center p-5"><div class="spinner-border text-success"></div> Đang tải dữ liệu...</td></tr>';

    try {
        const response = await fetch('/api/v1/admin/events');
        const result = await response.json();

        if (response.ok) {
            globalEvents = result.data;
            renderEventTable();
        } else {
            tableBody.innerHTML = '<tr><td colspan="6" class="text-center p-5 text-danger">lỗi tải dữ liệu</td></tr>';
        }
    } catch (error) {
        console.error("lỗi", error);
    }
}

// ve bang
function renderEventTable() {
    const tableBody = document.getElementById('eventTableBody');
    tableBody.innerHTML = '';

    const statusValue = document.getElementById('statusFilter').value;
    const searchText = document.getElementById('searchInput').value.toLowerCase().trim();

    // loc data
    const filteredEvents = globalEvents.filter(ev => {
        const matchStatus = statusValue === 'all' || ev.status_value.toString() === statusValue;
        const matchSearch = searchText === '' ||
                            ev.title.toLowerCase().includes(searchText) ||
                            ev.organizer_name.toLowerCase().includes(searchText);
        return matchStatus && matchSearch;
    });

    if (filteredEvents.length === 0) {
         tableBody.innerHTML = '<tr><td colspan="6" class="text-center p-5 text-muted">không tìm thấy sự kiện nào phù hợp</td></tr>';
         renderPagination(0);
         return;
    }

    // tinh toan phan trang
    const totalPages = Math.ceil(filteredEvents.length / itemsPerPage);
    if (currentPage > totalPages) currentPage = totalPages;

    const startIndex = (currentPage - 1) * itemsPerPage;
    const endIndex = startIndex + itemsPerPage;
    const paginatedEvents = filteredEvents.slice(startIndex, endIndex);

    // render data
    paginatedEvents.forEach(event => {
        let statusBadge = '';
        let actionButtons = `<button class="btn btn-sm btn-outline-info me-1 view-event-btn" data-id="${event.id}" title="Xem chi tiết"><i class="fas fa-eye"></i></button>`;

        if (event.status_value === 0) {
            statusBadge = '<span class="badge bg-warning text-dark"><i class="fas fa-clock me-1"></i> Chờ duyệt</span>';
            actionButtons += `
                <button class="btn btn-sm btn-success me-1 approve-btn" data-id="${event.id}" title="Duyệt"><i class="fas fa-check"></i></button>
                <button class="btn btn-sm btn-danger reject-btn" data-id="${event.id}" title="Từ chối"><i class="fas fa-times"></i></button>
            `;
        } else if (event.status_value === 1) {
            statusBadge = '<span class="badge bg-success bg-opacity-10 text-success border border-success border-opacity-25 px-2 py-1"><i class="fas fa-check-circle me-1" style="font-size: 10px;"></i> Đã duyệt</span>';
        } else if (event.status_value === 2) {
            statusBadge = '<span class="badge bg-danger bg-opacity-10 text-danger border border-danger border-opacity-25 px-2 py-1"><i class="fas fa-times-circle me-1" style="font-size: 10px;"></i> Từ chối</span>';
        }

        const rowHTML = `
            <tr>
                <td class="text-muted fw-bold">${event.id_str}</td>
                <td>
                    <div class="fw-bold text-dark">${event.title}</div>
                    <div class="text-muted" style="font-size: 13px;"><i class="fas fa-map-marker-alt me-1"></i> ${event.location}</div>
                </td>
                <td><div class="fw-bold text-dark" style="font-size: 14px;">${event.organizer_name}</div></td>
                <td><div class="text-dark">${event.start_time}</div></td>
                <td>${statusBadge}</td>
                <td>${actionButtons}</td>
            </tr>
        `;
        tableBody.insertAdjacentHTML('beforeend', rowHTML);
    });

    // ve nut chuyen trang
    renderPagination(totalPages);
}

// ve thanh phan trang
function renderPagination(totalPages) {
    const paginationContainer = document.getElementById('paginationContainer');
    if (!paginationContainer) return;

    if (totalPages <= 1) {
        paginationContainer.innerHTML = '';
        return;
    }

    let html = '';
    const prevDisabled = currentPage === 1 ? 'disabled' : '';
    html += `<li class="page-item ${prevDisabled}"><a class="page-link" href="#" onclick="changePage(${currentPage - 1}, event)">Trước</a></li>`;

    let startPage = Math.max(1, currentPage - 2);
    let endPage = Math.min(totalPages, startPage + 4);

    if (endPage - startPage < 4) {
        startPage = Math.max(1, endPage - 4);
    }

    if (startPage > 1) {
        html += `<li class="page-item"><a class="page-link text-success" href="#" onclick="changePage(1, event)">1</a></li>`;
        if (startPage > 2) html += `<li class="page-item disabled"><span class="page-link">...</span></li>`;
    }

    for (let i = startPage; i <= endPage; i++) {
        if (i === currentPage) {
            html += `<li class="page-item active"><a class="page-link" style="background-color: #00b14f; border-color: #00b14f;" href="#" onclick="changePage(${i}, event)">${i}</a></li>`;
        } else {
            html += `<li class="page-item"><a class="page-link text-success" href="#" onclick="changePage(${i}, event)">${i}</a></li>`;
        }
    }

    if (endPage < totalPages) {
        if (endPage < totalPages - 1) html += `<li class="page-item disabled"><span class="page-link">...</span></li>`;
        html += `<li class="page-item"><a class="page-link text-success" href="#" onclick="changePage(${totalPages}, event)">${totalPages}</a></li>`;
    }

    const nextDisabled = currentPage === totalPages ? 'disabled' : '';
    html += `<li class="page-item ${nextDisabled}"><a class="page-link text-success" href="#" onclick="changePage(${currentPage + 1}, event)">Sau</a></li>`;

    paginationContainer.innerHTML = html;
}

// doi trang
window.changePage = function(page, event) {
    event.preventDefault();
    currentPage = page;
    renderEventTable();
}

// mo popup
function openEventDetailModal(eventId) {
    const event = globalEvents.find(ev => ev.id == eventId);
    if (!event) return;

    document.getElementById('modalEventTitle').innerText = event.title;
    document.getElementById('modalEventThumbnail').src = event.thumbnail || 'https://via.placeholder.com/400x300?text=No+Image';
    document.getElementById('modalOrganizerName').innerText = event.organizer_name;
    document.getElementById('modalLocation').innerText = event.location;
    document.getElementById('modalTime').innerText = event.start_time_full;
    document.getElementById('modalDescription').innerHTML = event.description || "chưa có mô tả";

    document.getElementById('modalEventPrice').innerText = "liên hệ";
    document.getElementById('modalEventCapacity').innerText = "n/a";

    const statusEl = document.getElementById('modalEventStatus');
    const actionArea = document.getElementById('modalActionButtons');
    actionArea.innerHTML = '';

    if (event.status_value === 0) {
        statusEl.className = 'badge bg-warning text-dark mb-2';
        statusEl.innerText = 'đang chờ duyệt';
        actionArea.innerHTML = `
            <button class="btn btn-outline-danger px-4 py-2 fw-bold reject-btn" data-id="${event.id}"><i class="fas fa-times me-2"></i> TỪ CHỐI</button>
            <button class="btn btn-success px-4 py-2 fw-bold approve-btn" data-id="${event.id}" style="background-color: #00b14f;"><i class="fas fa-check me-2"></i> PHÊ DUYỆT</button>
        `;
    } else if (event.status_value === 1) {
        statusEl.className = 'badge bg-success mb-2';
        statusEl.innerText = 'đã duyệt';
    } else {
        statusEl.className = 'badge bg-danger mb-2';
        statusEl.innerText = 'Đã từ chối';
    }

    const modal = new bootstrap.Modal(document.getElementById('eventDetailModal'));
    modal.show();
}

// cap nhat trang thai
async function updateEventStatus(eventId, action) {
    const isApprove = action === 'approve';
    if (!confirm(`bạn có chắc muốn ${isApprove ? 'Phê duyệt' : 'Từ chối'} sự kiện này`)) return;

    try {
        const response = await fetch(`/api/v1/admin/events/${eventId}/status`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action: action })
        });
        const result = await response.json();

        if (response.ok) {
            const modalEl = document.getElementById('eventDetailModal');
            const modalInstance = bootstrap.Modal.getInstance(modalEl);
            if (modalInstance) modalInstance.hide();

            loadEvents();
        } else {
            alert("lỗi: " + result.message);
        }
    } catch (error) {
        console.error("lỗi", error);
    }
}