
---

## Auth

| Method | Endpoint | Auth | Mô tả |
|--------|----------|------|-------|
| POST | `/api/v1/auth/register` | Không | Đăng ký tài khoản (Customer/Organizer) |
| POST | `/api/v1/auth/login` | Không | Đăng nhập, nhận JWT Token |
| GET | `/api/v1/auth/me` | JWT | Xem thông tin cá nhân |
| PUT | `/api/v1/auth/me` | JWT | Cập nhật avatar + tên hiển thị (Customer only) |

---

## Events (Public)

| Method | Endpoint | Auth | Mô tả |
|--------|----------|------|-------|
| GET | `/api/v1/events/featured` | Không | Danh sách sự kiện nổi bật |
| GET | `/api/v1/events/search` | Không | Tìm kiếm sự kiện (`?keyword=&date=`) |
| GET | `/api/v1/events/category/{category}` | Không | Sự kiện theo danh mục (MUSIC/WORKSHOP/ENTERTAINMENT) |
| GET | `/api/v1/events/{id}` | Không | Chi tiết sự kiện |
| GET | `/api/v1/events/{id}/seats` | Không | Danh sách ghế + trạng thái (AVAILABLE/LOCKED/SOLD) |

---

## Bookings

| Method | Endpoint | Auth | Mô tả |
|--------|----------|------|-------|
| POST | `/api/v1/bookings` | JWT | Tạo booking, giữ chỗ 5 phút |
| GET | `/api/v1/bookings/{id}` | JWT | Chi tiết đơn hàng |
| GET | `/api/v1/bookings/{id}/payment` | JWT | Lấy QR Code + nội dung chuyển khoản |
| GET | `/api/v1/bookings/{id}/status` | JWT | Kiểm tra trạng thái đơn (PENDING/PAID/FAILED) |

---

## Customer

| Method | Endpoint | Auth | Mô tả |
|--------|----------|------|-------|
| GET | `/api/v1/customer/booking_history` | JWT | Lịch sử đặt vé |

---

## Organizer (Ban Tổ Chức)

| Method | Endpoint | Auth | Mô tả |
|--------|----------|------|-------|
| GET | `/organizer/events` | JWT | Danh sách sự kiện của BTC |
| POST | `/organizer/events/add` | JWT | Tạo sự kiện mới |
| POST | `/organizer/events/edit/{id}` | JWT | Chỉnh sửa sự kiện |
| POST | `/organizer/events/delete/{id}` | JWT | Xóa/Hủy sự kiện |
| GET | `/api/v1/organizer/events/{id}/seats` | JWT | Xem sơ đồ ghế của BTC |
| POST | `/organizer/tickets/add` | JWT | Cấu hình hạng vé + tạo ghế |
| POST | `/organizer/tickets/generate_default/{id}` | JWT | Tạo sơ đồ ghế mẫu (3 kiểu: ngang/vòng cung/kết hợp) |
| POST | `/organizer/tickets/reset/{id}` | JWT | Xóa toàn bộ cấu hình vé |
| POST | `/organizer/tickets/simulate_sales/{id}` | JWT | Giả lập bán hết vé (test) |
| POST | `/organizer/checkin` | JWT | Check-in vé tại cổng |
| GET | `/organizer/revenue` | JWT | Xem doanh thu BTC |

---

## Admin

| Method | Endpoint | Auth | Mô tả |
|--------|----------|------|-------|
| GET | `/api/v1/admin/dashboard` | JWT | Dashboard tổng quan (doanh thu, users, sự kiện chờ duyệt) |
| GET | `/api/v1/admin/events` | JWT | Quản lý tất cả sự kiện |
| PUT | `/api/v1/admin/events/{id}/status` | JWT | Duyệt/Từ chối sự kiện (gửi mail cho BTC) |
| PUT | `/api/v1/admin/events/{id}/payout` | JWT | Chốt đối soát thanh toán cho BTC |
| GET | `/api/v1/admin/users` | JWT | Danh sách người dùng |
| POST | `/api/v1/admin/users` | JWT | Thêm người dùng mới |
| PUT | `/api/v1/admin/users/{id}/status` | JWT | Khóa/Mở khóa tài khoản |
| PUT | `/api/v1/admin/users/{id}/role` | JWT | Đổi quyền người dùng |
| DELETE | `/api/v1/admin/users/{id}` | JWT | Xóa người dùng |
| GET | `/api/v1/admin/revenue` | JWT | Báo cáo doanh thu + biểu đồ (bar/pie) |
| GET | `/api/v1/admin/export/revenue` | JWT | Xuất báo cáo Excel |

---

## Payment Webhook

| Method | Endpoint | Auth | Mô tả |
|--------|----------|------|-------|
| POST | `/api/webhook/sepay` | Bearer Token | Webhook nhận thanh toán từ SePay |

> **Body mẫu:**
> ```json
> {
>   "content": "DH5",
>   "transferAmount": 450000
> }
> ```
> **Header:** `Authorization: Bearer hanolu`

---

## Phân quyền (Roles)

| Role | Quyền hạn |
|------|-----------|
| **Customer** | Xem sự kiện, đặt vé, thanh toán, xem lịch sử, cập nhật hồ sơ |
| **Organizer** | Tạo/xóa sự kiện, cấu hình vé, xem sơ đồ ghế, check-in, xem doanh thu |
| **Admin** | Duyệt sự kiện, quản lý users, báo cáo doanh thu, đối soát, xuất Excel |

---

## HTTP Status Codes

| Code | Ý nghĩa |
|------|---------|
| 200 | Thành công |
| 201 | Tạo mới thành công |
| 400 | Dữ liệu không hợp lệ |
| 401 | Chưa đăng nhập / Token hết hạn |
| 403 | Không có quyền / Tài khoản bị khóa |
| 404 | Không tìm thấy |
| 500 | Lỗi hệ thống |