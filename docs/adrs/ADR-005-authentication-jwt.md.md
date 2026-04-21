## \# ADR-005: Xác thực và Phân quyền bằng JSON Web Token (JWT)

## 

## \---

## 

## \## Trạng thái

## 

## >  \*\*Accepted\*\* — 2026-03-10

## 

## \---

## 

## \## Bối cảnh

## 

## Hệ thống TicketHub phục vụ 3 nhóm đối tượng hoàn toàn khác nhau (\*\*Customer\*\*, \*\*Organizer\*\*, \*\*Admin\*\*) với các quyền hạn riêng biệt.

## 

## Hệ thống cần một cơ chế xác thực:

## \- \*\*An toàn\*\* và nhẹ gọn

## \- Dễ dàng giao tiếp giữa Frontend (Web) và Backend API

## \- Không bị phụ thuộc vào trạng thái của Server

## 

## \---

## 

## \## Quyết định

## 

## Sử dụng \*\*JSON Web Token (JWT)\*\* thông qua thư viện `flask\_jwt\_extended` thay vì cơ chế Session/Cookie truyền thống lưu trên Server.

## 

## \---

## 

## \## Lý do

## 

## \*\*1. Đảm bảo tính Stateless (Phi trạng thái)\*\*

## 

## Backend không cần lưu trữ danh sách các session đang đăng nhập vào Database hay RAM, giúp tiết kiệm tối đa tài nguyên Server.

## 

## \*\*2. Tối ưu xử lý giao diện\*\*

## 

## Payload của JWT cho phép đính kèm sẵn thông tin cơ bản của user (`ID`, `Role`, `Name`), giúp Frontend giải mã token và điều hướng UI ngay lập tức — ví dụ: giấu nút Admin đối với Customer — mà không cần gọi thêm API.

## 

## \*\*3. Chuẩn mực cho RESTful API\*\*

## 

## Dễ dàng mở rộng và tái sử dụng Backend nếu sau này phát triển thêm các nền tảng khác như Mobile App.

## 

## \---

## 

## \## Hệ quả

## 

## | | Nội dung |

## |---|---|

## |  \*\*Tích cực\*\* | Hiệu năng xác thực cao, giảm tải truy vấn Database ở mỗi request, hệ thống dễ dàng mở rộng (scale) |

## |  \*\*Tiêu cực\*\* | Khó "thu hồi" (revoke) Token trước khi hết hạn. Khi đăng xuất chỉ xóa được Token ở phía Client — nếu Token bị lộ trước thời điểm hết hạn (1 ngày), kẻ gian vẫn có thể dùng để gọi API. Cần tích hợp thêm \*\*Redis blacklist\*\* để khắc phục triệt để. |

## 

## \---

## 

## \*Ngày quyết định: 2026-03-10\*

