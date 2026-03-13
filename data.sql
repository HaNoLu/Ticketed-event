USE event;

-- 1. CHÈN BẢNG GỐC USER (10 người)

INSERT INTO user (id, name, email, phone_number, username, password, type) VALUES
(1, 'Luyến Admin', 'luyen@admin.com', '0901111111', 'admin_luyen', 'hashed123', 'admin'),
(2, 'Ánh Entertainment', 'anh@btc.com', '0902222222', 'btc_anh', 'hashed123', 'organizer'),
(3, 'Thanh Mẫn', 'man@gmail.com', '0903333333', 'man_customer', 'hashed123', 'customer'),
(4, 'Kim Thư', 'thu@gmail.com', '0904444444', 'thu_customer', 'hashed123', 'customer'),
(5, 'Khách VVIP 1', 'vvip1@gmail.com', '0905555555', 'khach_vvip1', 'hashed123', 'customer'),
(6, 'Khách VIP 1', 'vip1@gmail.com', '0906666666', 'khach_vip1', 'hashed123', 'customer'),
(7, 'Khách Thường 1', 'thuong1@gmail.com', '0907777777', 'khach_thuong1', 'hashed123', 'customer'),
(8, 'Khách Thường 2', 'thuong2@gmail.com', '0908888888', 'khach_thuong2', 'hashed123', 'customer'),
(9, 'SpaceSpeakers', 'space@btc.com', '0909999999', 'btc_space', 'hashed123', 'organizer'),
(10, 'Admin Phụ', 'admin2@tickethub.com', '0910000000', 'admin2', 'hashed123', 'admin');

-- ==================================================
-- 2. CHÈN VÀO CÁC BẢNG KẾ THỪA (Ánh xạ từ User ID)
-- ==================================================
-- Admin (ID: 1, 10)
INSERT INTO admin (id, access_level) VALUES (1, 0), (10, 1);

-- Ban tổ chức (ID: 2, 9)
INSERT INTO organizer (id, company_name, bank_account) VALUES 
(2, 'Ánh Production', 'VCB-1122334455'),
(9, 'SpaceSpeakers Group', 'TCB-9988776655');

-- Khách hàng (ID: 3, 4, 5, 6, 7, 8) với các hạng (tier) khác nhau theo Enum
INSERT INTO customer (id, tier) VALUES 
(3, 'VIP'), 
(4, 'MEMBER'), 
(5, 'VVIP'), 
(6, 'VIP'), 
(7, 'MEMBER'), 
(8, 'MEMBER');

-- ==================================================
-- 3. CHÈN SỰ KIỆN (Events)
-- ==================================================
INSERT INTO events (id, organizer_id, title, description, location, start_time, status) VALUES
(1, 2, 'KOSMIK Live Concert 2026', 'Đêm nhạc kỉ niệm 15 năm SpaceSpeakers', 'SVĐ Quân Khu 7', '2026-11-20 20:00:00', 'PUBLISHED'),
(2, 2, 'Workshop Lập trình AI', 'Hướng dẫn ứng dụng AI vào học tập', 'ĐH Mở TP.HCM', '2026-05-15 08:30:00', 'PUBLISHED'),
(3, 9, 'Chill in Dalat', 'Acoustic nhẹ nhàng giữa rừng thông', 'Đà Lạt', '2026-12-25 19:00:00', 'PENDING');

-- ==================================================
-- 4. CHÈN LOẠI VÉ (Ticket Types)
-- ==================================================
INSERT INTO ticket_types (id, event_id, name, price, total_quantity) VALUES
(1, 1, 'VVIP Zone', 3500000.00, 20),
(2, 1, 'GA - Đứng', 1000000.00, 30),
(3, 2, 'Vé Sinh viên', 0.00, 50);

