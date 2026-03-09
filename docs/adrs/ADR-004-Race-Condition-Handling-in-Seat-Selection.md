# ADR-004: Giải pháp xử lý tranh chấp (Race Condition) khi chọn ghế

## Trạng thái
**Accepted**

## Bối cảnh
Trong các sự kiện có lượng quan tâm lớn, nhiều người dùng có thể cùng nhấn chọn một vị trí ghế ngồi tại cùng một thời điểm thông qua giao diện JavaScript. Nếu không có cơ chế kiểm soát, hệ thống có thể xảy ra tình trạng **Double Booking** (hai người cùng thanh toán và sở hữu một ghế), gây ra lỗi nghiêm trọng về nghiệp vụ và dữ liệu. Là sinh viên tại **Open University**, nhóm cần áp dụng các kỹ thuật khóa dữ liệu chuyên sâu để đảm bảo tính toàn vẹn cho đồ án.

## Quyết định
Sử dụng kết hợp **Distributed Locking (Redis)** và **Pessimistic Locking (Khóa bi quan)** trong Database:

1. **Khóa tạm thời (Redis Lock)**: Khi khách hàng nhấn chọn ghế trên trình duyệt, Flask sẽ tạo một "Lock" trên **Redis** với thời gian hết hạn (TTL) là 10 phút. Trong thời gian này, các yêu cầu chọn cùng vị trí ghế đó từ người dùng khác sẽ bị từ chối ngay lập tức.
2. **Khóa dữ liệu cuối cùng (DB Transaction)**: Tại thời điểm xác nhận thanh toán, sử dụng lệnh `SELECT ... FOR UPDATE` trong SQLAlchemy để khóa dòng dữ liệu của ghế đó, đảm bảo chỉ có duy nhất một tiến trình được phép cập nhật trạng thái sang "Đã bán".



## Lý do
* **Đảm bảo tính ACID**: Đảm bảo tính nhất quán tuyệt đối, ngăn chặn hoàn toàn việc đặt trùng ghế.
* **Giảm tải cho Database**: Việc sử dụng Redis giúp chặn các yêu cầu tranh chấp ngay từ lớp ứng dụng, tránh gây áp lực truy vấn không cần thiết xuống MySQL/PostgreSQL.
* **Tận dụng hệ sinh thái Python**: Thư viện `redis-py` hỗ trợ triển khai cơ chế khóa này rất hiệu quả và dễ tích hợp vào Flask.

## Hệ quả
* **Tích cực**: Bảo vệ toàn vẹn dữ liệu giao dịch; tạo niềm tin cho người dùng khi sử dụng hệ thống.
* **Tiêu cực**: Tăng độ phức tạp của mã nguồn (phải xử lý các trường hợp giải phóng khóa khi người dùng hủy đơn hàng hoặc hết thời gian thanh toán).

## Ngày quyết định
2026-03-09
