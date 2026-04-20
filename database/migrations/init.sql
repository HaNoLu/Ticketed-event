-- Đảm bảo sử dụng đúng database
USE event3;

-- 1. Xóa data cũ (nếu có) để tránh lỗi
SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE tickets;
TRUNCATE TABLE orders;
TRUNCATE TABLE seats;
TRUNCATE TABLE ticket_types;
TRUNCATE TABLE events;
TRUNCATE TABLE admin;
TRUNCATE TABLE organizer;
TRUNCATE TABLE customer;
TRUNCATE TABLE user;
SET FOREIGN_KEY_CHECKS = 1;

-- ==========================================
-- 2. TẠO USER (Mật khẩu mặc định: 123456)
-- Đã dùng mã hash Werkzeug chuẩn của ông
-- ==========================================
INSERT INTO user (id, name, email, phone_number, username, password, status, avatar, dob, type) VALUES
(1, 'Admin Khó Tính', 'admin@tickethub.com', '0901234567', 'admin01', 'scrypt:32768:8:1$CvPnwjsOo87bnIaY$cc8cc2dd4b31acd0931bd1a976bda8ab5f84ba47bf3d27571216bd78bc5234b1957a6cd0ccbe8659dcd186cef507c7bc6b1d5510078bde5fa8ef524bc6c31289', 1, 'https://ui-avatars.com/api/?name=Admin', '2000-01-01', 'admin'),
(2, 'SpaceSpeakers Group', 'spacespeakers@gmail.com', '0912345678', 'org_space', 'scrypt:32768:8:1$CvPnwjsOo87bnIaY$cc8cc2dd4b31acd0931bd1a976bda8ab5f84ba47bf3d27571216bd78bc5234b1957a6cd0ccbe8659dcd186cef507c7bc6b1d5510078bde5fa8ef524bc6c31289', 1, 'https://ui-avatars.com/api/?name=Space+Speakers', '1990-05-15', 'organizer'),
(3, '1900 Le Théâtre', '1900@gmail.com', '0923456789', 'org_1900', 'scrypt:32768:8:1$CvPnwjsOo87bnIaY$cc8cc2dd4b31acd0931bd1a976bda8ab5f84ba47bf3d27571216bd78bc5234b1957a6cd0ccbe8659dcd186cef507c7bc6b1d5510078bde5fa8ef524bc6c31289', 1, 'https://ui-avatars.com/api/?name=1900', '1995-10-20', 'organizer'),
(4, 'Saigon Comedy', 'saigoncomedy@gmail.com', '0999888777', 'org_sgc', 'scrypt:32768:8:1$CvPnwjsOo87bnIaY$cc8cc2dd4b31acd0931bd1a976bda8ab5f84ba47bf3d27571216bd78bc5234b1957a6cd0ccbe8659dcd186cef507c7bc6b1d5510078bde5fa8ef524bc6c31289', 1, 'https://ui-avatars.com/api/?name=Comedy', '2015-01-01', 'organizer'),
(5, 'Thanh Mẫn Customer', 'man@gmail.com', '0934567890', 'cus_man', 'scrypt:32768:8:1$CvPnwjsOo87bnIaY$cc8cc2dd4b31acd0931bd1a976bda8ab5f84ba47bf3d27571216bd78bc5234b1957a6cd0ccbe8659dcd186cef507c7bc6b1d5510078bde5fa8ef524bc6c31289', 1, 'https://ui-avatars.com/api/?name=Thanh+Man', '2005-03-08', 'customer'),
(6, 'Đại Gia District 7', 'daigia@gmail.com', '0945678901', 'cus_vip', 'scrypt:32768:8:1$CvPnwjsOo87bnIaY$cc8cc2dd4b31acd0931bd1a976bda8ab5f84ba47bf3d27571216bd78bc5234b1957a6cd0ccbe8659dcd186cef507c7bc6b1d5510078bde5fa8ef524bc6c31289', 1, 'https://ui-avatars.com/api/?name=Dai+Gia', '1998-12-12', 'customer'),
(7, 'Sinh Viên Nghèo', 'sinhvien@gmail.com', '0911222333', 'cus_sv', 'scrypt:32768:8:1$CvPnwjsOo87bnIaY$cc8cc2dd4b31acd0931bd1a976bda8ab5f84ba47bf3d27571216bd78bc5234b1957a6cd0ccbe8659dcd186cef507c7bc6b1d5510078bde5fa8ef524bc6c31289', 1, 'https://ui-avatars.com/api/?name=Sinh+Vien', '2004-05-05', 'customer');