-- ==================================================
-- 5. CHÈN SƠ ĐỒ GHẾ (Tạo 50 ghế cho Sự kiện 1)
-- ==================================================
-- Chèn 20 ghế VVIP (Loại vé 1)
INSERT INTO seats (event_id, ticket_type_id, seat_name, status) VALUES
(1, 1, 'VVIP-01', 'SOLD'), (1, 1, 'VVIP-02', 'SOLD'), (1, 1, 'VVIP-03', 'AVAILABLE'), (1, 1, 'VVIP-04', 'AVAILABLE'), (1, 1, 'VVIP-05', 'AVAILABLE'),
(1, 1, 'VVIP-06', 'AVAILABLE'), (1, 1, 'VVIP-07', 'AVAILABLE'), (1, 1, 'VVIP-08', 'AVAILABLE'), (1, 1, 'VVIP-09', 'AVAILABLE'), (1, 1, 'VVIP-10', 'AVAILABLE'),
(1, 1, 'VVIP-11', 'AVAILABLE'), (1, 1, 'VVIP-12', 'AVAILABLE'), (1, 1, 'VVIP-13', 'AVAILABLE'), (1, 1, 'VVIP-14', 'AVAILABLE'), (1, 1, 'VVIP-15', 'AVAILABLE'),
(1, 1, 'VVIP-16', 'AVAILABLE'), (1, 1, 'VVIP-17', 'AVAILABLE'), (1, 1, 'VVIP-18', 'AVAILABLE'), (1, 1, 'VVIP-19', 'AVAILABLE'), (1, 1, 'VVIP-20', 'AVAILABLE');

-- Chèn 30 ghế Thường (Loại vé 2)
INSERT INTO seats (event_id, ticket_type_id, seat_name, status) VALUES
(1, 2, 'GA-01', 'SOLD'), (1, 2, 'GA-02', 'SOLD'), (1, 2, 'GA-03', 'SOLD'), (1, 2, 'GA-04', 'SOLD'), (1, 2, 'GA-05', 'LOCKED'),
(1, 2, 'GA-06', 'AVAILABLE'), (1, 2, 'GA-07', 'AVAILABLE'), (1, 2, 'GA-08', 'AVAILABLE'), (1, 2, 'GA-09', 'AVAILABLE'), (1, 2, 'GA-10', 'AVAILABLE'),
(1, 2, 'GA-11', 'AVAILABLE'), (1, 2, 'GA-12', 'AVAILABLE'), (1, 2, 'GA-13', 'AVAILABLE'), (1, 2, 'GA-14', 'AVAILABLE'), (1, 2, 'GA-15', 'AVAILABLE'),
(1, 2, 'GA-16', 'AVAILABLE'), (1, 2, 'GA-17', 'AVAILABLE'), (1, 2, 'GA-18', 'AVAILABLE'), (1, 2, 'GA-19', 'AVAILABLE'), (1, 2, 'GA-20', 'AVAILABLE'),
(1, 2, 'GA-21', 'AVAILABLE'), (1, 2, 'GA-22', 'AVAILABLE'), (1, 2, 'GA-23', 'AVAILABLE'), (1, 2, 'GA-24', 'AVAILABLE'), (1, 2, 'GA-25', 'AVAILABLE'),
(1, 2, 'GA-26', 'AVAILABLE'), (1, 2, 'GA-27', 'AVAILABLE'), (1, 2, 'GA-28', 'AVAILABLE'), (1, 2, 'GA-29', 'AVAILABLE'), (1, 2, 'GA-30', 'AVAILABLE');

-- ==================================================
-- 6. CHÈN ĐƠN HÀNG (Mô phỏng khách mua vé)
-- ==================================================
-- Mẫn (ID 3) mua 2 vé VVIP
INSERT INTO orders (id, customer_id, event_id, total_amount, status) VALUES
(1, 3, 1, 7000000.00, 'PAID');

-- Khách VVIP (ID 5) mua 4 vé Thường
INSERT INTO orders (id, customer_id, event_id, total_amount, status) VALUES
(2, 5, 1, 4000000.00, 'PAID');

-- ==================================================
-- 7. CHÈN VÉ ĐIỆN TỬ (Tương ứng với Đơn hàng ở trên)
-- ==================================================
-- Vé của Mẫn (ghế VVIP-01 và VVIP-02)
INSERT INTO tickets (order_id, seat_id, ticket_code, is_checked_in) VALUES
(1, 1, 'QR-VVIP-01-M', FALSE),
(1, 2, 'QR-VVIP-02-M', FALSE);

-- Vé của Khách VVIP (ghế GA-01 đến GA-04)
INSERT INTO tickets (order_id, seat_id, ticket_code, is_checked_in) VALUES
(2, 21, 'QR-GA-01-V', TRUE), -- Giả lập đã check-in
(2, 22, 'QR-GA-02-V', FALSE),
(2, 23, 'QR-GA-03-V', FALSE),
(2, 24, 'QR-GA-04-V', FALSE);