const API_BASE_URL = 'http:

let selectedSeats = [];
let eventId = null;
let currentSeatData = null;

async function getEventData(id) {
    try {
        const response = await fetch(`${API_BASE_URL}/events/${id}`);
        if (!response.ok) throw new Error("Không thể lấy thông tin sự kiện");
        const result = await response.json();
        return result.data;
    } catch (error) {
        console.error("Lỗi Fetch Event:", error);
        return null;
    }
}

async function fetchSeats() {
    if (!eventId) return;
    try {
        const response = await fetch(`${API_BASE_URL}/events/${eventId}/seats`);
        if (!response.ok) throw new Error("Không tìm thấy thông tin chỗ ngồi");
        const result = await response.json();
        
        if (result.status === 'success' && result.data.seats) {
            renderSeats(result.data);
        }
    } catch (error) {
        console.error("Lỗi Fetch Seats:", error);
    }
}

function renderSeats(seatData) {
    const container = document.getElementById('seat-map-container');
    if (!container || !seatData || !seatData.seats) return;

    
    const rows = {};
    seatData.seats.forEach(seat => {
        const rowName = seat.seat_name.match(/^[A-Z]+/)[0];
        if (!rows[rowName]) rows[rowName] = { seats: [], type: seat.ticket_type_name };
        rows[rowName].seats.push(seat);
    });

    
    let layoutType = 'horizontal';
    if (rows['A']) {
        const count = rows['A'].seats.length;
        if (count === 12) layoutType = 'arc';
        if (count === 14) layoutType = 'hybrid';
    }

    
    container.innerHTML = '';
    container.style.maxWidth = '100%';
    container.style.overflowX = 'auto';
    container.style.padding = '20px';

    
    const createSeatBtn = (seat) => {
        const btn = document.createElement('button');
        const isSelected = selectedSeats.some(s => s.id === seat.seat_id);
        const isSold = seat.seat_status === 'SOLD';
        const isLocked = seat.seat_status === 'LOCKED';

        
        btn.className = 'btn p-0 d-flex align-items-center justify-content-center fw-bold shadow-sm';
        btn.style.width = '32px';
        btn.style.height = '32px';
        btn.style.fontSize = '0.65rem';
        btn.style.transition = 'all 0.2s';
        btn.style.flexShrink = '0';
        btn.innerText = seat.seat_name;

        
        if (isSold) {
            btn.style.backgroundColor = '#6c757d';
            btn.style.color = '#fff';
            btn.style.cursor = 'not-allowed';
            btn.disabled = true;
        } else if (isLocked) {
            btn.style.backgroundColor = '#ffc107';
            btn.style.color = '#000';
            btn.style.cursor = 'not-allowed';
            btn.disabled = true;
        } else if (isSelected) {
            btn.style.backgroundColor = '#198754';
            btn.style.color = '#fff';
            btn.style.border = '2px solid #fff';
        } else {
            btn.style.backgroundColor = '#fff';
            btn.style.color = '#198754';
            btn.style.border = '1px solid #198754';
        }

        
        if (!isSold && !isLocked && !isSelected) {
            if (seat.ticket_type_name.includes('VVIP')) btn.style.border = '2px solid #dc3545';
            else if (seat.ticket_type_name.includes('VIP')) btn.style.border = '2px solid #ffc107';
        }

        if (!isSold && !isLocked) {
            btn.onclick = () => toggleSeat(seat, btn);
        }

        return btn;
    };

    
    if (layoutType === 'horizontal') {
        container.style.display = 'block';
        Object.keys(rows).sort().forEach(rowKey => {
            const rowDiv = document.createElement('div');
            rowDiv.className = 'd-flex justify-content-center align-items-center gap-2 mb-2';
            
            const label = document.createElement('div');
            label.className = 'fw-bold me-2 text-end';
            label.style.width = '30px';
            label.style.fontSize = '0.8rem';
            label.innerText = rowKey;
            rowDiv.appendChild(label);

            rows[rowKey].seats.forEach(seat => rowDiv.appendChild(createSeatBtn(seat)));
            container.appendChild(rowDiv);
        });
    } 
    else if (layoutType === 'arc') {
        container.style.display = 'flex';
        container.style.flexDirection = 'column';
        container.style.alignItems = 'center';
        container.style.paddingTop = '40px';
        
        Object.keys(rows).sort().forEach(rowKey => {
            const rowDiv = document.createElement('div');
            rowDiv.className = 'd-flex justify-content-center align-items-center gap-1'; 
            rowDiv.style.marginBottom = '35px';
            
            const seatsInRow = rows[rowKey].seats;
            const middleIndex = (seatsInRow.length - 1) / 2;

            seatsInRow.forEach((seat, index) => {
                const btn = createSeatBtn(seat);
                const distanceToCenter = Math.abs(index - middleIndex);
                const translateY = Math.pow(distanceToCenter, 2) * 1.5;
                btn.style.transform += ` translateY(-${translateY}px)`;
                rowDiv.appendChild(btn);
            });
            container.appendChild(rowDiv);
        });
    }
    else if (layoutType === 'hybrid') {
        container.style.display = 'flex';
        container.style.justifyContent = 'center'; 
        container.style.gap = '25px';
        container.style.padding = '20px';
        container.style.flexDirection = 'row';
        container.style.minWidth = 'max-content';
        
        const leftBlock = document.createElement('div'); 
        leftBlock.style.transform = 'rotate(-5deg)'; 
        leftBlock.style.transformOrigin = 'bottom right';
        leftBlock.className = 'd-flex flex-column gap-2';
        
        const centerBlock = document.createElement('div'); 
        centerBlock.className = 'd-flex flex-column gap-2';
        
        const rightBlock = document.createElement('div'); 
        rightBlock.style.transform = 'rotate(5deg)'; 
        rightBlock.style.transformOrigin = 'bottom left';
        rightBlock.className = 'd-flex flex-column gap-2';
        
        Object.keys(rows).sort().forEach(rowKey => {
            const seatsInRow = rows[rowKey].seats;
            const leftCount = Math.floor(seatsInRow.length * 0.3);
            const rightCount = leftCount;
            const centerCount = seatsInRow.length - leftCount - rightCount;
            
            const addSeatsToBlock = (block, seats, align) => {
                if(seats.length === 0) return;
                const rDiv = document.createElement('div');
                rDiv.className = `d-flex justify-content-${align} gap-1`;
                seats.forEach(s => rDiv.appendChild(createSeatBtn(s)));
                block.appendChild(rDiv);
            };

            addSeatsToBlock(leftBlock, seatsInRow.slice(0, leftCount), 'end');
            addSeatsToBlock(centerBlock, seatsInRow.slice(leftCount, leftCount + centerCount), 'center');
            addSeatsToBlock(rightBlock, seatsInRow.slice(leftCount + centerCount), 'start');
        });
        
        container.appendChild(leftBlock);
        container.appendChild(centerBlock);
        container.appendChild(rightBlock);
    }
}

