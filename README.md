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
| 2351010012 | Trần Minh Ánh | Frontentend-Backend, Customers Services, Landing pages,Documents|
| 2351010120 | Hoàng Ngọc Luyến | Frontend-Backend,Documents,Orgainizer Services,Documents |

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
-Lưu ý: Thiết lập môi trường trước khi chạy Docker Compose
git clone https://github.com/mantks0803/EventTicketing_A3.git
cd EventTicketing_A3
docker-compose up -d --build
docker exec -it tickethub_backend python models.py (Create tables)
Get-Content database/migrations/init.sql | docker exec -i tickethub_db mysql -uroot -pyour_password event4 (Insert sample data if needed)
```

### Cấu trúc thư mục
EventTicketing_A3/
├── backend/             
│   ├── Dockerfile
│   └── src/
│       ├── routes/         # API Routes (Flask Blueprints)
│       ├── services/       # Business Logic Layer
│       ├── models.py       # Database Models (SQLAlchemy)
│       ├── tasks.py        # Celery Tasks
│       └── utils.py        # Controllers
├── frontend/               # HTML/CSS/JS Templates
│   └── src/
│       ├── css/
│       ├── js/
│       └── templates/
├── database/
│   └── migrations/
│       └── init.sql        # Dữ liệu mẫu
├── docs/                   # Tài liệu kiến trúc
│   ├── adrs/
│   ├── api/
│   │   └── openapi.yaml    # OpenAPI Specification
│   ├── architecture/       # C4 Diagrams
│   └── sequence diagram/   # Sequence Diagrams
├── tests/                  # Unit Tests
├── useCases/               # Use Case Diagrams
├── weekly-reports/         # Báo cáo tiến độ
├── docker-compose.yml
├── requirements.txt
└── README.md
### Truy cập
http://localhost:8000 - Trang chủ
http://localhost:8000/admin - Admin Dashboard
http://localhost:8000/organizer - Organizer Dashboard
http://localhost:15672 - RabbitMQ Management

### Demo
waiting...
### Tài liệu 
-[ADRs](docs/adrs/)
-[API Documents](docs/api/)
-Toàn bộ API được mô tả chi tiết theo chuẩn OpenAPI 3.0.3 trong file `docs/api/openapi.yaml`. Có thể xem bằng cách import file openapi.yaml vào https://editor.swagger.io/.

