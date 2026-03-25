-- =======================================================================
-- FILE: data.sql
-- CÔNG DỤNG: Xóa sạch data cũ, tự động nạp hàng ngàn dòng data liên kết (ID 8 chữ số)
-- HƯỚNG DẪN: Mở bằng MySQL Workbench, bôi đen toàn bộ và bấm chạy (⚡)
-- =======================================================================

USE event; -- Sửa lại chữ 'event' nếu database khác

-- 1. Xóa sạch dữ liệu cũ (Tắt check khóa ngoại để không bị lỗi)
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

-- 2. Đổi Delimiter để viết vòng lặp tự động (Stored Procedure)
DELIMITER $$

DROP PROCEDURE IF EXISTS GenerateTicketHubData$$

CREATE PROCEDURE GenerateTicketHubData()
BEGIN
    DECLARE i INT DEFAULT 1;
    DECLARE current_event_id INT;
    DECLARE current_order_id INT;

    -- =================================================
    -- A. TẠO 200 KHÁCH HÀNG (Customer ID: 10000001 -> 10000200)
    -- =================================================
    SET i = 10000001;
    WHILE i <= 10000200 DO
        INSERT INTO user (id, name, email, phone_number, username, password, status, avatar, dob, type)
        VALUES (i, CONCAT('Khách Hàng ', i), CONCAT('customer', i, '@gmail.com'), CONCAT('090', i, '1111'), CONCAT('khachhang', i), 'scrypt:32768:8:1$mockhash', 1, '', '2005-03-08', 'customer');
        INSERT INTO customer (id, tier) VALUES (i, 'MEMBER');
        SET i = i + 1;
    END WHILE;

    -- =================================================
    -- B. TẠO 200 BAN TỔ CHỨC (Organizer ID: 20000001 -> 20000200)
    -- =================================================
    SET i = 20000001;
    WHILE i <= 20000200 DO
        INSERT INTO user (id, name, email, phone_number, username, password, status, avatar, dob, type)
        VALUES (i, CONCAT('Ban Tổ Chức ', i), CONCAT('org', i, '@gmail.com'), CONCAT('091', i, '2222'), CONCAT('btc', i), 'scrypt:32768:8:1$mockhash', 1, '', '1995-01-01', 'organizer');
        INSERT INTO organizer (id, company_name, bank_account) VALUES (i, CONCAT('Công ty Sự Kiện ', i), CONCAT('VCB', i));
        SET i = i + 1;
    END WHILE;

    -- =================================================
    -- C. TẠO 10 ADMIN (Admin ID: 30000001 -> 30000010)
    -- =================================================
    SET i = 30000001;
    WHILE i <= 30000010 DO
        INSERT INTO user (id, name, email, phone_number, username, password, status, avatar, dob, type)
        VALUES (i, CONCAT('Admin ', i), CONCAT('admin', i, '@gmail.com'), CONCAT('098', i, '3333'), CONCAT('admin', i), 'scrypt:32768:8:1$mockhash', 1, '', '2000-10-10', 'admin');
        INSERT INTO admin (id, access_level) VALUES (i, 1);
        SET i = i + 1;
    END WHILE;

    -- =================================================
    -- D. TẠO 200 SỰ KIỆN (Event ID: 4001 -> 4200)
    -- =================================================
    SET i = 4001;
    WHILE i <= 4200 DO
        INSERT INTO events (id, organizer_id, title, thumbnail, description, location, start_time, status)
        VALUES (
            i,
            FLOOR(20000001 + RAND() * 199), -- Gán đại 1 ông BTC bất kỳ (20000001-20000200)
            CONCAT('Đại Nhạc Hội TicketHub Vol.', i),
            CASE -- Gắn 2 cái link ảnh Cloudinary
                WHEN i = 4001 THEN 'https://res.cloudinary.com/dmhnfoc9i/image/upload/v1774104712/1_lnmafr.jpg'
                WHEN i = 4002 THEN 'https://res.cloudinary.com/dmhnfoc9i/image/upload/v1774104712/2_lupigx.jpg'
                ELSE ''
            END,
            CONCAT('Chi tiết sự kiện cực kỳ hoành tráng số ', i),
            'Hội trường Đại học Mở TP.HCM',
            DATE_ADD(NOW(), INTERVAL FLOOR(5 + RAND() * 30) DAY),
            'PUBLISHED'
        );
        SET i = i + 1;
    END WHILE;

    -- =================================================
    -- E. TẠO HẠNG VÉ & GHẾ (Liên kết Sự kiện -> Hạng vé -> Ghế)
    -- =================================================
    SET current_event_id = 4001;
    WHILE current_event_id <= 4050 DO -- Cấp ghế cho 50 sự kiện đầu tiên
        -- 1. Loại vé VIP
        INSERT INTO ticket_types (event_id, name, price, total_quantity) VALUES (current_event_id, 'VIP', 1000000, 5);
        SET @vip_type_id = LAST_INSERT_ID();
        -- Sinh 5 ghế VIP
        INSERT INTO seats (event_id, ticket_type_id, seat_name, status) VALUES
        (current_event_id, @vip_type_id, 'V1', 'AVAILABLE'), (current_event_id, @vip_type_id, 'V2', 'AVAILABLE'),
        (current_event_id, @vip_type_id, 'V3', 'AVAILABLE'), (current_event_id, @vip_type_id, 'V4', 'AVAILABLE'),
        (current_event_id, @vip_type_id, 'V5', 'AVAILABLE');

        -- 2. Loại vé Thường (Standard)
        INSERT INTO ticket_types (event_id, name, price, total_quantity) VALUES (current_event_id, 'Standard', 300000, 10);
        SET @std_type_id = LAST_INSERT_ID();
        -- Sinh 5 ghế thường
        INSERT INTO seats (event_id, ticket_type_id, seat_name, status) VALUES
        (current_event_id, @std_type_id, 'N1', 'AVAILABLE'), (current_event_id, @std_type_id, 'N2', 'AVAILABLE'),
        (current_event_id, @std_type_id, 'N3', 'AVAILABLE'), (current_event_id, @std_type_id, 'N4', 'AVAILABLE'),
        (current_event_id, @std_type_id, 'N5', 'AVAILABLE');

        SET current_event_id = current_event_id + 1;
    END WHILE;

    -- =================================================
    -- F. TẠO ĐƠN HÀNG VÀ VÉ (Liên kết Customer -> Order -> Ticket -> Seat)
    -- =================================================
    -- Đơn hàng 1: Khách 10000001 mua vé VIP sự kiện 4001
    INSERT INTO orders (customer_id, event_id, total_amount, status, created_at, updated_at)
    VALUES (10000001, 4001, 1000000, 'PAID', NOW(), NOW());
    SET current_order_id = LAST_INSERT_ID();

    -- Cập nhật ghế V1 thành Đã Bán
    UPDATE seats SET status = 'SOLD' WHERE event_id = 4001 AND seat_name = 'V1';

    -- Phát hành vé cho Khách 10000001
    SET @seat_v1_id = (SELECT id FROM seats WHERE event_id = 4001 AND seat_name = 'V1');
    INSERT INTO tickets (order_id, seat_id, ticket_code, is_checked_in)
    VALUES (current_order_id, @seat_v1_id, 'TICKET-4001-V1-10000001', 0);

    -- Đơn hàng 2: Khách 10000002 mua vé Thường sự kiện 4002
    INSERT INTO orders (customer_id, event_id, total_amount, status, created_at, updated_at)
    VALUES (10000002, 4002, 300000, 'PAID', NOW(), NOW());
    SET current_order_id = LAST_INSERT_ID();

    UPDATE seats SET status = 'SOLD' WHERE event_id = 4002 AND seat_name = 'N1';
    SET @seat_n1_id = (SELECT id FROM seats WHERE event_id = 4002 AND seat_name = 'N1');

    INSERT INTO tickets (order_id, seat_id, ticket_code, is_checked_in)
    VALUES (current_order_id, @seat_n1_id, 'TICKET-4002-N1-10000002', 0);

END$$

DELIMITER ;

-- 3. Gọi thủ tục chạy 1 phát tự động nhồi ngàn dòng data
CALL GenerateTicketHubData();