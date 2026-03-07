\# ADR-001: Lựa chọn kiến trúc Layered (Phân tầng)



\## Trạng thái

Accepted



\## Bối cảnh

Hệ thống bán vé sự kiện (Event Ticketing) có quy mô vừa, được phát triển bởi nhóm 3 sinh viên trong thời gian giới hạn là 8 tuần. Nhóm cần kiến trúc giúp phân chia công việc rõ ràng giữa các thành viên, dễ dàng kiểm thử (testing) và bảo trì code.



\## Quyết định

Sử dụng kiến trúc Layered (Phân tầng nguyên khối) bao gồm 3 tầng chính:

\- Presentation Layer: Giao diện người dùng và các API Route/Controller tiếp nhận Request.

\- Business Logic Layer (Service Layer): Xử lý nghiệp vụ lõi (kiểm tra vé, tính tiền, giữ chỗ).

\- Data Access Layer (Repository): Xử lý tương tác với cơ sở dữ liệu MySQL.



\## Lý do

1\. Dễ hiểu và triển khai nhanh chóng cho toàn bộ team.

2\. Tách biệt rõ ràng các concerns (mối quan tâm), ví dụ người làm Database không ảnh hưởng lên code của người làm giao diện.

3\. Dễ bảo trì và viết Unit Test cho từng layer độc lập.

4\. Phù hợp với quy mô dự án thay vì sử dụng Microservices quá phức tạp.



\## Hệ quả

\- Tích cực: Dễ phân chia công việc theo layer (Frontend, Logic, Database).

\- Tiêu cực: Có thể phức tạp hóa các tác vụ CRUD đơn giản (phải viết code qua cả 3 tầng).



\## Ngày quyết định

2026-03-07

