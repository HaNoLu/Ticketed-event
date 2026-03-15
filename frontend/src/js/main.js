// doi load xong html roi moi bat js
document.addEventListener("DOMContentLoaded", function() {

    // tim the form trong trang
    const authForm = document.querySelector("form");

    if (authForm) {
        authForm.addEventListener("submit", function(event) {

            // check do dai mat khau
            const passwordInputs = authForm.querySelectorAll("input[type='password']");
            if (passwordInputs.length > 0) {
                const password = passwordInputs[0].value;
                if (password.length < 6) {
                    alert("loi: mat khau phai co it nhat 6 ky tu");
                    event.preventDefault(); // chan form khong cho gui
                    return;
                }
            }

            // check dinh dang so dien thoai neu co
            const phoneInput = authForm.querySelector("input[type='tel']");
            if (phoneInput) {
                const phone = phoneInput.value;
                const phoneRegex = /^(0[3|5|7|8|9])+([0-9]{8})$/;
                if (!phoneRegex.test(phone)) {
                    alert("loi: so dien thoai khong hop le, nhap lai di");
                    event.preventDefault(); // chan form
                    return;
                }
            }

            // bao console la da ok
            console.log("form ok, chuan bi day len server");
        });
    }
});