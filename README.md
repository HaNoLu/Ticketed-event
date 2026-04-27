# TicketHub - Hệ thống bán vé sự kiện (A3)

## Mô tả
Hệ thống bán vé sự kiện trực tuyến cho phép:
- **Khách hàng:** Tìm kiếm sự kiện, chọn ghế, đặt vé, thanh toán qua QR
- **Ban tổ chức:** Tạo sự kiện, quản lý vé, check-in, xem doanh thu
- **Admin:** Duyệt sự kiện, quản lý người dùng, báo cáo doanh thu

## Thành viên nhóm 9:
| MSSV | Họ tên | Vai trò |
|------|--------|---------|
| 2351050100 | Nguyễn Thanh Mẫn | Trưởng nhóm - Backend-Frontend, Admin Services, Docker, DevOps,CI GITHUB ACTION,Documents |
| 2351010012 | Trần Minh Ánh | Frontentend-Backend, Customers Services, Landing pages|
| 2351010120 | Hoàng Ngọc Luyến | Frontend-Backend,Documents,Orgainizer Services |

## Công nghệ sử dụng
| Thành phần | Công nghệ |
|-----------|-----------|
| Backend | Python - Flask (RESTful API) |
| Frontend | HTML/CSS/JS, Bootstrap 5, Swiper.js |
| Database | MySQL + SQLAlchemy ORM |
| Message Queue | RabbitMQ + Celery |
| Container | Docker + Docker Compose |
| CI/CD | GitHub Actions |
| API Docs | Swagger/OpenAPI (Flasgger) |
| Payment | SePay + VietQR |

## Kiến trúc
Hệ thống sử dụng kiến trúc **Layered + MVC**:
- **Presentation Layer:** Flask Routes + HTML Templates
- **Business Logic Layer:** Python Services
- **Data Access Layer:** SQLAlchemy Models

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
| Tuần 9 | Tổng hợp tại liệu, docker   |
| Tuần 10 | Tổng hợp tại liệu, demo, hoàn thành dự án   |

---

![C4 Container](docs/architecture/C4-Diagram/L3_Components.png)

## Cài đặt và chạy

### Yêu cầu
- Docker Desktop
- Git

### Chạy với Docker Compose
```bash
git clone https://github.com/mantks0803/EventTicketing_A3.git
cd EventTicketing_A3
docker-compose up -d --build
docker exec -it tickethub_backend python models.py (Create tables)
Get-Content database/migrations/init.sql | docker exec -i tickethub_db mysql -uroot -pyour_password event4 (Insert sample data if needed)

