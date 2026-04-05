const API_BASE_URL = '/api/v1';


async function fetchBannerEvents() {
    try {
        const response = await fetch(`${API_BASE_URL}/events/featured?limit=100`);

        if (!response.ok) throw new Error("Lỗi khi tải dữ liệu");
        const data = await response.json();
        console.log(data.data)
        return data.data || [];
    } catch (error) {
        console.error("Lỗi khi tải dữ liệu:", error);
        return [];
    }
}

function renderBannerEvents(events) {
    const bannerContainer = document.querySelector('.banner-swiper .swiper-wrapper');
    if (!bannerContainer) return;

    // Use top 4 items for Banner
    const bannerItems = events.slice(0, 4);
    bannerContainer.innerHTML = bannerItems.map(event => `
        <div class="swiper-slide" onclick="goToEventDetail(${event.id})" style="cursor: pointer;" title="${event.title}">
                <img src="${event.thumbnail}" 
                     class="w-100 rounded shadow-sm" 
                     style="aspect-ratio: 21/9; object-fit: cover;" 
                     alt="${event.title}">
            </a>
        </div>
    `).join('');
}

function renderEventCardList(containerSelector, eventsItems) {
    const container = document.querySelector(containerSelector);
    if (!container) return;

    if (eventsItems.length === 0) {
        container.innerHTML = `<div class="p-3 text-muted">Chưa có sự kiện nào.</div>`;
        return;
    }

    container.innerHTML = eventsItems.map(event => {
        const formattedDate = new Date(event.start_time).toLocaleDateString('vi-VN', {
            day: '2-digit', month: 'long', year: 'numeric'
        });
        const priceStr = event.min_price > 0 ? `Từ ${event.min_price.toLocaleString('vi-VN')}đ` : 'Miễn phí';
        
        return `
            <div class="swiper-slide">
                <div class="card h-100 w-100 border-0 shadow-sm" style="cursor:pointer;" onclick="goToEventDetail(${event.id})">
                    <img src="${event.thumbnail}" class="card-img-top" style="aspect-ratio:4/3; object-fit:cover;" alt="${event.title}">
                    <div class="card-body d-flex flex-column">
                        <h6 class="card-title fw-bold text-dark text-truncate">${event.title}</h6>
                        <div class="event-meta mt-auto pt-3">
                            <div class="event-price fw-bold text-success mb-2">${priceStr}</div>
                            <div class="event-date d-flex align-items-center text-muted" style="font-size: 0.85rem;">
                                <i class="bi bi-calendar-event me-2"></i>
                                <span>${formattedDate}</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }).join('');
}

window.goToEventDetail = function (eventId) {
    window.location.href = `/event-detail?id=${eventId}`;
}

window.goToPage = function (pageUrl){
    window.location.href = pageUrl;
}

document.addEventListener('DOMContentLoaded', async () => {
    const allEvents = await fetchBannerEvents();
    renderBannerEvents(allEvents);

    const workshopEvents = allEvents.filter(e => e.category === 'WORKSHOP');
    const musicEvents = allEvents.filter(e => e.category === 'MUSIC');
    const entertainmentEvents = allEvents.filter(e => e.category === 'ENTERTAINMENT');

    renderEventCardList('.special-swiper .swiper-wrapper', entertainmentEvents.length ? entertainmentEvents : allEvents);
    renderEventCardList('.fu-swiper .swiper-wrapper', allEvents);
    renderEventCardList('.workshop-swiper .swiper-wrapper', workshopEvents);
    renderEventCardList('.concert-swiper .swiper-wrapper', musicEvents);

    const loginItem = document.getElementById('nav-login-item');
    const registerItem = document.getElementById('nav-register-item');
    const authMenu = document.getElementById('auth-menu');
    const userNameEl = document.getElementById('header-username');

    // Kiểm tra trạng thái đăng nhập
    const loggedInUser = localStorage.getItem('ticketHubUser');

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

        // 3. Cập nhật tên và thông số
        const userData = JSON.parse(loggedInUser);
        if (userNameEl && userData.name) {
            userNameEl.textContent = userData.name;
        }
        
        const avatarEl = document.getElementById('header-avatar');
        if (avatarEl && userData.avatar) {
            avatarEl.src = userData.avatar;
        }
        
        const fullNameEl = document.getElementById('header-user-fullname');
        if (fullNameEl && userData.name) {
            fullNameEl.textContent = userData.name;
        }
        
        const usernameEl = document.getElementById('header-user-username');
        if (usernameEl && userData.username) {
            usernameEl.textContent = '@' + userData.username;
        }
        
        const typeEl = document.getElementById('header-user-type');
        if (typeEl && userData.role) {
            const roleMap = {
                'customer': 'Khách Hàng',
                'organizer': 'Ban Tổ Chức',
                'admin': 'Quản Trị Viên'
            };
            typeEl.textContent = roleMap[userData.role] || userData.role.toUpperCase();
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
            localStorage.removeItem('ticketHubUser');
            localStorage.removeItem('ticketHubToken');
            window.location.reload();
        });
    }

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


