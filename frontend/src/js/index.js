// File: frontend/src/js/index.js
async function fetchBannerEvents() {
    try {
        const response = await fetch(`${API_BASE_URL}/events/featured?limit=10`);
        if (!response.ok) throw new Error("Lỗi khi tải dữ liệu");
        const data = await response.json();
        return data.data || [];
    } catch (error) {
        console.error("Lỗi khi tải dữ liệu:", error);
        return [];
    }
}

async function fetchEventByCategory(category) {
    try {
        const response = await fetch(`${API_BASE_URL}/events/category/${category}`);
        if (!response.ok) throw new Error("Lỗi khi tải dữ liệu");
        const data = await response.json();
        return data.data || [];
    } catch (error) {
        console.error("Lỗi khi tải dữ liệu:", error);
        return [];
    }
}

function renderBannerEvents(events) {
    const bannerContainer = document.querySelector('.banner-swiper .swiper-wrapper');
    if (!bannerContainer) return;

    const bannerItems = events.slice(0, 4);
    bannerContainer.innerHTML = bannerItems.map(event => `
        <div class="swiper-slide" onclick="goToEventDetail(${event.id})" style="cursor: pointer;" title="${event.title}">
            <img src="${event.thumbnail}" class="w-100 rounded shadow-sm" style="aspect-ratio: 21/9; object-fit: cover;" alt="${event.title}">
        </div>
    `).join('');
}

function renderEventCardList(containerSelector, eventsItems) {
    const container = document.querySelector(containerSelector);
    if (!container) return;

    if (!eventsItems || eventsItems.length === 0) {
        container.innerHTML = `<div class="swiper-slide w-100"><div class="p-3 text-muted">Chưa có sự kiện nào.</div></div>`;
        return;
    }

    container.innerHTML = eventsItems.map(event => {
        const formattedDate = new Date(event.start_time).toLocaleDateString('vi-VN', {
            day: '2-digit', month: 'long', year: 'numeric'
        });
        const priceStr = event.min_price > 0 ? `Từ ${event.min_price.toLocaleString('vi-VN')}đ` : 'Miễn phí';
        const eventId = event.event_id || event.id;

        return `
            <div class="swiper-slide">
                <div class="card h-100 w-100 border-0 shadow-sm" style="cursor:pointer;" onclick="goToEventDetail(${eventId})">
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

document.addEventListener('DOMContentLoaded', async () => {
    const allEvents = await fetchBannerEvents();
    renderBannerEvents(allEvents);

    const [workshopEvents, musicEvents, entertainmentEvents] = await Promise.all([
        fetchEventByCategory('WORKSHOP'),
        fetchEventByCategory('MUSIC'),
        fetchEventByCategory('ENTERTAINMENT')
    ]);

    renderEventCardList('.entertainment-swiper .swiper-wrapper', entertainmentEvents);
    renderEventCardList('.workshop-swiper .swiper-wrapper', workshopEvents);
    renderEventCardList('.music-swiper .swiper-wrapper', musicEvents);

    const specialEvents = [...musicEvents, ...entertainmentEvents, ...allEvents];
    renderEventCardList('.special-swiper .swiper-wrapper', specialEvents);

    new Swiper('.banner-swiper', {
        slidesPerView: 2,
        spaceBetween: 10,
        pagination: { el: '.swiper-pagination', clickable: true },
        navigation: { nextEl: '.swiper-button-next', prevEl: '.swiper-button-prev' },
    });

    const categorySwipers = document.querySelectorAll('.category-swiper');
    categorySwipers.forEach(swiperEl => {
        new Swiper(swiperEl, {
            slidesPerView: 1,
            spaceBetween: 15,
            breakpoints: {
                576: { slidesPerView: 2 },
                768: { slidesPerView: 3 },
                992: { slidesPerView: 4, spaceBetween: 20 }
            },
            navigation: {
                nextEl: swiperEl.querySelector('.swiper-button-next'),
                prevEl: swiperEl.querySelector('.swiper-button-prev')
            },
        });
    });
});