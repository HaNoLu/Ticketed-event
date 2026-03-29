
document.addEventListener("DOMContentLoaded", function() {

    // logic đăng nhập
    const loginForm = document.getElementById("loginForm");
    if (loginForm) {
        loginForm.addEventListener("submit", async function(e) {
            e.preventDefault(); // chặn reload trang

            // lấy dữ liệu form
            const formData = new FormData(this);
            const data = Object.fromEntries(formData.entries());

            // đổi trạng thái nút
            const btnSubmit = this.querySelector('button[type="submit"]');
            const originalText = btnSubmit.innerHTML;
            btnSubmit.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Đang xử lý...';
            btnSubmit.disabled = true;

            try {
                // gọi api login
                const response = await fetch('/api/v1/auth/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(data)
                });

                const result = await response.json();

                if (response.ok) {
                    // lưu token và user
                    localStorage.setItem('ticketHubToken', result.access_token);
                    localStorage.setItem('ticketHubUser', JSON.stringify(result.user));

                    alert(result.message);

                    // chuyển hướng theo role
                    if (result.user.role === 'admin') {
                        window.location.href = '/admin'; // chuyển trang admin
                    } else if (result.user.role === 'organizer') {
                        window.location.href = '/organizer'; // chuyển trang btc
                    } else {
                        window.location.href = '/'; // chuyển trang chủ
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

    // logic đăng ký
    const registerForm = document.getElementById("registerForm");
    if (registerForm) {

        // kiểm tra độ dài mk
        registerForm.addEventListener("submit", function(event) {
             const passwordInputs = this.querySelectorAll("input[type='password']");
             if (passwordInputs.length > 0) {
                 const password = passwordInputs[0].value;
                 if (password.length < 6) {
                     alert("mật khẩu phải từ 6 kí tự");
                     event.preventDefault();
                     event.stopImmediatePropagation(); // dừng thực thi
                     return;
                 }
             }
        });

        // ẩn hiện form btc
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

        // xem trước avatar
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

        // xử lý gửi form
        registerForm.addEventListener('submit', async function(e) {
            e.preventDefault();

            // kiểm tra mk khớp
            const pwd = document.getElementById('pwd').value;
            const confirmPwd = document.getElementById('confirm_pwd').value;
            if (pwd !== confirmPwd) {
                alert("mật khẩu xác nhận không khớp");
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

    // xử lý giao diện header
    const token = localStorage.getItem('ticketHubToken');
    const userDataStr = localStorage.getItem('ticketHubUser');
    const headerAuthArea = document.getElementById('headerAuthArea');

    if (token && userDataStr && headerAuthArea) {
        // parse thông tin user
        const user = JSON.parse(userDataStr);

        // render html user
        headerAuthArea.innerHTML = `
            <span class="me-3 fw-bold text-dark">Xin chào, ${user.name}!</span>
            <img src="${user.avatar}" alt="Avatar" class="rounded-circle me-3" width="40" height="40" style="object-fit: cover; border: 2px solid #00b14f;">
            <button id="btnLogout" class="btn btn-outline-danger btn-sm" style="border-radius: 20px;">Đăng xuất</button>
        `;

        // xử lý nút đăng xuất
        document.getElementById('btnLogout').addEventListener('click', function() {
            // xóa local storage
            localStorage.removeItem('ticketHubToken');
            localStorage.removeItem('ticketHubUser');

            // reload lại trang
            window.location.reload();
        });
    }
});