-- Bơm dữ liệu vào các bảng kế thừa tương ứng
INSERT INTO admin (id, access_level) VALUES (1, 99);

INSERT INTO organizer (id, company_name, bank_account) VALUES
(2, 'SpaceSpeakers Group', 'VCB-123456789'),
(3, '1900 Club Hanoi', 'TCB-987654321'),
(4, 'Saigon Comedy Club', 'MB-000111222');

INSERT INTO customer (id, tier) VALUES
(5, 'MEMBER'),
(6, 'VVIP'),
(7, 'MEMBER');

-- ==========================================
-- 3. TẠO SỰ KIỆN (Đủ thể loại, đủ trạng thái)
-- ==========================================
INSERT INTO events (id, organizer_id, title, thumbnail, description, location, start_time, category, status, is_payout_completed) VALUES
(1, 2, 'KOSMIK Live Concert 2026', 'https://images.unsplash.com/photo-1459749411175-04bf5292ceea?q=80&w=1000&auto=format&fit=crop', 'Concert siêu hoành tráng của SpaceSpeakers', 'Nhà thi đấu Quân Khu 7, HCM', '2026-10-20 19:30:00', 'MUSIC', 'PUBLISHED', 0),
(2, 3, 'EDM Festival: Ravolution', 'https://images.unsplash.com/photo-1540039155732-d6749b9386f6?q=80&w=1000&auto=format&fit=crop', 'Lễ hội âm nhạc điện tử quẩy tung nóc', 'SECC Quận 7, HCM', '2026-12-31 18:00:00', 'MUSIC', 'PUBLISHED', 0),
(3, 2, 'Workshop: Nghệ Thuật Mix & Match', 'https://images.unsplash.com/photo-1544531586-fde5298cdd40?q=80&w=1000&auto=format&fit=crop', 'Chia sẻ kiến thức về âm nhạc và thời trang', 'OU Cơ sở Nguyễn Kiệm', '2026-05-15 08:00:00', 'WORKSHOP', 'PENDING', 0),
(4, 4, 'Độc Thoại Hài: Sài Gòn Có Gì Vui?', 'https://images.unsplash.com/photo-1585699324551-f6c309eedeca?q=80&w=1000&auto=format&fit=crop', 'Show hài độc thoại xả stress cuối tuần', 'Nhà hát Bến Thành', '2026-06-01 20:00:00', 'ENTERTAINMENT', 'PUBLISHED', 0),
(5, 3, 'Acoustic Night: Mưa Tháng Bảy', 'https://images.unsplash.com/photo-1511671782779-c97d3d27a1d4?q=80&w=1000&auto=format&fit=crop', 'Đêm nhạc nhẹ nhàng thư giãn', 'Quán Cafe 1900', '2026-07-15 19:00:00', 'MUSIC', 'CANCELLED', 0);

-- ==========================================
-- 4. TẠO LOẠI VÉ (Ticket Types)
-- ==========================================
INSERT INTO ticket_types (id, event_id, name, price, total_quantity) VALUES
(1, 1, 'VVIP Zone', 5000000.00, 20),
(2, 1, 'VIP Zone', 2500000.00, 50),
(3, 1, 'Standard GA', 800000.00, 200),
(4, 2, 'Early Bird', 300000.00, 100),
(5, 2, 'At Door', 600000.00, 400),
(6, 4, 'Hàng Đầu', 300000.00, 50),
(7, 4, 'Hàng Sau', 150000.00, 100);