function toggleSeat(seat, btn) {
    const index = selectedSeats.findIndex(s => s.id === seat.seat_id);

    if (index > -1) {
        selectedSeats.splice(index, 1);
    } else {
        if (selectedSeats.length >= 10) {
            alert("Bạn chỉ được chọn tối đa 10 ghế!");
            return;
        }
        selectedSeats.push({
            id: seat.seat_id, 
            name: seat.seat_name, 
            price: seat.price
        });
    }

    
    updateTicketList();
    
    fetchSeats(); 
}

function updateTicketList() {
    const list = document.getElementById('selected-seats-list');
    const totalEl = document.getElementById('total-price');
    const checkoutBtn = document.getElementById('btn-checkout');

    if (selectedSeats.length === 0) {
        list.innerHTML = '<li class="list-group-item bg-transparent text-muted px-0 text-center italic">Vui lòng chọn ghế</li>';
        totalEl.innerText = '0 đ';
        checkoutBtn.disabled = true;
        return;
    }

    list.innerHTML = selectedSeats.map(s => `
        <li class="list-group-item bg-transparent px-0 d-flex justify-content-between align-items-center">
            <span>Ghế <b>${s.name}</b></span>
            <span class="fw-bold">${new Intl.NumberFormat('vi-VN').format(s.price)} đ</span>
        </li>
    `).join('');

    const total = selectedSeats.reduce((sum, s) => sum + s.price, 0);
    totalEl.innerText = new Intl.NumberFormat('vi-VN').format(total) + ' đ';
    checkoutBtn.disabled = false;
}

function renderEventInfo(event) {
    if (!event) return;
    document.getElementById('event-detail-image').src = event.thumbnail || '../images/default-event.png';
    document.getElementById('event-detail-title').textContent = event.title;
    document.getElementById('event-detail-location').textContent = event.location;

    const date = new Date(event.start_time);
    document.getElementById('event-detail-time').textContent = 
        date.toLocaleTimeString('vi-VN', {hour: '2-digit', minute: '2-digit'}) + " - " + date.toLocaleDateString('vi-VN');

    let minPrice = 0;
    if (event.ticket_types && event.ticket_types.length > 0) {
        minPrice = Math.min(...event.ticket_types.map(t => t.price));
    }
    document.getElementById('event-detail-price').textContent = 
        new Intl.NumberFormat('vi-VN', {style: 'currency', currency: 'VND'}).format(minPrice);

    document.getElementById('event-detail-description').innerHTML = event.description || "Đang cập nhật...";
    if (event.organizer) document.getElementById('organizer-name').textContent = event.organizer.company_name;
}

document.addEventListener('DOMContentLoaded', async () => {
    const urlParams = new URLSearchParams(window.location.search);
    eventId = urlParams.get('id');

    if (!eventId) {
        alert("ID sự kiện không hợp lệ!");
        window.location.href = 'index.html';
        return;
    }

    const eventData = await getEventData(eventId);
    renderEventInfo(eventData);
    
    
    await fetchSeats();
    
    
    setInterval(fetchSeats, 5000);

    document.getElementById('btn-checkout').addEventListener('click', () => {
        const checkoutData = {
            eventId: parseInt(eventId),
            seats: selectedSeats,
            totalPrice: selectedSeats.reduce((sum, s) => sum + s.price, 0)
        };
        sessionStorage.setItem('checkoutData', JSON.stringify(checkoutData));
        window.location.href = '/booking-detail';
    });

    
    const loggedInUser = localStorage.getItem('ticketHubUser');
    if (loggedInUser) {
        document.getElementById('nav-login-item')?.classList.add('d-none');
        document.getElementById('nav-register-item')?.classList.add('d-none');
        const authMenu = document.getElementById('auth-menu');
        if (authMenu) {
            authMenu.classList.remove('d-none');
            authMenu.classList.add('d-flex');
            const userData = JSON.parse(loggedInUser);
            document.getElementById('header-username').textContent = userData.name;
        }
    }
    
    document.getElementById('btn-logout')?.addEventListener('click', () => {
        localStorage.removeItem('ticketHubUser');
        localStorage.removeItem('ticketHubToken');
        window.location.reload();
    });
});

