USE event2;

-- =======================================================================
-- 1. XÓA SẠCH DATA CŨ ĐỂ LÀM LẠI TỪ ĐẦU
-- =======================================================================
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

-- =======================================================================
-- 2. TẠO PROCEDURE BƠM DỮ LIỆU
-- =======================================================================
DELIMITER $$

DROP PROCEDURE IF EXISTS GenerateTicketHubData$$

CREATE PROCEDURE GenerateTicketHubData()
BEGIN
    DECLARE i INT;
    DECLARE event_idx INT;
    DECLARE seat_idx INT;
    DECLARE buyer_id INT;
    DECLARE order_val DECIMAL(10,2);
    DECLARE curr_seat_id INT;
    DECLARE current_order_id INT;

    -- =========================
    -- A. TẠO KHÁCH HÀNG (200 User)
    -- =========================
    SET i = 10000001;
    WHILE i <= 10000200 DO
        INSERT INTO user (id, name, email, phone_number, username, password, status, avatar, dob, type)
        VALUES (i, CONCAT('Khách Hàng ', i), CONCAT('customer', i, '@gmail.com'), CONCAT('090', i, '1111'), CONCAT('khachhang', i), 'scrypt:32768:8:1$mockhash', 1, '', '2005-03-08', 'customer');
        INSERT INTO customer (id, tier) VALUES (i, 'MEMBER');
        SET i = i + 1;
    END WHILE;

    -- =========================
    -- B. TẠO BAN TỔ CHỨC (50 User)
    -- =========================
    SET i = 20000001;
    WHILE i <= 20000050 DO
        INSERT INTO user (id, name, email, phone_number, username, password, status, avatar, dob, type)
        VALUES (i, CONCAT('Ban Tổ Chức ', i), CONCAT('org', i, '@gmail.com'), CONCAT('091', i, '2222'), CONCAT('btc', i), 'scrypt:32768:8:1$mockhash', 1, '', '1995-01-01', 'organizer');
        INSERT INTO organizer (id, company_name, bank_account) VALUES (i, CONCAT('Công ty Sự Kiện ', i), CONCAT('VCB', i));
        SET i = i + 1;
    END WHILE;

    -- =========================
    -- C. TẠO ADMIN (5 User)
    -- =========================
    SET i = 30000001;
    WHILE i <= 30000005 DO
        INSERT INTO user (id, name, email, phone_number, username, password, status, avatar, dob, type)
        VALUES (i, CONCAT('Admin ', i), CONCAT('admin', i, '@gmail.com'), CONCAT('098', i, '3333'), CONCAT('admin', i), 'scrypt:32768:8:1$mockhash', 1, '', '2000-10-10', 'admin');
        INSERT INTO admin (id, access_level) VALUES (i, 1);
        SET i = i + 1;
    END WHILE;

    -- =========================
    -- D. TẠO SỰ KIỆN (30 Sự kiện)
    -- =========================
    SET event_idx = 4001;
    WHILE event_idx <= 4030 DO
        INSERT INTO events (id, organizer_id, title, thumbnail, description, location, start_time, status, category, is_payout_completed)
        VALUES (
            event_idx,
            FLOOR(20000001 + RAND() * 50), -- Gán ngẫu nhiên cho 50 BTC
            CONCAT('Đại Nhạc Hội TicketHub Vol.', event_idx),
            'https://res.cloudinary.com/dmhnfoc9i/image/upload/v1774104712/1_lnmafr.jpg',
            'Chi tiết sự kiện âm nhạc cực bùng nổ',
            'Sân vận động Quân Khu 7',
            DATE_ADD(NOW(), INTERVAL FLOOR(-10 + RAND() * 40) DAY), -- Trải dài từ quá khứ đến tương lai
            'PUBLISHED',
            'MUSIC',
            0 -- Mặc định chưa đối soát
        );
        SET event_idx = event_idx + 1;
    END WHILE;

    -- =========================
    -- E. TẠO HẠNG VÉ VÀ GHẾ (Tăng số lượng để ra tiền tỷ)
    -- =========================
    SET event_idx = 4001;
    WHILE event_idx <= 4030 DO
        -- Hạng VIP (20 ghế x 1.500.000đ)
        INSERT INTO ticket_types (event_id, name, price, total_quantity) VALUES (event_idx, 'VIP', 1500000, 20);
        SET @vip_type_id = LAST_INSERT_ID();

        SET seat_idx = 1;
        WHILE seat_idx <= 20 DO
            INSERT INTO seats (event_id, ticket_type_id, seat_name, status) VALUES (event_idx, @vip_type_id, CONCAT('V', seat_idx), 'AVAILABLE');
            SET seat_idx = seat_idx + 1;
        END WHILE;

        -- Hạng Standard (30 ghế x 500.000đ)
        INSERT INTO ticket_types (event_id, name, price, total_quantity) VALUES (event_idx, 'Standard', 500000, 30);
        SET @std_type_id = LAST_INSERT_ID();

        SET seat_idx = 1;
        WHILE seat_idx <= 30 DO
            INSERT INTO seats (event_id, ticket_type_id, seat_name, status) VALUES (event_idx, @std_type_id, CONCAT('S', seat_idx), 'AVAILABLE');
            SET seat_idx = seat_idx + 1;
        END WHILE;

        SET event_idx = event_idx + 1;
    END WHILE;

    -- =========================
    -- F. SIÊU MÔ PHỎNG MUA VÉ (Tạo dòng tiền ảo)
    -- =========================
    SET event_idx = 4001;
    WHILE event_idx <= 4030 DO

        -- Bán ngẫu nhiên từ 15 đến 45 vé cho mỗi sự kiện
        SET seat_idx = 1;
        WHILE seat_idx <= FLOOR(15 + RAND() * 30) DO

            -- Chọn 1 khách ngẫu nhiên
            SET buyer_id = FLOOR(10000001 + RAND() * 200);

            -- Tìm 1 ghế CÒN TRỐNG của sự kiện này
            SET curr_seat_id = (SELECT id FROM seats WHERE event_id = event_idx AND status = 'AVAILABLE' LIMIT 1);

            IF curr_seat_id IS NOT NULL THEN
                -- Lấy giá tiền của ghế đó
                SET order_val = (SELECT price FROM ticket_types tt JOIN seats s ON s.ticket_type_id = tt.id WHERE s.id = curr_seat_id);

                -- 1. Tạo đơn hàng (Trạng thái PAID)
                INSERT INTO orders (customer_id, event_id, total_amount, status, created_at, updated_at)
                VALUES (buyer_id, event_idx, order_val, 'PAID', DATE_SUB(NOW(), INTERVAL FLOOR(RAND() * 15) DAY), NOW());

                SET current_order_id = LAST_INSERT_ID();

                -- 2. Khóa ghế thành SOLD
                UPDATE seats SET status = 'SOLD' WHERE id = curr_seat_id;

                -- 3. In vé
                INSERT INTO tickets (order_id, seat_id, ticket_code, is_checked_in)
                VALUES (current_order_id, curr_seat_id, CONCAT('TK-', event_idx, '-', curr_seat_id, '-', FLOOR(RAND()*10000)), 0);
            END IF;

            SET seat_idx = seat_idx + 1;
        END WHILE;

        -- Giả lập: 40% các sự kiện ĐÃ ĐƯỢC ADMIN CHỐT ĐỐI SOÁT (is_payout_completed = 1)
        IF RAND() < 0.4 THEN
            UPDATE events SET is_payout_completed = 1 WHERE id = event_idx;
        END IF;

        SET event_idx = event_idx + 1;
    END WHILE;

END$$

DELIMITER ;

-- =======================================================================
-- 3. THỰC THI PROCEDURE
-- =======================================================================
CALL GenerateTicketHubData();