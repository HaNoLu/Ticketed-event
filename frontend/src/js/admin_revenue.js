document.addEventListener("DOMContentLoaded", function() {
    loadRevenueData();
    loadEventsForFilter(); // Bổ sung gọi hàm load sự kiện cho Dropdown
});

let barChartInstance = null;
let pieChartInstance = null;

let allEventsData = [];
let currentPage = 1;
const itemsPerPage = 5;

const formatCurrency = (amount) => {
    return new Intl.NumberFormat('vi-VN', { style: 'currency', currency: 'VND' }).format(amount);
};

//------
async function loadEventsForFilter() {
    try {
        const response = await apiFetch('/api/v1/admin/events');
        const result = await response.json();

        // Cấu trúc trả về thường bọc trong result.data hoặc là array luôn
        let events = Array.isArray(result) ? result : (result.data || []);

        const filterSelect = document.getElementById('eventFilter');

        events.forEach(event => {
            const option = document.createElement('option');
            option.value = event.id;
            option.textContent = event.title;
            filterSelect.appendChild(option);
        });
    } catch (error) {
        console.error("Lỗi tải danh sách sự kiện:", error);
    }
}

//excel
function exportExcel() {
    const eventId = document.getElementById('eventFilter').value;
    let downloadUrl = '/api/v1/admin/export/revenue';

    if (eventId !== "") {
        downloadUrl += `?event_id=${eventId}`;
    }

    window.location.href = downloadUrl;
}


async function loadRevenueData() {
    try {
        const response = await apiFetch('/api/v1/admin/revenue');
        const result = await response.json();

        if (response.ok && result.status === 'success') {
            const data = result.data;

            document.getElementById('totalRevenueEl').innerText = formatCurrency(data.summary.total_revenue);
            document.getElementById('profitEl').innerText = formatCurrency(data.summary.profit);
            document.getElementById('payoutPendingEl').innerText = formatCurrency(data.summary.payout_pending);

            document.getElementById('report-total-tickets').innerText = data.summary.total_tickets;
            document.getElementById('report-paid-tickets').innerText = data.summary.paid_tickets;
            document.getElementById('report-guest-tickets').innerText = data.summary.guest_tickets;

            const totalTix = data.summary.total_tickets || 1;
            const paidPercent = (data.summary.paid_tickets / totalTix) * 100;
            const guestPercent = (data.summary.guest_tickets / totalTix) * 100;

            document.getElementById('ticket-progress-paid').style.width = `${paidPercent}%`;
            document.getElementById('ticket-progress-guest').style.width = `${guestPercent}%`;

            renderCharts(data.charts);

            allEventsData = data.details;
            currentPage = 1;
            renderTablePage(currentPage);
        }
    } catch (error) {
        console.error("Lỗi lấy dữ liệu doanh thu:", error);
    }
}

function renderCharts(chartsData) {
    if (barChartInstance) barChartInstance.destroy();
    const ctxBar = document.getElementById('barChart').getContext('2d');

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
                borderRadius: 6,
                barPercentage: 0.5
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return formatCurrency(context.raw);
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
                legend: { position: 'bottom' }
            }
        }
    });
}

function renderTablePage(page) {
    const tbody = document.getElementById('revenueTableBody');
    tbody.innerHTML = '';

    if (allEventsData.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="text-center text-muted">Chưa có giao dịch nào</td></tr>';
        document.getElementById('paginationContainer').innerHTML = '';
        return;
    }

    const startIndex = (page - 1) * itemsPerPage;
    const endIndex = startIndex + itemsPerPage;
    const paginatedItems = allEventsData.slice(startIndex, endIndex);

    paginatedItems.forEach(item => {
        let statusHtml = '';
        if (item.is_payout_completed) {
            statusHtml = `<span class="badge bg-success bg-opacity-10 text-success border border-success border-opacity-25 px-2 py-1">Đã thanh toán</span>`;
        } else {
            if (item.net_revenue > 0) {
                statusHtml = `<button class="btn btn-warning btn-sm fw-bold shadow-sm" onclick="processPayout(${item.event_id})">Chốt đối soát</button>`;
            } else {
                statusHtml = `<span class="text-muted small">Không có Doanh thu</span>`;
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

    renderPaginationControls();
}

function renderPaginationControls() {
    const paginationContainer = document.getElementById('paginationContainer');
    paginationContainer.innerHTML = '';

    const totalPages = Math.ceil(allEventsData.length / itemsPerPage);
    if (totalPages <= 1) return;

    let startPage = Math.max(1, currentPage - 2);
    let endPage = Math.min(totalPages, currentPage + 2);

    if (currentPage <= 2) {
        endPage = Math.min(totalPages, 5);
    }
    if (currentPage >= totalPages - 1) {
        startPage = Math.max(1, totalPages - 4);
    }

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

async function processPayout(eventId) {
    if (!confirm("Bạn có chắc chắn đã chuyển khoản cho BTC và muốn chốt đối soát sự kiện này?")) return;

    try {
        const response = await apiFetch(`/api/v1/admin/events/${eventId}/payout`, {
            method: 'PUT'
        });
        const result = await response.json();

        if (response.ok) {
            alert(result.message);
            loadRevenueData();
        } else {
            alert("Lỗi: " + result.message);
        }
    } catch (error) {
        console.error("Lỗi:", error);
    }
}