document.addEventListener("DOMContentLoaded", async function() {
    try {
        const response = await fetch('/api/v1/admin/dashboard');
        if (response.ok) {
            const data = await response.json();
            const stats = data.data;

            document.getElementById('admin-total-revenue').innerText = new Intl.NumberFormat('vi-VN', { style: 'currency', currency: 'VND' }).format(stats.total_revenue);
            document.getElementById('admin-pending-events').innerText = stats.pending_events;
            document.getElementById('admin-new-users').innerText = stats.total_users;
            document.getElementById('admin-tickets-sold').innerText = stats.tickets_sold;

            const eventsBody = document.getElementById('admin-latest-events-body');
            if (eventsBody) {
                if (stats.latest_events.length > 0) {
                    eventsBody.innerHTML = stats.latest_events.map(event => {
                        let statusBadge = '';
                        if (event.status === 'PUBLISHED') statusBadge = '<span class="badge bg-success">Published</span>';
                        else if (event.status === 'CANCELLED') statusBadge = '<span class="badge bg-danger">Cancelled</span>';
                        else statusBadge = '<span class="badge bg-warning text-dark">Pending</span>';

                        return `
                            <tr>
                                <td class="fw-bold">${event.title}</td>
                                <td>${event.organizer_name}</td>
                                <td>${event.start_time}</td>
                                <td>${statusBadge}</td>
                                <td><a href="/approve-events" class="btn btn-outline-success btn-sm">Xem chi tiết</a></td>
                            </tr>
                        `;
                    }).join('');
                } else {
                    eventsBody.innerHTML = '<tr><td colspan="5" class="text-center text-muted">Chưa có sự kiện nào</td></tr>';
                }
            }
        }
    } catch (error) {
        console.error("Lỗi khi tải dashboard stats:", error);
    }
});
