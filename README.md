# TicketHub - Hệ thống bán vé sự kiện (A3)
# Nhóm 9
## Mô tả
Hệ thống bán vé sự kiện trực tuyến cho phép:
- **Khách hàng:** Tìm kiếm sự kiện, chọn ghế, đặt vé, thanh toán qua QR
- **Ban tổ chức:** Tạo sự kiện, quản lý vé, check-in, xem doanh thu
- **Admin:** Duyệt sự kiện, quản lý người dùng, báo cáo doanh thu

## Thành viên nhóm 9:
| MSSV | Họ tên | Vai trò |
|------|--------|---------|
| 2351050100 | Nguyễn Thanh Mẫn | Trưởng nhóm - Backend-Frontend, Admin Services, Docker, DevOps,CI GITHUB ACTION,Documents |
| 2351010012 | Trần Minh Ánh | Frontentend-Backend, Customers Services, Landing pages,Documents|
| 2351010120 | Hoàng Ngọc Luyến | Frontend-Backend,Documents,Orgainizer Services,Documents |

## Công nghệ sử dụng
| Thành phần | Công nghệ |
|-----------|-----------|
| Backend | Python - Flask (RESTful API) |
| Frontend | HTML/CSS/JS, Bootstrap 5 |
| Database | MySQL + SQLAlchemy ORM |
| Message Queue | RabbitMQ + Celery |
| Container | Docker + Docker Compose |
| CI/CD | GitHub Actions |
| API Docs | Swagger/OpenAPI (Flasgger) |
| Payment | SePay + VietQR |

## Kiến trúc
Hệ thống sử dụng kiến trúc **Layered + MVC**:
- **Presentation Layer:** Flask Routes + Jinja2 Templates
- **Business Logic Layer:** Python Services
- **Data Access Layer:** SQLAlchemy Models
- **Mô tả:** Hệ thống TicketHub được xây dựng theo kiến trúc Layered 3 tầng kết hợp MVC, trong đó Presentation Layer (Flask Routes + Jinja2 Templates) làm nhiệm vụ tiếp nhận HTTP request và render giao diện, Business Logic Layer (Python Services + Controllers) xử lý toàn bộ nghiệp vụ như đăng nhập, đặt vé, thanh toán, duyệt sự kiện và thống kê doanh thu, còn Data Access Layer (SQLAlchemy ORM Models) định nghĩa các thực thể và thao tác trực tiếp với MySQL. Các tầng giao tiếp theo nguyên tắc một chiều từ trên xuống giúp code rõ ràng, dễ bảo trì và thuận tiện cho phân công công việc trong nhóm.


---

![C4 Container](docs/architecture/C4-Diagram/L3_Components.png)
## Trạng thái dự án

| Tuần | Nội dung |
|-----|----------|
| Tuần 1 | Khởi tạo dự án |
| Tuần 2 | Xác định các actor và use case chính |
| Tuần 3 | C4 Diagrams, ADRs |
| Tuần 4 | FONT - END |
| Tuần 5 | BACK-END   |
| Tuần 6 | BACK-END   |
| Tuần 7 | BACK-END   |
| Tuần 8 | RabbitMQ,Messeage Queue |
| Tuần 9 | Tổng hợp tài liệu, docker   |
| Tuần 10 | Tổng hợp tài liệu, demo, hoàn thành dự án   |

---


## Cài đặt và chạy

### Yêu cầu
- Docker Desktop
- Git

### Chạy với Docker Compose
```bash
-Lưu ý: Thiết lập môi trường trước khi chạy Docker Compose
git clone https://github.com/mantks0803/EventTicketing_A3.git
cd EventTicketing_A3
docker-compose up -d --build
docker exec -it tickethub_backend python models.py (Create tables)
Get-Content database/migrations/init.sql | docker exec -i tickethub_db mysql -uroot -pyour_password event4 (Insert sample data if needed)
Power-Shell : type database\migrations\init.sql | docker exec -i tickethub_db mysql -uroot -p08032005 event4
```
### Cấu trúc thư mục 
- .github/workflows (Github CI)
- backend/ (routes, services, models, tasks)
- frontend/ (css, js, templates)
- database/ (migrations)
- docs/ (adrs, api, architecture, sequence)
- tests/
- useCases/
- docker-compose.yml
### Truy cập
- http://localhost:8000 - Trang chủ
- http://localhost:8000/admin - Admin Dashboard
- http://localhost:8000/organizer - Organizer Dashboard
- http://localhost:15672 - RabbitMQ Management

### Demo
- https://bit.ly/4t0NVLo
### Tài liệu 
- [ADRs](docs/adrs/)
- [C4 DIAGRAMS](docs/architecture/C4-Diagram/)
- [API Documents](docs/api/)
- [SEQUENCE DIAGRAMS](docs/sequence%20diagram/)
- Toàn bộ API được mô tả chi tiết theo chuẩn OpenAPI 3.0.3 trong file (docs/api/openapi.yaml) . Có thể xem bằng cách import file openapi.yaml vào https://editor.swagger.io/.

