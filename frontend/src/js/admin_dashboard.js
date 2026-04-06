document.addEventListener("DOMContentLoaded", async function() {
    try {
     //fetch,jwt
        const response = await apiFetch('/api/v1/admin/dashboard');

        if (response.ok) {
            const result = await response.json();
            const stats = result.data;

            //money format
            const formatVND = (amount) => new Intl.NumberFormat('vi-VN', { style: 'currency', currency: 'VND' }).format(amount);

            //Cập nhật 4 Thẻ chỉ số
            document.getElementById('admin-total-revenue').innerText = formatVND(stats.total_revenue);
            document.getElementById('admin-payout-pending').innerText = formatVND(stats.payout_pending);
            document.getElementById('admin-pending-events').innerText = stats.pending_events_count;
            document.getElementById('admin-total-users').innerText = stats.total_users;

            //chờ duyệt sk
            const pendingEventsBody = document.getElementById('admin-pending-events-body');
            if (stats.pending_events_list.length > 0) {
                pendingEventsBody.innerHTML = stats.pending_events_list.map(evt => `
                    <tr>
                        <td class="fw-bold text-truncate" style="max-width: 150px;" title="${evt.title}">${evt.title}</td>
                        <td>${evt.organizer_name}</td>
                        <td><span class="badge bg-warning text-dark">Chờ duyệt</span></td>
                        <td><a href="/approve-events" class="btn btn-outline-primary btn-sm"><i class="fas fa-eye"></i></a></td>
                    </tr>
                `).join('');
            } else {
                pendingEventsBody.innerHTML = '<tr><td colspan="4" class="text-center text-muted py-4"><i class="fas fa-check-circle fs-3 text-success mb-2 d-block"></i> Không có sự kiện cần duyệt</td></tr>';
            }

          //đối soát
            const payoutBody = document.getElementById('admin-payout-body');
            if (stats.pending_payout_list.length > 0) {
                payoutBody.innerHTML = stats.pending_payout_list.map(evt => `
                    <tr>
                        <td class="fw-bold text-truncate" style="max-width: 150px;" title="${evt.title}">${evt.title}</td>
                        <td>${evt.organizer_name}</td>
                        <td class="text-danger fw-bold">${formatVND(evt.net_revenue)}</td>
                        <td><a href="/revenue-report" class="btn btn-warning btn-sm fw-bold shadow-sm">Chốt</a></td>
                    </tr>
                `).join('');
            } else {
                payoutBody.innerHTML = '<tr><td colspan="4" class="text-center text-muted py-4"><i class="fas fa-money-check-alt fs-3 text-success mb-2 d-block"></i> Đã thanh toán hết cho BTC</td></tr>';
            }
        }
    } catch (error) {
        console.error("Lỗi khi tải Dashboard:", error);
    }
});