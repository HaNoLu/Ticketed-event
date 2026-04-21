## \# ADR-005: Xác thực và Phân quyền bằng JSON Web Token (JWT)

## 

## \## Trạng thái

## Accepted

## 

## \## Bối cảnh

## Hệ thống TicketHub phục vụ 3 nhóm đối tượng hoàn toàn khác nhau (Customer, Organizer, Admin) với các quyền hạn riêng biệt. Hệ thống cần một cơ chế xác thực an toàn, nhẹ gọn, và có thể dễ dàng giao tiếp giữa Frontend (giao diện Web) và Backend API mà không bị phụ thuộc vào trạng thái của Server.

## 

## \## Quyết định

## Sử dụng JSON Web Token (JWT) thông qua thư viện flask\_jwt\_extended thay vì sử dụng cơ chế Session/Cookie truyền thống lưu trên Server.

## 

## \## Lý do

## 1\. Đảm bảo tính Stateless (Phi trạng thái): Backend không cần lưu trữ danh sách các session đang đăng nhập vào Database hay RAM, giúp tiết kiệm tối đa tài nguyên Server.

## 2\. Tối ưu xử lý giao diện: Payload của JWT cho phép đính kèm sẵn thông tin cơ bản của user (ID, Role, Name), giúp Frontend giải mã token và điều hướng UI ngay lập tức (ví dụ: giấu nút Admin đối với Customer) mà không cần gọi thêm API.

## 3\. Là chuẩn mực cho RESTful API, dễ dàng mở rộng và tái sử dụng Backend nếu sau này nhóm phát triển thêm các nền tảng khác như Mobile App.

## 

## \## Hệ quả

## \- Tích cực: Hiệu năng xác thực cao, giảm tải truy vấn cho Database ở mỗi request và giúp hệ thống dễ dàng mở rộng (scale).

## \- Tiêu cực: Khó khăn trong việc "thu hồi" (revoke) Token trước khi nó hết hạn. Khi đăng xuất chỉ xóa được Token ở phía Client, nếu Token bị lộ trước thời điểm hết hạn (1 ngày) thì kẻ gian vẫn có thể dùng nó để gọi API (cần tích hợp thêm Redis blacklist nếu muốn khắc phục triệt để).

## 

## \## Ngày quyết định

## 2026-03-10

