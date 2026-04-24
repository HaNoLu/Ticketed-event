// File: frontend/src/js/main.js
(function checkAccessLevel() {
    const currentPath = window.location.pathname;
    const userStr = localStorage.getItem('ticketHubUser');
    let userRole = 'guest';

    if (userStr) {
        try {
            userRole = JSON.parse(userStr).role;
        } catch (e) {
            console.error("Lỗi đọc dữ liệu user");
        }
    }

    const adminRoutes = ['/admin', '/manage-users', '/approve-events', '/revenue-report'];
    const orgRoutes = ['/organizer', '/manage-events', '/create-event'];

    if (adminRoutes.some(route => currentPath.startsWith(route)) && userRole !== 'admin') {
        alert("Bạn không có quyền truy cập trang quản trị.");
        window.location.href = userRole === 'guest' ? '/login' : '/';
        return;
    }

    if (orgRoutes.some(route => currentPath.startsWith(route)) && userRole !== 'organizer') {
        alert("Bạn không có quyền truy cập trang dành cho ban tổ chức.");
        window.location.href = userRole === 'guest' ? '/login' : '/';
        return;
    }
})();

window.apiFetch = function(url, options = {}) {
    const token = localStorage.getItem('ticketHubToken');
    const headers = options.headers || {};

    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    if (options.body && !(options.body instanceof FormData)) {
        headers['Content-Type'] = 'application/json';
    }

    const fetchOptions = {
        ...options,
        headers: headers
    };

    return fetch(url, fetchOptions).then(response => {
        if (response.status === 401) {
            console.warn("Phiên đăng nhập hết hạn!");
            localStorage.removeItem('ticketHubToken');
            localStorage.removeItem('ticketHubUser');
            window.location.href = '/login';
        }
        return response;
    });
};

