## ADR-004: Chiến lược triển khai hệ thống bằng Container (Docker)

## Trạng thái

Accepted

## Bối cảnh

Hệ thống bán vé sự kiện bao gồm nhiều thành phần công nghệ khác nhau: ứng dụng backend viết bằng Python (Flask), cơ sở dữ liệu MySQL và hệ thống hàng đợi RabbitMQ. Trong quá trình làm việc nhóm, việc mỗi thành viên phải tự cài đặt thủ công và cấu hình cho từng môi trường (phiên bản Python, port MySQL, RabbitMQ server) tốn nhiều thời gian và thường xuyên dẫn đến xung đột, gây ra lỗi "chạy được trên máy tôi nhưng lỗi trên máy bạn".

## Quyết định

Sử dụng Docker và Docker Compose làm công cụ đóng gói và phối hợp triển khai cho toàn bộ hệ thống:

* Đóng gói ứng dụng (Dockerfile): Tạo file cấu hình để đóng gói mã nguồn Flask, môi trường Python và các thư viện phụ thuộc thành một image độc lập.
* Phối hợp dịch vụ (Docker Compose): Sử dụng file docker-compose.yml để định nghĩa và liên kết tất cả các container cần thiết bao gồm Backend API, MySQL và RabbitMQ.
* Mạng nội bộ (Docker Network): Cấu hình mạng ảo dùng chung để các container giao tiếp an toàn với nhau thông qua tên dịch vụ thay vì địa chỉ IP cụ thể.

## Lý do

1. Đảm bảo mã nguồn chạy chính xác giống nhau trên mọi máy tính.
2. Đáp ứng đúng yêu cầu của đồ án, cho phép khởi động toàn bộ hệ thống (Database, Message Queue, API) chỉ bằng một lệnh docker-compose up duy nhất.
3. Mỗi dịch vụ chạy trong một vùng chứa độc lập, không gây xung đột cổng (port) hoặc phiên bản với các phần mềm khác trên máy chủ vật lý.

## Hệ quả

* Tích cực: Tối ưu hóa quy trình làm việc nhóm, rút ngắn thời gian thiết lập dự án và tạo nền tảng vững chắc để tích hợp CI/CD (GitHub Actions pipeline).
* Tiêu cực: Yêu cầu các thành viên phải dành thời gian tìm hiểu kiến thức cơ bản về Docker và tiêu tốn thêm một phần tài nguyên phần cứng (RAM/CPU) để chạy Docker Engine.

## Ngày quyết định

2026-03-11.

