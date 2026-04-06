const API_BASE_URL = 'http://127.0.0.1:8000/api/v1';

let currentCheckoutData = null;

// Lấy thông tin user hiện tại (hàm này chắc bạn đã cấu hình ở file nào đó, hoặc nếu không có phải tự viết lại)
function getLoggedInUser() {
    const userStr = localStorage.getItem('ticketHubUser');
    return userStr ? JSON.parse(userStr) : null;
}

async function loadEventInfo(eventId) {
    try {
        const res = await fetch(`${API_BASE_URL}/events/${eventId}`);
        const result = await res.json();
        if (res.ok && result.data) {
            const event = result.data
            const containerEl = document.getElementById('event-info-container');
            const imgEl = document.getElementById('booking-event-img');
            const titleEl = document.getElementById('booking-event-title');
            const locationEl = document.getElementById('booking-event-location');
            const timeEl = document.getElementById('booking-event-time');
            if (containerEl) containerEl.classList.remove('d-none');
            if (imgEl) imgEl.src = event.thumbnail || '../images/default-event.png';
            if (titleEl) titleEl.innerText = event.title;
            if (locationEl) locationEl.innerText = event.location;
            // Format thời gian
            const dateObj = new Date(event.start_time);
            if (timeEl) {
                timeEl.innerText = dateObj.toLocaleTimeString('vi-VN', {
                    hour: '2-digit',
                    minute: '2-digit'
                }) + " - " + dateObj.toLocaleDateString('vi-VN');
            }
        }
    } catch (error) {
        console.error("Lỗi không tải được thông tin sự kiện:", error);
    }
}

// Hàm khởi tạo để hiển thị lên màn hình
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

    // Render danh sách ghế người mua đã chọn lên Ul Id "ticket-list" (Chỉnh id cho khớp file html bạn)
    const listEl = document.getElementById('ticket-list');
    if (listEl) {
        if (currentCheckoutData.seats && currentCheckoutData.seats.length > 0) {
            listEl.innerHTML = currentCheckoutData.seats.map(s => `<li class="list-group-item d-flex justify-content-between align-items-center">
                    <span>Ghế: <b>${s.name}</b></span>
                    <span class="fw-bold">${new Intl.NumberFormat('vi-VN').format(s.price)} đ</span>
                </li>`).join('');
        } else {
            listEl.innerHTML = '<li class="list-group-item text-muted">Không có ghế nào.</li>';
        }
    }

    const countEl = document.getElementById('order-seat-count');
    if (countEl) countEl.innerText = currentCheckoutData.seats.length;

    const totalEl = document.getElementById('total-amount');
    if (totalEl) totalEl.innerText = new Intl.NumberFormat('vi-VN').format(currentCheckoutData.totalPrice) + ' đ';
}


let createdBookingId = null
function bindBookingFlow() {
    btnCreateOrder = document.getElementById('btn-create-order')
    btnConfirmPay = document.getElementById('btn-confirm-pay')
    payResultEl = document.getElementById('pay-result')

    if (!btnConfirmPay || !btnCreateOrder) return;

    const loggedInUser = getLoggedInUser();
    const customerId = loggedInUser?.id;

    if (!customerId || loggedInUser?.role !== 'customer') {
        payResultEl.innerHTML = '<div class="alert alert-danger">Bạn cần đăng nhập bằng tài khoản customer hợp lệ để đặt vé.</div>';
        btnCreateOrder.disabled = true;
        return;
    }

    const seatIds = currentCheckoutData.seats.map(s => parseInt(s.id));

    btnCreateOrder.addEventListener('click', async () => {
        btnCreateOrder.disabled = true;
        payResultEl.innerHTML = '<div class="alert alert-info"><span class="spinner-border spinner-border-sm me-2"></span>Đang tạo đơn hàng và giữ ghế...</div>';
        try {
            const createRes = await fetch(`${API_BASE_URL}/bookings`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    event_id: currentCheckoutData.eventId,
                    customer_id: customerId,
                    seat_ids: seatIds
                })
            })
            const createData = await createRes.json();
            if (!createRes.ok) {
                payResultEl.innerHTML = `<div class="alert alert-danger">${createData.message || "Tạo đơn hàng thất bại"}</div>`;
                btnCreateOrder.disabled = false;
                return;
            }

            console.log(createData);
            payResultEl.innerHTML = `
                <div class="alert alert-warning">
                    <p class="mb-0">Đơn hàng đã được tạo. Ghế của bạn đang được tạm khóa.</p>
                    <p class="mb-0 fw-bold mt-1">Vui lòng tiếp tục thanh toán để hoàn tất!</p>
                </div>`;

            createdBookingId = createData.data.order_id;

            btnCreateOrder.classList.add('d-none');
            btnConfirmPay.classList.remove('d-none');

        } catch (error) {
            payResultEl.innerHTML = `<div class="alert alert-danger">${error.message}</div>`;
            btnCreateOrder.disabled = false;
        }
    });

    btnConfirmPay.addEventListener('click', async () => {
        if (!createdBookingId) return;

        btnConfirmPay.disabled = true;
        payResultEl.innerHTML = '<div class="alert alert-info"><span class="spinner-border spinner-border-sm me-2"></span>Đang xử lý thanh toán...</div>';

        try {
            const payRes = await fetch(`${API_BASE_URL}/bookings/${createdBookingId}/pay`, {
                method: 'POST',
                headers: {'Content-Type':'application/json'},
                body: JSON.stringify({
                  seat_ids: seatIds,
                  customer_id: customerId
                })
            });
            const payData = await payRes.json()
            if (!payRes.ok) {
                payResultEl.innerHTML = `<div class="alert alert-danger">${payData.message || "Thanh toán thất bại"}</div>`;
                btnConfirmPay.disabled = false;
                return;
            }

            payResultEl.innerHTML = `
                <div class="alert alert-success">
                    <h5 class="alert-heading"><i class="bi bi-check-circle-fill me-2"></i>Thanh toán thành công!</h5>
                    <p class="mb-0">Hệ thống đang chuyển hướng sang trang nhận vé...</p>
                </div>`;

            sessionStorage.setItem('ticketResult', JSON.stringify(payData.data));
            sessionStorage.removeItem('checkoutData');
            
            setTimeout(() => {
                window.location.href = "/tickets";
            }, 1500)
        } catch (error) {
            payResultEl.innerHTML = `<div class="alert alert-danger">${error.message}</div>`;
            btnConfirmPay.disabled = false;
        }
    })
}

// Chạy 2 hàm khi trang đã load html xong
document.addEventListener('DOMContentLoaded', () => {
    loadCheckoutData();
    bindBookingFlow();
});
