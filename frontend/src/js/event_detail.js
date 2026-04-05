const API_BASE_URL = 'http://127.0.0.1:8000/api/v1';


let selectedSeats = [];


async function getEventData(eventId) {
    try {
        const response = await fetch(`${API_BASE_URL}/events/${eventId}`);
        if (!response.ok) throw new Error("Không thể lấy thông tin sự kiện");
        const result = await response.json();
        console.log("Event detail: ", result.data)
        return result.data;
    } catch (error) {
        console.error("Lỗi Fetch Event:", error);
        return null;
    }
}

async function getSeats(eventId) {
    try {
        const respone = await fetch(`${API_BASE_URL}/events/${eventId}/seats`)
        if (!respone.ok) throw new Error("Không tìm thấy thông tin chỗ ngồi");
        const result = await respone.json();
        console.log("Seats data:", result.data);
        return result.data;

    } catch (error) {
        console.error("Lỗi Fetch Seats:", error);
        return null;
    }
}

function renderSeats(seatData) {
    const seatContainer = document.getElementById('seat-map-container');

    if (!seatData || !seatData.seats) {
        if (seatContainer) seatContainer.textContent = "Không có dữ liệu chỗ ngồi!";
        return;
    }

    const seats = seatData.seats;
    seatContainer.innerHTML = '';

    // 1) Group theo chữ cái (hàng)
    const rows = {}; // { "A": [seat, seat], "B": [seat...] }
    for (const seat of seats) {
        const name = (seat.seat_name || '').trim();
        if (!name) continue;

        const rowLetter = name[0].toUpperCase();
        if (!rows[rowLetter]) {
            rows[rowLetter] = [];
        }
        rows[rowLetter].push(seat);
    }

    // 2) Sort các hàng theo alphabet
    const rowLetters = Object.keys(rows).sort((a, b) => a.localeCompare(b, 'vi'));

    // 3) Tạo layout theo từng hàng
    for (const rowLetter of rowLetters) {
        const seatsInRow = rows[rowLetter];

        // sort trong hàng theo số (A1, A2, A10)
        seatsInRow.sort((s1, s2) => {
            const n1 = parseInt(String(s1.seat_name).slice(1), 10);
            const n2 = parseInt(String(s2.seat_name).slice(1), 10);
            if (Number.isNaN(n1) && Number.isNaN(n2)) return 0;
            if (Number.isNaN(n1)) return 1;
            if (Number.isNaN(n2)) return -1;
            return n1 - n2;
        });

        // row wrapper
        const rowEl = document.createElement('div');
        rowEl.className = 'seat-row';

        // label A/B/C
        const labelEl = document.createElement('div');
        labelEl.className = 'seat-row-label';
        labelEl.textContent = rowLetter;

        // seats container
        const seatsEl = document.createElement('div');
        seatsEl.className = 'seat-row-seats';

        for (const seat of seatsInRow) {
            const btn = document.createElement('button');
            btn.classList.add('btn', 'seat-btn');
            btn.style.width = '45px';
            btn.style.height = '45px';
            btn.textContent = seat.seat_name;

            btn.dataset.seatId = seat.seat_id;
            btn.dataset.price = seat.price;
            btn.dataset.name = seat.seat_name;
            btn.dataset.ticketTypeName = seat.ticket_type_name;

            // SOLD/LOCKED (backend của bạn dùng AVAILABLE/LOCKED/SOLD)
            if (seat.seat_status === 'SOLD' || seat.seat_status === 'LOCKED') {
                btn.classList.add('btn-secondary', 'disabled');
                btn.title = "Ghế đã có người mua/đang được giữ";
            } else {
                const ticketTypeName = (seat.ticket_type_name || '').toLowerCase();
                if (ticketTypeName.includes('vip')) {
                    btn.classList.add('btn-outline-warning');
                } else {
                    btn.classList.add('btn-outline-success');
                }
                btn.addEventListener('click', () => toggleSeat(btn));
            }

            seatsEl.appendChild(btn);
        }

        rowEl.appendChild(labelEl);
        rowEl.appendChild(seatsEl);
        seatContainer.appendChild(rowEl);
    }
}


function toggleSeat(btn) {
    const seatId = btn.dataset.seatId;
    const seatName = btn.dataset.name;
    const price = parseFloat(btn.dataset.price);

    const index = selectedSeats.findIndex(s => s.id === seatId);

    if (index > -1) {
        selectedSeats.splice(index, 1);
        btn.classList.remove('btn-success', 'text-white');
        const ticketTypeName = btn.dataset.ticketTypeName || '';
        if (ticketTypeName.includes('VIP')) {
            btn.classList.add('btn-outline-warning');
        } else {
            btn.classList.add('btn-outline-success');
        }
    } else {
        if (selectedSeats.length >= 10) {
            alert("Bạn chỉ được chọn tối đa 10 ghế cho mỗi đơn hàng!");
            return;
        }
        selectedSeats.push({id: seatId, name: seatName, price: price});
        btn.classList.remove('btn-outline-success', 'btn-outline-warning');

        btn.classList.add('btn-success', 'text-white');
    }

    updateTicketList();
}

