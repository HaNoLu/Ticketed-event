document.addEventListener("DOMContentLoaded", function() {
    loadRevenueData();
});

let barChartInstance = null;
let pieChartInstance = null;

// biến toàn cục cho phân trang
let allEventsData = [];
let currentPage = 1;
const itemsPerPage = 5; // hiện đúng 5 dòng mỗi trang

const formatCurrency = (amount) => {
    return new Intl.NumberFormat('vi-VN', { style: 'currency', currency: 'VND' }).format(amount);
};

async function loadRevenueData() {
    try {
        const response = await fetch('/api/v1/admin/revenue');
        const result = await response.json();

        if (response.ok && result.status === 'success') {
            const data = result.data;

            // cập nhật thẻ tổng quan
            document.getElementById('totalRevenueEl').innerText = formatCurrency(data.summary.total_revenue);
            document.getElementById('profitEl').innerText = formatCurrency(data.summary.profit);
            document.getElementById('payoutPendingEl').innerText = formatCurrency(data.summary.payout_pending);
            document.getElementById('ticketsSoldEl').innerText = data.summary.tickets_sold + " Vé";

            // vẽ biểu đồ (đã nâng cấp giao diện)
            renderCharts(data.charts);

            // nạp dữ liệu vào mảng và render bảng
            allEventsData = data.details;
            currentPage = 1;
            renderTablePage(currentPage);
        }
    } catch (error) {
        console.error("Lỗi lấy dữ liệu doanh thu:", error);
    }
}

// Logic vẽ biểu đồ đã được làm đẹp (Top 10, thu gọn trục X, Y)
function renderCharts(chartsData) {
    if (barChartInstance) barChartInstance.destroy();
    const ctxBar = document.getElementById('barChart').getContext('2d');

    // Cắt lấy đúng 10 sự kiện đầu tiên để biểu đồ không bị ép dẹp lép
    const topLabels = chartsData.bar.labels.slice(0, 10);
    const topData = chartsData.bar.data.slice(0, 10);

    barChartInstance = new Chart(ctxBar, {
        type: 'bar',
        data: {
            labels: topLabels,
            datasets: [{
                label: 'Doanh thu (VNĐ)',
                data: topData,
                backgroundColor: '#00b14f',
                borderRadius: 6,        // Bo góc cột
                barPercentage: 0.5      // Bóp cột thon lại
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }, // Ẩn chú thích thừa
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return formatCurrency(context.raw); // Tooltip hiện tiền format chuẩn
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            if (value >= 1000000000) return (value / 1000000000) + ' Tỷ';
                            if (value >= 1000000) return (value / 1000000) + ' Tr';
                            return value;
                        }
                    }
                },
                x: {
                    ticks: {
                        maxRotation: 45,
                        minRotation: 45,
                        callback: function(val, index) {
                            let label = this.getLabelForValue(val);
                            return label.length > 15 ? label.substring(0, 15) + '...' : label;
                        }
                    }
                }
            }
        }
    });

    if (pieChartInstance) pieChartInstance.destroy();
    const ctxPie = document.getElementById('pieChart').getContext('2d');
    pieChartInstance = new Chart(ctxPie, {
        type: 'doughnut',
        data: {
            labels: chartsData.pie.labels,
            datasets: [{
                data: chartsData.pie.data,
                backgroundColor: ['#ffeb3b', '#00b14f'],
                hoverOffset: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom' } // Kéo chú thích xuống dưới cho cân đối
            }
        }
    });
}

