-- =========================
-- CẬP NHẬT THUMBNAIL CHO EVENTS (xen kẽ 2 ảnh)
-- =========================
UPDATE events
SET thumbnail = CASE 
    WHEN (id % 2) = 1 THEN 'https://res.cloudinary.com/dmhnfoc9i/image/upload/v1774104712/1_lnmafr.jpg'
    WHEN (id % 2) = 0 THEN 'https://res.cloudinary.com/dmhnfoc9i/image/upload/v1774104712/2_lupigx.jpg'
END
WHERE id BETWEEN 4001 AND 4200;


-- =========================
-- CẬP NHẬT AVATAR CHO USER (xen kẽ 3 ảnh)
-- =========================
UPDATE user
SET avatar = CASE 
    WHEN (id % 3) = 0 THEN 'https://res.cloudinary.com/dmhnfoc9i/image/upload/v1775148489/lion_a5dtkm.png'
    WHEN (id % 3) = 1 THEN 'https://res.cloudinary.com/dmhnfoc9i/image/upload/v1775148489/chicken_kd4cgl.png'
    WHEN (id % 3) = 2 THEN 'https://res.cloudinary.com/dmhnfoc9i/image/upload/v1775148489/astronaut_foazbp.png'
END
WHERE id > 0;  