function updateTicketList() {
    const list = document.getElementById('selected-seats-list');
    const totalEl = document.getElementById('total-price');
    const checkoutBtn = document.getElementById('btn-checkout');

    if (selectedSeats.length === 0) {
        list.innerHTML = '<li class="list-group-item bg-transparent text-muted px-0 text-center italic">Vui lòng chọn ghế</li>';
        totalEl.innerText = '0 đ';
        checkoutBtn.disabled = true;
        return;
    }

    list.innerHTML = selectedSeats.map(s => `
        <li class="list-group-item bg-transparent px-0 d-flex justify-content-between align-items-center">
            <span>Ghế <b>${s.name}</b></span>
            <span class="fw-bold">${new Intl.NumberFormat('vi-VN').format(s.price)} đ</span>
        </li>
    `).join('');

    const total = selectedSeats.reduce((sum, s) => sum + s.price, 0);
    totalEl.innerText = new Intl.NumberFormat('vi-VN').format(total) + ' đ';
    checkoutBtn.disabled = false;
}

function renderEventInfo(event) {
    if (!event) {
        document.getElementById('event-detail-title').textContent = "Lỗi tải dữ liệu!";
        return;
    }

    const imgEl = document.getElementById('event-detail-image');
    if (imgEl) imgEl.src = event.thumbnail || '../images/default-event.png';

    document.getElementById('event-detail-title').textContent = event.title;
    document.getElementById('event-detail-location').textContent = event.location;

    const date = new Date(event.start_time);
    const formattedDate = date.toLocaleTimeString('vi-VN', {hour: '2-digit', minute: '2-digit'})
        + " - " + date.toLocaleDateString('vi-VN');
    document.getElementById('event-detail-time').textContent = formattedDate;

    let minPrice = 0;
    if (event.ticket_types && event.ticket_types.length > 0) {
        minPrice = Math.min(...event.ticket_types.map(t => t.price));
    }
    document.getElementById('event-detail-price').textContent =
        new Intl.NumberFormat('vi-VN', {style: 'currency', currency: 'VND'}).format(minPrice);

    document.getElementById('event-detail-description').innerHTML = event.description || "Đang cập nhật...";

    if (event.organizer) {
        document.getElementById('organizer-name').textContent = event.organizer.company_name;
    }
}


document.addEventListener('DOMContentLoaded', async () => {
    const urlParams = new URLSearchParams(window.location.search);
    const eventId = urlParams.get('id');


    if (!eventId) {
        alert("ID sự kiện không hợp lệ!");
        window.location.href = 'index.html';
        return;
    }

    const eventData = await getEventData(eventId);
    const seatData = await getSeats(eventId);
    renderEventInfo(eventData);
    renderSeats(seatData);

    document.getElementById('btn-checkout').addEventListener('click', () => {

        const checkoutData = {
            eventId: parseInt(eventId), // Pass ID của sự kiện
            seats: selectedSeats,       // Chứa mảng ghế hiện tại
            totalPrice: selectedSeats.reduce((sum, s) => sum + s.price, 0)
        };
        sessionStorage.setItem('checkoutData', JSON.stringify(checkoutData))
        // Chuyển trang sang trang thanh toán của bạn
        window.location.href = '/booking-detail';
    });


    const loginItem = document.getElementById('nav-login-item');
    const registerItem = document.getElementById('nav-register-item');
    const authMenu = document.getElementById('auth-menu');

    const loggedInUser = localStorage.getItem('ticketHubUser');

    if (loggedInUser) {
        if (loginItem) loginItem.classList.add('d-none');
        if (registerItem) registerItem.classList.add('d-none');
        if (authMenu) {
            authMenu.classList.remove('d-none');
            authMenu.classList.add('d-flex');
        }

        // Đổ dữ liệu User lên giao diện
        const userData = JSON.parse(loggedInUser);
        if (userData.name) {
            document.getElementById('header-username').textContent = userData.name;
            const fnEl = document.getElementById('header-user-fullname');
            if (fnEl) fnEl.textContent = userData.name;
        }
        if (userData.avatar) {
            document.getElementById('header-avatar').src = userData.avatar;
        }
        if (userData.username) {
            const unEl = document.getElementById('header-user-username');
            if (unEl) unEl.textContent = '@' + userData.username;
        }
        if (userData.role) {
            const typeEl = document.getElementById('header-user-type');
            const roleMap = { 'customer': 'Khách Hàng', 'organizer': 'Ban Tổ Chức', 'admin': 'Quản Trị Viên' };
            if (typeEl) typeEl.textContent = roleMap[userData.role] || userData.role.toUpperCase();
        }
    } else {
        if (loginItem) loginItem.classList.remove('d-none');
        if (registerItem) registerItem.classList.remove('d-none');
        if (authMenu) {
            authMenu.classList.remove('d-flex');
            authMenu.classList.add('d-none');
        }
    }

    // Xử lý nút Đăng xuất
    const btnLogout = document.getElementById('btn-logout');
    if (btnLogout) {
        btnLogout.addEventListener('click', (e) => {
            e.preventDefault();
            localStorage.removeItem('ticketHubUser');
            localStorage.removeItem('ticketHubToken');
            window.location.reload(); // Load lại trang để cập nhật UI
        });
    }
});