-- ==========================================
-- 5. TẠO GHẾ (Seats)
-- Tạo một ma trận ghế để Luyến test giao diện chọn ghế dễ hơn
-- ==========================================
INSERT INTO seats (id, event_id, ticket_type_id, seat_name, status, locked_until) VALUES
-- Event 1: KOSMIK Concert (Ghế VVIP và VIP)
(1, 1, 1, 'VVIP-1', 'SOLD', NULL),
(2, 1, 1, 'VVIP-2', 'SOLD', NULL),
(3, 1, 1, 'VVIP-3', 'AVAILABLE', NULL),
(4, 1, 1, 'VVIP-4', 'AVAILABLE', NULL),
(5, 1, 2, 'VIP-A1', 'SOLD', NULL),
(6, 1, 2, 'VIP-A2', 'AVAILABLE', NULL),
(7, 1, 2, 'VIP-A3', 'LOCKED', '2026-10-15 10:00:00'), -- Có người đang chọn chưa thanh toán
(8, 1, 3, 'STD-01', 'AVAILABLE', NULL),
(9, 1, 3, 'STD-02', 'AVAILABLE', NULL),
-- Event 2: EDM Festival
(10, 2, 4, 'EB-01', 'SOLD', NULL),
(11, 2, 4, 'EB-02', 'SOLD', NULL),
(12, 2, 5, 'AD-01', 'AVAILABLE', NULL),
-- Event 4: Comedy Show
(13, 4, 6, 'A01', 'SOLD', NULL),
(14, 4, 6, 'A02', 'AVAILABLE', NULL),
(15, 4, 7, 'B01', 'AVAILABLE', NULL);

-- ==========================================
-- 6. TẠO ĐƠN HÀNG (Orders)
-- Để test tính toán doanh thu cho Admin và Organizer
-- ==========================================
INSERT INTO orders (id, customer_id, event_id, total_amount, status, created_at, updated_at) VALUES
-- Đại gia mua 2 vé VVIP sự kiện 1 (10 củ)
(1, 6, 1, 10000000.00, 'PAID', '2026-04-01 10:00:00', '2026-04-01 10:05:00'),
-- Mẫn mua 1 vé VIP sự kiện 1 (2 củ rưỡi)
(2, 5, 1, 2500000.00, 'PAID', '2026-04-05 14:00:00', '2026-04-05 14:02:00'),
-- Sinh Viên nghèo ráng mua vé Early Bird sự kiện 2
(3, 7, 2, 600000.00, 'PAID', '2026-04-10 09:00:00', '2026-04-10 09:10:00'),
-- Mẫn mua vé hài độc thoại
(4, 5, 4, 300000.00, 'PAID', '2026-04-15 20:00:00', '2026-04-15 20:01:00'),
-- Đơn hàng đang bị kẹt (PENDING) do lỗi thanh toán
(5, 7, 1, 800000.00, 'PENDING', '2026-04-20 23:00:00', '2026-04-20 23:00:00');

-- ==========================================
-- 7. TẠO VÉ (Tickets)
-- Link Order vào đúng Seat tương ứng
-- ==========================================
INSERT INTO tickets (id, order_id, seat_id, ticket_code, is_checked_in) VALUES
-- 2 vé VVIP của Đại gia
(1, 1, 1, 'TKT-KOS-VVIP1-8899', 1), -- Đã check-in vào cổng
(2, 1, 2, 'TKT-KOS-VVIP2-8800', 0),
-- 1 vé VIP của Mẫn
(3, 2, 5, 'TKT-KOS-VIPA1-7711', 0),
-- 2 vé Early Bird của Sinh viên
(4, 3, 10, 'TKT-EDM-EB01-5544', 0),
(5, 3, 11, 'TKT-EDM-EB02-5555', 0),
-- 1 vé Hài của Mẫn
(6, 4, 13, 'TKT-CMD-A01-1122', 0);