// logic render bảng
function renderTablePage(page) {
    const tbody = document.getElementById('revenueTableBody');
    tbody.innerHTML = '';

    if (allEventsData.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="text-center text-muted">Chưa có giao dịch nào</td></tr>';
        document.getElementById('paginationContainer').innerHTML = '';
        return;
    }

    // cắt mảng dữ liệu từ vị trí bắt đầu đến vị trí kết thúc
    const startIndex = (page - 1) * itemsPerPage;
    const endIndex = startIndex + itemsPerPage;
    const paginatedItems = allEventsData.slice(startIndex, endIndex);

    // in ra các dòng đã cắt
    paginatedItems.forEach(item => {
        let statusHtml = '';
        if (item.is_payout_completed) {
            statusHtml = `<span class="badge bg-success bg-opacity-10 text-success border border-success border-opacity-25 px-2 py-1"><i class="fas fa-check me-1"></i>Đã thanh toán</span>`;
        } else {
            if (item.net_revenue > 0) {
                statusHtml = `<button class="btn btn-warning btn-sm fw-bold shadow-sm" onclick="processPayout(${item.event_id})"><i class="fas fa-money-check-alt me-1"></i>Chốt đối soát</button>`;
            } else {
                statusHtml = `<span class="text-muted small">Không có DT</span>`;
            }
        }

        tbody.innerHTML += `
            <tr>
                <td class="fw-bold">${item.title}</td>
                <td>${item.organizer_name}</td>
                <td>${item.tickets_sold}</td>
                <td class="text-success fw-bold">${formatCurrency(item.total_revenue)}</td>
                <td class="text-danger">-${formatCurrency(item.system_fee)}</td>
                <td class="fw-bold">${formatCurrency(item.net_revenue)}</td>
                <td>${statusHtml}</td>
            </tr>
        `;
    });

    // vẽ lại thanh nút bấm
    renderPaginationControls();
}

// --- LOGIC VẼ NÚT CHUYỂN TRANG (ĐÃ FIX ẨN BỚT SỐ) ---
function renderPaginationControls() {
    const paginationContainer = document.getElementById('paginationContainer');
    paginationContainer.innerHTML = '';

    const totalPages = Math.ceil(allEventsData.length / itemsPerPage);
    if (totalPages <= 1) return; // Có 1 trang thì khỏi hiện nút

    // Thuật toán: Chỉ hiện tối đa 5 số
    let startPage = Math.max(1, currentPage - 2);
    let endPage = Math.min(totalPages, currentPage + 2);

    // Chỉnh lại nếu đang ở những trang đầu
    if (currentPage <= 2) {
        endPage = Math.min(totalPages, 5);
    }
    // Chỉnh lại nếu đang ở những trang cuối
    if (currentPage >= totalPages - 1) {
        startPage = Math.max(1, totalPages - 4);
    }

    // Nút [Trang Đầu] và [Trước]
    paginationContainer.innerHTML += `
        <li class="page-item ${currentPage === 1 ? 'disabled' : ''}">
            <a class="page-link" href="#" onclick="changePage(1); return false;" title="Trang đầu">&laquo;</a>
        </li>
        <li class="page-item ${currentPage === 1 ? 'disabled' : ''}">
            <a class="page-link" href="#" onclick="changePage(${currentPage - 1}); return false;">&lsaquo;</a>
        </li>
    `;

    for (let i = startPage; i <= endPage; i++) {
        paginationContainer.innerHTML += `
            <li class="page-item ${currentPage === i ? 'active' : ''}">
                <a class="page-link" href="#" onclick="changePage(${i}); return false;">${i}</a>
            </li>
        `;
    }

    // Nút [Sau] và [Trang Cuối]
    paginationContainer.innerHTML += `
        <li class="page-item ${currentPage === totalPages ? 'disabled' : ''}">
            <a class="page-link" href="#" onclick="changePage(${currentPage + 1}); return false;">&rsaquo;</a>
        </li>
        <li class="page-item ${currentPage === totalPages ? 'disabled' : ''}">
            <a class="page-link" href="#" onclick="changePage(${totalPages}); return false;" title="Trang cuối">&raquo;</a>
        </li>
    `;
}

function changePage(newPage) {
    const totalPages = Math.ceil(allEventsData.length / itemsPerPage);
    if (newPage >= 1 && newPage <= totalPages) {
        currentPage = newPage;
        renderTablePage(currentPage);
    }
}

// logic bấm chốt tiền cho BTC
async function processPayout(eventId) {
    if (!confirm("Bạn có chắc chắn đã chuyển khoản cho BTC và muốn chốt đối soát sự kiện này?")) return;

    try {
        const response = await fetch(`/api/v1/admin/events/${eventId}/payout`, {
            method: 'PUT'
        });
        const result = await response.json();

        if (response.ok) {
            alert(result.message);
            loadRevenueData(); // reload lại để cập nhật số tiền trên thẻ
        } else {
            alert("Lỗi: " + result.message);
        }
    } catch (error) {
        console.error("Lỗi:", error);
    }
}