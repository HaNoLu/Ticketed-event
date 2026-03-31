const API_BASE_URL = 'http://127.0.0.1:8000/api/v1';


async function fetchBannerEvents() {
    try {
        const response = await fetch(`${API_BASE_URL}/events/featured`);

        if (!response.ok) throw new Error("Lỗi khi tải dữ liệu");
        const data = await response.json();
        return data.data || [];
    } catch (error) {
        console.error("Lỗi khi tải dữ liệu:", error);
        return [];
    }
}

async function fetchEventsByCategory() {

}


function renderBannerEvents(events) {
    const bannerContainer = document.querySelector('.banner-swiper .swiper-wrapper');
    if (!bannerContainer) return;

    bannerContainer.innerHTML = events.map(event => `
        <div class="swiper-slide" onclick="goToEventDetail(${event.id})" style="cursor: pointer;" title="${event.title}">
                <img src="${event.thumbnail}" 
                     class="w-100 rounded shadow-sm" 
                     style="aspect-ratio: 21/9; object-fit: cover;" 
                     alt="${event.title}">
            </a>
        </div>
    `).join('');
}

window.goToEventDetail = function (eventId) {
    window.location.href = `/event-detail?id=${eventId}`;
}

window.goToPage = function (pageUrl){
    window.location.href = pageUrl;
}

document.addEventListener('DOMContentLoaded', async () => {
    // const [bannerEvents, forYouEvents, workshops, concerts] = await Promise.all([
    //     fetchBannerEvents(),
    //     fetchEventsByCategory('for-you'),
    //     fetchEventsByCategory('workshop'),
    //     fetchEventsByCategory('concert')
    // ])
    const bannerEvents = await fetchBannerEvents()
    renderBannerEvents(bannerEvents);

    document.addEventListener('DOMContentLoaded', () => {
        const loginItem = document.querySelector('a[href="login.html"]')?.parentElement;
        const registerItem = document.querySelector('a[href="register.html"]')?.parentElement;
        const authMenu = document.getElementById('auth-menu');
        const userNameEl = document.getElementById('header-username');

        // Kiểm tra trạng thái đăng nhập
        const loggedInUser = localStorage.getItem('currentUser');

        if (loggedInUser) {
            // --- TRẠNG THÁI: ĐÃ ĐĂNG NHẬP ---
            // 1. Ẩn nút Đăng nhập/Đăng ký
            if (loginItem) loginItem.classList.add('d-none');
            if (registerItem) registerItem.classList.add('d-none');

            // 2. Hiện menu Avatar
            if (authMenu) {
                authMenu.classList.remove('d-none');
                authMenu.classList.add('d-flex');
            }

            // 3. Cập nhật tên
            const userData = JSON.parse(loggedInUser);
            if (userNameEl && userData.name) {
                userNameEl.textContent = userData.name;
            }
        } else {
            // --- TRẠNG THÁI: CHƯA ĐĂNG NHẬP ---
            // 1. Hiện nút Đăng nhập/Đăng ký
            if (loginItem) loginItem.classList.remove('d-none');
            if (registerItem) registerItem.classList.remove('d-none');

            // 2. Ẩn menu Avatar
            if (authMenu) {
                authMenu.classList.remove('d-flex');
                authMenu.classList.add('d-none');
            }
        }

        // Xử lý nút Đăng Xuất
        const btnLogout = document.getElementById('btn-logout');
        if (btnLogout) {
            btnLogout.addEventListener('click', (e) => {
                e.preventDefault();
                localStorage.removeItem('currentUser');
                window.location.reload();
            });
        }
    });

    const swiper = new Swiper('.banner-swiper', {
        slidesPerView: 2,
        spaceBetween: 5,

        pagination: {
            el: '.swiper-pagination',
            clickable: true,
        },

        navigation: {
            nextEl: '.swiper-button-next',
            prevEl: '.swiper-button-prev',
        },


    });
    const specialSwiper = new Swiper('.special-swiper', {
        slidesPerView: 4,
        spaceBetween: 20,
        pagination: {
            el: '.swiper-pagination',
            clickable: true,
        },

        navigation: {
            nextEl: '.swiper-button-next',
            prevEl: '.swiper-button-prev',
        },

    });
    const fuSwiper = new Swiper('.fu-swiper', {
        slidesPerView: 4,
        spaceBetween: 10,


        navigation: {
            nextEl: '.swiper-button-next',
            prevEl: '.swiper-button-prev',
        },
    })
    const workshopSwiper = new Swiper('.workshop-swiper', {
        slidesPerView: 4,
        spaceBetween: 10,


        navigation: {
            nextEl: '.swiper-button-next',
            prevEl: '.swiper-button-prev',
        },
    })
    const concertSwiper = new Swiper('.concert-swiper', {
        slidesPerView: 4,
        spaceBetween: 10,


        navigation: {
            nextEl: '.swiper-button-next',
            prevEl: '.swiper-button-prev',
        },
    })

})


