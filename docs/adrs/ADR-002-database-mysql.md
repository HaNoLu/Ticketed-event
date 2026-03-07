\# ADR-002: Lựa chọn Cơ sở dữ liệu (MySQL)



\## Trạng thái

Accepted



\## Bối cảnh

Nghiệp vụ cốt lõi của hệ thống là đặt vé và giữ chỗ. Điều này đòi hỏi tính toàn vẹn dữ liệu cực kỳ khắt khe, không được phép xảy ra hiện tượng "Overbooking" (bán một ghế cho hai người) khi có lượng truy cập đồng thời lớn.



\## Quyết định

Sử dụng hệ quản trị Cơ sở dữ liệu quan hệ MySQL.



\## Lý do

1\. Có kinh nghiệm làm việc với MySQL trong các môn học trước.

2\. Dễ quản lý, triển khai công cụ.



\## Hệ quả

\- Tích cực: Dữ liệu nhất quán, an toàn tuyệt đối. Container MySQL khởi động trên Docker rất nhanh và ổn định.

\- Tiêu cực: Lược đồ (Schema) cứng nhắc, cần thiết kế chuẩn hóa (Normalization) kỹ lưỡng từ đầu để tránh phải migration (đổi cấu trúc) nhiều lần.



\## Ngày quyết định

2026-03-07

