// File: frontend/src/js/event_detail.js
let selectedSeats = [];

async function getEventData(eventId) {
    try {
        const response = await fetch(`${API_BASE_URL}/events/${eventId}`);
        if (!response.ok) throw new Error("Không thể lấy thông tin sự kiện");
        const result = await response.json();
        return result.data;
    } catch (error) {
        console.error("Lỗi Fetch Event:", error);
        return null;
    }
}

async function getSeats(eventId) {
    try {
        const response = await fetch(`${API_BASE_URL}/events/${eventId}/seats`);
        if (!response.ok) throw new Error("Không tìm thấy thông tin chỗ ngồi");
        const result = await response.json();
        return result.data;
    } catch (error) {
        console.error("Lỗi Fetch Seats:", error);
        return null;
    }
}

function renderSeats(seatData) {
    const seatContainer = document.getElementById('seat-map-container');
    if (!seatContainer) return;

    if (!seatData || !seatData.seats || seatData.seats.length === 0) {
        seatContainer.innerHTML = '<div class="p-3 text-muted">Sự kiện này hiện chưa có sơ đồ ghế hoặc đã bán hết.</div>';
        return;
    }

    const seats = seatData.seats;
    seatContainer.innerHTML = '';

    const rows = {};
    seats.forEach(seat => {
        const name = (seat.seat_name || '').trim();
        if (!name) return;
        const rowLetter = name[0].toUpperCase();
        if (!rows[rowLetter]) rows[rowLetter] = [];
        rows[rowLetter].push(seat);
    });

    const rowLetters = Object.keys(rows).sort();

    rowLetters.forEach(rowLetter => {
        const seatsInRow = rows[rowLetter];
        seatsInRow.sort((a, b) => {
            const numA = parseInt(a.seat_name.substring(1));
            const numB = parseInt(b.seat_name.substring(1));
            return numA - numB;
        });

        const rowEl = document.createElement('div');
        rowEl.className = 'seat-row d-flex align-items-center mb-3';

        const labelEl = document.createElement('div');
        labelEl.className = 'seat-row-label fw-bold me-3 text-center';
        labelEl.style.width = '30px';
        labelEl.textContent = rowLetter;

        const seatsWrapper = document.createElement('div');
        seatsWrapper.className = 'seat-row-seats d-flex flex-wrap gap-2';

        seatsInRow.forEach(seat => {
            const btn = document.createElement('button');
            btn.className = 'btn seat-btn p-0 d-flex align-items-center justify-content-center';
            btn.style.width = '40px';
            btn.style.height = '40px';
            btn.style.fontSize = '12px';
            btn.textContent = seat.seat_name;

            if (seat.status === 'SOLD' || seat.status === 'LOCKED') {
                btn.classList.add('btn-secondary', 'disabled');
                btn.title = "Ghế không khả dụng";
            } else {
                const ticketType = (seat.ticket_type_name || '').toLowerCase();
                if (ticketType.includes('vip')) {
                    btn.classList.add('btn-outline-warning');
                } else {
                    btn.classList.add('btn-outline-success');
                }
                btn.onclick = () => toggleSeat(seat.seat_id, seat.seat_name, seat.price, btn);
            }
            seatsWrapper.appendChild(btn);
        });

        rowEl.appendChild(labelEl);
        rowEl.appendChild(seatsWrapper);
        seatContainer.appendChild(rowEl);
    });
}

function toggleSeat(id, name, price, btn) {
    const index = selectedSeats.findIndex(s => s.id === id);

    if (index > -1) {
        selectedSeats.splice(index, 1);
        btn.classList.remove('btn-success', 'text-white');
    } else {
        if (selectedSeats.length >= 10) {
            alert("Bạn chỉ được chọn tối đa 10 ghế cho mỗi đơn hàng!");
            return;
        }
        selectedSeats.push({ id, name, price });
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
            <span class="fw-bold">${formatVND(s.price)}</span>
        </li>
    `).join('');

    const total = selectedSeats.reduce((sum, s) => sum + s.price, 0);
    totalEl.innerText = formatVND(total);
    checkoutBtn.disabled = false;
}

function renderEventInfo(event) {
    if (!event) {
        document.getElementById('event-detail-title').textContent = "Lỗi tải dữ liệu!";
        return;
    }

    const imgEl = document.getElementById('event-detail-image');
    if (imgEl) imgEl.src = event.thumbnail || '/images/default-event.png';

    document.getElementById('event-detail-title').textContent = event.title;
    document.getElementById('event-detail-location').textContent = event.location;

    const date = new Date(event.start_time);
    document.getElementById('event-detail-time').textContent =
        date.toLocaleTimeString('vi-VN', {hour: '2-digit', minute: '2-digit'}) + " - " + date.toLocaleDateString('vi-VN');

    let minPrice = 0;
    if (event.ticket_types && event.ticket_types.length > 0) {
        minPrice = Math.min(...event.ticket_types.map(t => t.price));
    }
    document.getElementById('event-detail-price').textContent = formatVND(minPrice);
    document.getElementById('event-detail-description').innerHTML = event.description || "Đang cập nhật...";

    const orgName = event.organizer_name || (event.organizer ? event.organizer.company_name : "Đang cập nhật...");
    document.getElementById('organizer-name').textContent = orgName;
}

document.addEventListener('DOMContentLoaded', async () => {
    const urlParams = new URLSearchParams(window.location.search);
    const eventId = urlParams.get('id');

    if (!eventId) {
        alert("ID sự kiện không hợp lệ!");
        window.location.href = '/';
        return;
    }

    const [eventData, seatData] = await Promise.all([
        getEventData(eventId),
        getSeats(eventId)
    ]);

    renderEventInfo(eventData);
    renderSeats(seatData);

    document.getElementById('btn-checkout').onclick = () => {
        const checkoutData = {
            eventId: parseInt(eventId),
            seats: selectedSeats,
            totalPrice: selectedSeats.reduce((sum, s) => sum + s.price, 0)
        };
        sessionStorage.setItem('checkoutData', JSON.stringify(checkoutData));
        window.location.href = '/booking-detail';
    };
});