// Hàm fetch có đính kèm token xác thực, dùng chung cho toàn bộ các trang admin/organizer
function apiFetch(url, options = {}) {
    const token = localStorage.getItem('ticketHubToken');
    const headers = options.headers || {};

    // Chỉ set Authorization nếu có token
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    // Không set Content-Type nếu body là FormData (để browser tự set boundary)
    return fetch(url, {
        ...options,
        headers: headers
    });
}

document.addEventListener("DOMContentLoaded", function() {

    // xử lý đăng nhập
    const loginForm = document.getElementById("loginForm");
    if (loginForm) {
        loginForm.addEventListener("submit", async function(e) {
            e.preventDefault();
            const formData = new FormData(this);
            const data = Object.fromEntries(formData.entries());

            const btnSubmit = this.querySelector('button[type="submit"]');
            const originalText = btnSubmit.innerHTML;
            btnSubmit.innerHTML = '<span class="spinner-border spinner-border-sm"></span> đang xử lý...';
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

                    alert(result.message);

                    if (result.user.role === 'admin') {
                        window.location.href = '/admin';
                    } else if (result.user.role === 'organizer') {
                        window.location.href = '/organizer';
                    } else {
                        window.location.href = '/';
                    }
                } else {
                    alert("lỗi: " + result.message);
                }
            } catch (error) {
                console.error("lỗi:", error);
                alert("không thể kết nối đến máy chủ");
            } finally {
                btnSubmit.innerHTML = originalText;
                btnSubmit.disabled = false;
            }
        });
    }

    // xử lý đăng ký
    const registerForm = document.getElementById("registerForm");
    if (registerForm) {
        registerForm.addEventListener("submit", function(event) {
             const passwordInputs = this.querySelectorAll("input[type='password']");
             if (passwordInputs.length > 0) {
                 const password = passwordInputs[0].value;
                 if (password.length < 6) {
                     alert("mật khẩu phải từ 6 kí tự");
                     event.preventDefault();
                     event.stopImmediatePropagation();
                     return;
                 }
             }
        });

        const roleSelect = document.getElementById('roleSelect');
        const organizerFields = document.getElementById('organizerFields');
        const companyInput = document.getElementById('companyInput');

        if(roleSelect && organizerFields) {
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
                alert("mật khẩu xác nhận không khớp");
                return;
            }

            const btnSubmit = document.getElementById('btnSubmit');
            const originalText = btnSubmit.innerHTML;
            btnSubmit.innerHTML = '<span class="spinner-border spinner-border-sm"></span> đang xử lý...';
            btnSubmit.disabled = true;

            const formData = new FormData(this);

            try {
                const response = await fetch('/api/v1/auth/register', {
                    method: 'POST',
                    body: formData
                });

                const result = await response.json();

                if (response.ok) {
                    alert(result.message + "\ntạo tài khoản thành công! " );
                    window.location.href = '/login';
                } else {
                    alert("lỗi: " + result.message);
                }
            } catch (error) {
                console.error('lỗi:', error);
                alert("không thể kết nối đến máy chủ");
            } finally {
                btnSubmit.innerHTML = originalText;
                btnSubmit.disabled = false;
            }
        });
    }

    // xử lý giao diện header động
    const token = localStorage.getItem('ticketHubToken');
    const userDataStr = localStorage.getItem('ticketHubUser');

    const headerAuthArea = document.getElementById('headerAuthArea');
    const headerAdminArea = document.getElementById('headerAuthAreaAdmin');

    if (token && userDataStr) {
        const user = JSON.parse(userDataStr);
        const isAdmin = user.role === 'admin';
        const greeting = isAdmin ? `admin ${user.name}` : user.name;

        const htmlContent = `
            <div class="d-flex align-items-center">
                <span class="me-3 fw-bold ${headerAdminArea ? 'text-white' : 'text-dark'}">Xin chào, ${greeting}!</span>
                <img src="${user.avatar || '/images/default-avatar.png'}" alt="avatar" class="rounded-circle me-3" width="38" height="38" style="object-fit: cover; border: 2px solid ${headerAdminArea ? '#ffeb3b' : '#00b14f'};">
                <button id="btnLogout" class="btn ${headerAdminArea ? 'btn-outline-light' : 'btn-outline-danger'} btn-sm" style="border-radius: 20px;">Đăng xuất</button>
            </div>
        `;

        if (headerAuthArea) headerAuthArea.innerHTML = htmlContent;
        if (headerAdminArea) headerAdminArea.innerHTML = htmlContent;

        document.addEventListener('click', function(e) {
            if (e.target && e.target.id === 'btnLogout') {
                localStorage.removeItem('ticketHubToken');
                localStorage.removeItem('ticketHubUser');
                window.location.href = '/login';
            }
        });
    } else {
        // nếu chưa đăng nhập mà lọt vào trang admin
        if (headerAdminArea) {
            headerAdminArea.innerHTML = `<a href="/login" class="btn btn-warning btn-sm fw-bold" style="border-radius: 20px;">Đăng nhập với tư cách quản trị</a>`;
        }
    }
});