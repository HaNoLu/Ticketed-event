// File: frontend/src/js/booking_detail.js
const API_BASE_URL = '/api/v1';

let currentCheckoutData = null;

function getLoggedInUser() {
    const userStr = localStorage.getItem('ticketHubUser');
    return userStr ? JSON.parse(userStr) : null;
}

async function loadEventInfo(eventId) {
    try {
        const res = await fetch(`${API_BASE_URL}/events/${eventId}`);
        const result = await res.json();
        if (res.ok && result.data) {
            const event = result.data;
            const containerEl = document.getElementById('event-info-container');
            const imgEl = document.getElementById('booking-event-img');
            const titleEl = document.getElementById('booking-event-title');
            const locationEl = document.getElementById('booking-event-location');
            const timeEl = document.getElementById('booking-event-time');

            if (containerEl) containerEl.classList.remove('d-none');
            if (imgEl) imgEl.src = event.thumbnail || '../images/default-event.png';
            if (titleEl) titleEl.innerText = event.title;
            if (locationEl) locationEl.innerText = event.location;
            
            const dateObj = new Date(event.start_time);
            if (timeEl) {
                timeEl.innerText = dateObj.toLocaleTimeString('vi-VN', {
                    hour: '2-digit', minute: '2-digit'
                }) + " - " + dateObj.toLocaleDateString('vi-VN');
            }
        }
    } catch (error) {
        console.error("Lỗi không tải được thông tin sự kiện:", error);
    }
}

function loadCheckoutData() {
    const dataStr = sessionStorage.getItem('checkoutData');
    if (!dataStr) {
        alert("Không có thông tin đơn hàng! Vui lòng chọn lại ghế.");
        window.location.href = '/';
        return;
    }

    currentCheckoutData = JSON.parse(dataStr);
    if (currentCheckoutData.eventId) {
        loadEventInfo(currentCheckoutData.eventId);
    }

    const listEl = document.getElementById('ticket-list');
    if (listEl) {
        if (currentCheckoutData.seats && currentCheckoutData.seats.length > 0) {
            listEl.innerHTML = currentCheckoutData.seats.map(s => `
                <li class="list-group-item d-flex justify-content-between align-items-center bg-transparent border-bottom">
                    <span>Ghế: <b>${s.name}</b></span>
                    <span class="fw-bold">${formatVND(s.price)}</span>
                </li>`).join('');
        } else {
            listEl.innerHTML = '<li class="list-group-item text-muted">Không có ghế nào.</li>';
        }
    }

    const countEl = document.getElementById('order-seat-count');
    if (countEl) countEl.innerText = currentCheckoutData.seats.length;

    const totalEl = document.getElementById('total-amount');
    if (totalEl) totalEl.innerText = formatVND(currentCheckoutData.totalPrice);
}

function bindBookingFlow() {
    const btnCreateOrder = document.getElementById('btn-create-order');
    const payResultEl = document.getElementById('pay-result');

    if (!btnCreateOrder) return;

    let createdBookingId = sessionStorage.getItem('pendingOrderId');
    if (createdBookingId) {
        window.location.href = `/payment?orderId=${createdBookingId}`;
        return;
    }

    const seatIds = currentCheckoutData.seats.map(s => parseInt(s.id));
    const token = getAuthToken();

    btnCreateOrder.addEventListener('click', async () => {
        if (!token) {
            alert("Vui lòng đăng nhập để tiếp tục!");
            window.location.href = '/login';
            return;
        }

        btnCreateOrder.disabled = true;
        if (payResultEl) {
            payResultEl.innerHTML = '<div class="alert alert-info"><span class="spinner-border spinner-border-sm me-2"></span>Đang tạo đơn hàng và giữ ghế...</div>';
        }

        try {
            const createRes = await fetch(`${API_BASE_URL}/bookings`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({
                    event_id: currentCheckoutData.eventId,
                    seat_ids: seatIds
                })
            });

            if (createRes.status === 401) {
                throw new Error("Phiên đăng nhập hết hạn. Vui lòng đăng nhập lại.");
            }

            const createData = await createRes.json();
            if (!createRes.ok) throw new Error(createData.message || "Tạo đơn hàng thất bại");

            createdBookingId = createData.data.order_id;
            sessionStorage.setItem('pendingOrderId', createdBookingId);
            sessionStorage.removeItem('checkoutData');

            window.location.href = `/payment?orderId=${createdBookingId}`;

        } catch (error) {
            if (payResultEl) {
                payResultEl.innerHTML = `<div class="alert alert-danger">${error.message}</div>`;
            }
            btnCreateOrder.disabled = false;
        }
    });
}

document.addEventListener('DOMContentLoaded', () => {
    if (!getAuthToken()) {
        alert("Bạn chưa đăng nhập! Vui lòng đăng nhập để thanh toán.");
        window.location.href = '/login';
        return;
    }

    loadCheckoutData();
    bindBookingFlow();
});