const API_BASE_URL = 'http://127.0.0.1:8000/api/v1';

let currentCheckoutData = null;

// Lấy thông tin user hiện tại (hàm này chắc bạn đã cấu hình ở file nào đó, hoặc nếu không có phải tự viết lại)
function getLoggedInUser() {
    const userStr = localStorage.getItem('user_info');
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


function bindPayButton() {
    const btnPay = document.getElementById('btn-pay');
    const payResultEl = document.getElementById('pay-result');
    if (!btnPay) return;

    btnPay.addEventListener('click', async () => {

        // --- BƯỚC KIỂM TRA ĐĂNG NHẬP THỰC TẾ ---
        // const userData = getLoggedInUser();
        //
        // if (!userData || !userData.id) {
        //     alert("Vui lòng đăng nhập để thanh toán!");
        //     window.location.href = '/login.html';
        //     return;
        // }

        const mockCutomerId = 10000001;

        payResultEl.innerHTML = '<div class="alert alert-info"><span class="spinner-border spinner-border-sm me-2"></span>Đang khởi tạo đơn hàng...</div>';

        try {
            // Lấy ra danh sách các seat_id
            const seatIds = currentCheckoutData.seats.map(s => parseInt(s.id));

            // BƯỚC 1: GỌI API TẠO BOOKING (POST /bookings)
            const createRes = await fetch(`${API_BASE_URL}/bookings`, {
                method: 'POST', headers: {
                    'Content-Type': 'application/json'
                }, body: JSON.stringify({
                    event_id: currentCheckoutData.eventId, seat_ids: seatIds, customer_id: mockCutomerId
                })
            });

            const createData = await createRes.json();
            if (!createRes.ok) throw new Error(createData.message || "Tạo đơn hàng thất bại");

            const bookingId = createData.data.order_id;

            // BƯỚC 2: GỌI API THANH TOÁN MOCK (POST /bookings/{id}/pay)
            payResultEl.innerHTML = '<div class="alert alert-info"><span class="spinner-border spinner-border-sm me-2"></span>Đang xử lý thanh toán...</div>';

            const payRes = await fetch(`${API_BASE_URL}/bookings/${bookingId}/pay`, {
                method: 'POST', headers: {
                    'Content-Type': 'application/json'
                }, body: JSON.stringify({
                    seat_ids: seatIds,
                    customer_id: mockCutomerId
                })
            });

            const payData = await payRes.json();
            if (!payRes.ok) throw new Error(payData.message || "Thanh toán thất bại");

            // BƯỚC 3: HOÀN TẤT THÀNH CÔNG
            payResultEl.innerHTML = `
                <div class="alert alert-success">
                    <h5 class="alert-heading">Thanh toán thành công!</h5>
                    <p class="mb-0">Cảm ơn bạn đã mua vé. Hệ thống đang chuyển hướng về trang lịch sử vé...</p>
                </div>`;

            sessionStorage.setItem('ticketResult', JSON.stringify(payData.data));
            sessionStorage.removeItem('checkoutData');

            // Xong xuôi thì cho chạy tới trang xem vé profile
            setTimeout(() => {
                window.location.href = '/tickets'; // Tùy trang profile của bạn
            }, 2500);

        } catch (error) {
            payResultEl.innerHTML = `<div class="alert alert-danger">${error.message}</div>`;
            btnPay.disabled = false;
        }
    });
}

// Chạy 2 hàm khi trang đã load html xong
document.addEventListener('DOMContentLoaded', () => {
    loadCheckoutData();
    bindPayButton();
});
