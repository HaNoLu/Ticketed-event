// File: frontend/src/js/common.js
const API_BASE_URL = '/api/v1';

window.goToPage = function (pageUrl) {
    window.location.href = pageUrl;
}

window.goToEventDetail = function (eventId) {
    window.location.href = `/event-detail?id=${eventId}`;
}

window.getAuthToken = function() {
    let token = localStorage.getItem('ticketHubToken');
    if (token) {
        token = token.replace(/^["']|["']$/g, '');
    }
    return token;
}

window.formatVND = function(amount) {
    return new Intl.NumberFormat('vi-VN').format(amount || 0) + ' đ';
}

window.currentHistoryData = [];

window.fetchBookingHistory = async function(token, container) {
    try {
        const response = await fetch(`${API_BASE_URL}/customer/booking_history`, {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });

        if (response.status === 401) {
            alert("Phiên đăng nhập hết hạn, vui lòng đăng nhập lại.");
            localStorage.removeItem('ticketHubToken');
            localStorage.removeItem('ticketHubUser');
            window.location.href = '/login';
            return;
        }

        const result = await response.json();
        let orders = [];
        if (result.status === 'success' && Array.isArray(result.data)) {
            orders = result.data;
        } else if (Array.isArray(result)) {
            orders = result;
        } else if (result.data && Array.isArray(result.data)) {
            orders = result.data;
        }

        window.currentHistoryData = orders;
        window.renderHistoryList(orders, container);

    } catch (error) {
        console.error("Lỗi khi tải lịch sử:", error);
        container.innerHTML = `<div class="alert alert-danger text-center shadow-sm">Không thể tải dữ liệu. Vui lòng thử lại sau.</div>`;
    }
}

window.renderHistoryList = function(orders, container) {
    if (!orders || orders.length === 0) {
        container.innerHTML = `
            <div class="text-center py-5 bg-white rounded shadow-sm border">
                <i class="bi bi-ticket-perforated text-muted" style="font-size: 3rem;"></i>
                <h5 class="mt-3 text-muted">Bạn chưa có giao dịch nào</h5>
                <a href="/" class="btn btn-outline-primary mt-3">Khám phá sự kiện ngay</a>
            </div>`;
        return;
    }

    container.innerHTML = orders.map(order => {
        const priceFmt = window.formatVND(order.total_amount || 0);
        const dateObj = new Date(order.created_at || order.booking_date || new Date());
        const dateFmt = dateObj.toLocaleTimeString('vi-VN', {hour: '2-digit', minute: '2-digit'}) + ' - ' + dateObj.toLocaleDateString('vi-VN');

        let statusHtml = '';
        if (order.status === 'PAID') {
            statusHtml = `<span class="badge bg-success status-badge">Thành công</span>`;
        } else if (order.status === 'PENDING') {
            statusHtml = `<span class="badge bg-warning text-dark status-badge">Chờ thanh toán</span>`;
        } else {
            statusHtml = `<span class="badge bg-danger status-badge">Đã hủy</span>`;
        }

        const eventTitle = order.event?.title || 'Sự kiện đã xóa';
        const ticketCount = order.tickets?.length || 0;

        return `
            <div class="card history-card border-0 shadow-sm mb-3" onclick="window.handleOrderClick(${order.order_id}, '${order.status}')">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-center mb-3 border-bottom pb-2">
                        <span class="text-muted small">Mã đơn: <b class="text-dark">#${order.order_id}</b></span>
                        ${statusHtml}
                    </div>
                    <div class="row align-items-center">
                        <div class="col-md-8 mb-2 mb-md-0">
                            <h5 class="fw-bold mb-1 text-truncate text-primary">${eventTitle}</h5>
                            <p class="text-muted mb-1 small"><i class="bi bi-calendar3 me-2"></i>Ngày đặt: ${dateFmt}</p>
                            <p class="text-muted mb-0 small"><i class="bi bi-ticket-detailed me-2"></i>Số lượng: <b class="text-dark">${ticketCount} vé</b></p>
                        </div>
                        <div class="col-md-4 text-md-end">
                            <span class="text-muted small d-block mb-1">Tổng thanh toán</span>
                            <h4 class="text-danger fw-bold mb-0">${priceFmt}</h4>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }).join('');
}

window.handleOrderClick = function(orderId, status) {
    if (status === 'PENDING') {
        window.location.href = `/payment?orderId=${orderId}`;
        return;
    }

    if (status === 'CANCELLED' || status === 'FAILED') {
        alert("Đơn hàng này đã bị hủy.");
        return;
    }

    const order = window.currentHistoryData.find(o => o.order_id === orderId);

    if (order && order.tickets && order.tickets.length > 0) {
        const ticketDataToSave = {
            order_id: order.order_id,
            total_amount: order.total_amount || 0,
            tickets: order.tickets
        };

        sessionStorage.setItem('ticketResult', JSON.stringify(ticketDataToSave));
        window.location.href = '/tickets';
    } else {
        alert("Không tìm thấy thông tin vé hợp lệ cho đơn hàng này.");
    }
}

document.addEventListener('DOMContentLoaded', () => {
    const searchForm = document.getElementById('search-form');
    if (searchForm) {
        searchForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const searchInput = document.getElementById('search-input');
            if (searchInput) {
                const keyword = searchInput.value.trim();
                if (keyword) {
                    window.location.href = `/search-events?keyword=${encodeURIComponent(keyword)}`;
                }
            }
        });
    }

    const loginItem = document.getElementById('nav-login-item');
    const registerItem = document.getElementById('nav-register-item');
    const authMenu = document.getElementById('auth-menu');

    const avatarEl = document.getElementById('header-avatar');
    const usernameTopEl = document.getElementById('header-username');
    const fullnameEl = document.getElementById('header-user-fullname');
    const usernameDropdownEl = document.getElementById('header-user-username');

    const loggedInUserStr = localStorage.getItem('ticketHubUser');

    if (loggedInUserStr) {
        try {
            const userData = JSON.parse(loggedInUserStr);

            if (loginItem) loginItem.classList.add('d-none');
            if (registerItem) registerItem.classList.add('d-none');

            if (authMenu) {
                authMenu.classList.remove('d-none');
                authMenu.classList.add('d-flex');
            }

            if (avatarEl) avatarEl.src = userData.avatar || '/images/default-avatar.png';

            if (usernameTopEl) {
                const nameParts = userData.name.split(' ');
                usernameTopEl.textContent = "Chào, " + nameParts[nameParts.length - 1];
            }

            if (fullnameEl) fullnameEl.textContent = userData.name;
            if (usernameDropdownEl) usernameDropdownEl.textContent = "@" + userData.username;
        } catch (e) {
            console.error("Lỗi parse user data:", e);
        }
    } else {
        if (loginItem) loginItem.classList.remove('d-none');
        if (registerItem) registerItem.classList.remove('d-none');
        if (authMenu) {
            authMenu.classList.remove('d-flex');
            authMenu.classList.add('d-none');
        }
    }

    const btnLogout = document.getElementById('btn-logout');
    if (btnLogout) {
        btnLogout.addEventListener('click', (e) => {
            e.preventDefault();
            localStorage.removeItem('ticketHubUser');
            localStorage.removeItem('ticketHubToken');
            alert("Đã đăng xuất thành công!");
            window.location.href = '/';
        });
    }

    const historyContainer = document.getElementById('history-container');
    if (historyContainer) {
        const token = window.getAuthToken();
        if (!token) {
            alert("Vui lòng đăng nhập để xem lịch sử!");
            window.location.href = '/login';
            return;
        }
        window.fetchBookingHistory(token, historyContainer);
    }
});