document.addEventListener("DOMContentLoaded", function() {
    const loginForm = document.getElementById("loginForm");
    if (loginForm) {
        loginForm.addEventListener("submit", async function(e) {
            e.preventDefault();
            const formData = new FormData(this);
            const data = Object.fromEntries(formData.entries());

            const btnSubmit = this.querySelector('button[type="submit"]');
            const originalText = btnSubmit.innerHTML;
            btnSubmit.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Đang xử lý...';
            btnSubmit.disabled = true;

            try {
                const response = await fetch('/api/v1/auth/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(data)
                });

                const result = await response.json();

                if (response.ok) {
                    localStorage.setItem('ticketHubToken', result.access_token);
                    localStorage.setItem('ticketHubUser', JSON.stringify(result.user));

                    document.cookie = `ticketHubToken=${result.access_token}; path=/; max-age=86400`;

                    alert(result.message);

                    if (result.user.role === 'admin') {
                        window.location.href = '/admin';
                    } else if (result.user.role === 'organizer') {
                        window.location.href = '/organizer';
                    } else {
                        window.location.href = '/';
                    }
                } else {
                    alert("Lỗi: " + result.message);
                }
            } catch (error) {
                console.error("Lỗi:", error);
                alert("Không thể kết nối đến máy chủ");
            } finally {
                btnSubmit.innerHTML = originalText;
                btnSubmit.disabled = false;
            }
        });
    }

    const registerForm = document.getElementById("registerForm");
    if (registerForm) {
        registerForm.addEventListener("submit", function(event) {
            const passwordInputs = this.querySelectorAll("input[type='password']");
            if (passwordInputs.length > 0) {
                const password = passwordInputs[0].value;
                if (password.length < 6) {
                    alert("Mật khẩu phải từ 6 kí tự");
                    event.preventDefault();
                    event.stopImmediatePropagation();
                    return;
                }
            }
        });

        const roleSelect = document.getElementById('roleSelect');
        const organizerFields = document.getElementById('organizerFields');
        const companyInput = document.getElementById('companyInput');

        if (roleSelect && organizerFields) {
            roleSelect.addEventListener('change', function() {
                if (this.value === 'organizer') {
                    organizerFields.style.display = 'block';
                    companyInput.setAttribute('required', 'required');
                } else {
                    organizerFields.style.display = 'none';
                    companyInput.removeAttribute('required');
                }
            });
        }

        const avatarInput = document.getElementById('avatarInput');
        const avatarPreview = document.getElementById('avatarPreview');
        if (avatarInput && avatarPreview) {
            avatarInput.addEventListener('change', function(e) {
                const file = e.target.files[0];
                if (file) {
                    avatarPreview.src = URL.createObjectURL(file);
                }
            });
        }

        registerForm.addEventListener('submit', async function(e) {
            e.preventDefault();

            const pwd = document.getElementById('pwd').value;
            const confirmPwd = document.getElementById('confirm_pwd').value;
            if (pwd !== confirmPwd) {
                alert("Mật khẩu xác nhận không khớp");
                return;
            }

            const btnSubmit = document.getElementById('btnSubmit');
            const originalText = btnSubmit.innerHTML;
            btnSubmit.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Đang xử lý...';
            btnSubmit.disabled = true;

            const formData = new FormData(this);

            try {
                const response = await fetch('/api/v1/auth/register', {
                    method: 'POST',
                    body: formData
                });

                const result = await response.json();

                if (response.ok) {
                    alert(result.message + "\nTạo tài khoản thành công!");
                    window.location.href = '/login';
                } else {
                    alert("Lỗi: " + result.message);
                }
            } catch (error) {
                console.error("Lỗi:", error);
                alert("Không thể kết nối đến máy chủ");
            } finally {
                btnSubmit.innerHTML = originalText;
                btnSubmit.disabled = false;
            }
        });
    }

    const token = localStorage.getItem('ticketHubToken');
    const userDataStr = localStorage.getItem('ticketHubUser');

    const headerAuthArea = document.getElementById('headerAuthArea');
    const headerAdminArea = document.getElementById('headerAuthAreaAdmin');

    if (token && userDataStr) {
        const user = JSON.parse(userDataStr);
        let roleBadge = '';
        let extraMenu = '';

        if (user.role === 'admin') {
            roleBadge = '<span class="badge bg-danger">Quản trị viên</span>';
            extraMenu = `
                <li><a class="dropdown-item py-2 fw-bold text-danger" href="/admin">Quản trị hệ thống</a></li>
                <li><hr class="dropdown-divider"></li>
            `;
        } else if (user.role === 'organizer') {
            roleBadge = '<span class="badge bg-primary">Ban tổ chức</span>';
            extraMenu = `
                <li><a class="dropdown-item py-2 fw-bold text-primary" href="/organizer">Quản lý sự kiện</a></li>
                <li><hr class="dropdown-divider"></li>
            `;
        } else {
            roleBadge = '<span class="badge bg-success">Thành viên</span>';
        }

        const htmlContent = `
            <div class="dropdown">
                <a class="nav-link dropdown-toggle d-flex align-items-center text-white text-decoration-none" href="#" role="button" data-bs-toggle="dropdown">
                    <img src="${user.avatar || '/images/default-avatar.png'}" class="rounded-circle me-2 bg-white" width="35" height="35" style="object-fit: cover;">
                    <span class="fw-bold">${user.name}</span>
                </a>
                <ul class="dropdown-menu dropdown-menu-end shadow border-0 mt-2" style="min-width: 220px; border-radius: 10px;">
                    <li class="px-3 py-2 text-center">
                        <div class="fw-bold fs-6 text-dark">${user.name}</div>
                        <div class="text-muted small mb-2">@${user.username || 'user'}</div>
                        ${roleBadge}
                    </li>
                    <li><hr class="dropdown-divider"></li>
                    ${extraMenu}
                    <li><a class="dropdown-item py-2" href="/profile">Hồ sơ cá nhân</a></li>
                    <li><a class="dropdown-item py-2" href="/history">Lịch sử đặt vé</a></li>
                    <li><hr class="dropdown-divider"></li>
                    <li><a class="dropdown-item py-2 text-danger" href="#" id="btnLogout">Đăng xuất</a></li>
                </ul>
            </div>
        `;

        if (headerAuthArea) headerAuthArea.innerHTML = htmlContent;
        if (headerAdminArea) headerAdminArea.innerHTML = htmlContent;

        document.addEventListener('click', function(e) {
            if (e.target && e.target.id === 'btnLogout') {
                localStorage.removeItem('ticketHubToken');
                localStorage.removeItem('ticketHubUser');
                document.cookie = "ticketHubToken=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;";
                window.location.href = '/login';
            }
        });
    } else {
        if (headerAdminArea) {
            headerAdminArea.innerHTML = `<a href="/login" class="btn btn-warning btn-sm fw-bold" style="border-radius: 20px;">Đăng nhập với tư cách quản trị</a>`;
        }
    }
});