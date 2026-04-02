# ADR-003: Xử lý bất đồng bộ bằng Message Queue (RabbitMQ)

## Trạng thái
**Accepted**

## Bối cảnh
Hệ thống cần gửi email vé điện tử cho khách hàng sau khi đặt vé thành công. Việc kết nối với các dịch vụ SMTP (như Gmail hoặc SendGrid) thường có độ trễ lớn (từ 2-5 giây), làm chậm thời gian phản hồi của API đặt vé và gây trải nghiệm không tốt cho người dùng. Là sinh viên tại **Open University**, nhóm cần triển khai một giải pháp chuẩn công nghiệp để giải quyết vấn đề hiệu năng này.

## Quyết định
Sử dụng **RabbitMQ** làm trung gian để xử lý tác vụ gửi email theo mô hình bất đồng bộ (Asynchronous):

* **Producer (Flask API)**: Sau khi lưu giao dịch vào cơ sở dữ liệu, API sẽ đẩy thông tin vé vào một **Queue** (hàng đợi) trong RabbitMQ và trả về phản hồi "Thành công" ngay lập tức cho khách hàng.
* **Consumer (Worker Python)**: Một script Python chạy độc lập sẽ liên tục lắng nghe Queue này. Khi có tin nhắn mới, nó sẽ lấy dữ liệu và thực hiện việc gọi dịch vụ SMTP để gửi email thực tế.



## Lý do
* **Tối ưu hiệu năng**: Giảm thiểu thời gian chờ đợi (Latency) cho người dùng tại giao diện JavaScript, giúp luồng đặt vé không bị gián đoạn.
* **Tính bền vững (Resilience)**: Nếu dịch vụ email gặp sự cố, tin nhắn vẫn được lưu an toàn trong RabbitMQ và sẽ được xử lý lại (Retry) khi dịch vụ hoạt động trở lại.
* **Tận dụng thế mạnh Python**: Nhóm có nền tảng và sở thích lập trình **Python**, việc viết Worker bằng thư viện `pika` rất đơn giản và hiệu quả.

## Hệ quả
* **Tích cực**: Trải nghiệm người dùng mượt mà hơn; hệ thống có khả năng mở rộng (Scale) dễ dàng bằng cách tăng số lượng Worker nếu lượng vé bán ra tăng đột biến.
* **Tiêu cực**: Tăng thêm một thành phần hạ tầng (RabbitMQ Server) cần phải quản lý và cài đặt trong hệ thống.

## Ngày quyết định
2026-03-09
