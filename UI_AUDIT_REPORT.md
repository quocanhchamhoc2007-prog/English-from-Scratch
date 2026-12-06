# UI Audit Report – English Communication Learning Platform

## 1. Tổng quan Khảo sát
- **Frontend hiện tại:** 17 file HTML (`index.html`, `login.html`, `register.html`, 14 file trong `pages/`), 5 file CSS, 16 file JS.
- **Backend FastAPI:** Phục vụ static files qua `StaticFiles(directory=frontend_dir, html=True)` tại `/` và 73 OpenAPI paths tại `/api/*`.

## 2. Danh sách Lỗi & Vấn đề Phát hiện

| # | Vấn đề | Nguyên nhân | File liên quan | Mức độ | Phương án sửa |
|---|---|---|---|---|---|
| 1 | Thiếu hệ thống Typography thống nhất (`--font-primary: Inter, Arial, sans-serif` và scale `--font-size-*`, `--font-weight-*`) | `variables.css` chưa khai báo biến font; `base.css` dùng system-ui stack; `button`/`input`/`select`/`textarea` chưa ép kế thừa `font-family: inherit` đồng bộ | `frontend/assets/css/variables.css`, `base.css` | Cao | Tạo `reset.css` và `typography.css` dùng `--font-primary: Inter, Arial, sans-serif`, cập nhật toàn bộ trang HTML nhúng đúng thứ tự CSS |
| 2 | Chức năng **Từ điển AI** chưa có trang riêng (`pages/ai-dictionary.html`) | Hiện chỉ có Floating Widget trong `common.js`, không có trang độc lập và menu riêng trên Sidebar | `frontend/assets/js/common.js` | Cao | Tạo `pages/ai-dictionary.html`, `assets/js/ai-dictionary.js` và gắn link vào Sidebar |
| 3 | Chức năng **Cửa hàng Linh vật** bị gộp chung trong `pages/profile.html` | `profile.js` render cả hồ sơ, chọn linh vật, cửa hàng XP, placement test và đổi mật khẩu trên cùng một trang | `frontend/pages/profile.html`, `frontend/assets/js/profile.js` | Cao | Tách `pages/mascot-shop.html` + `assets/js/mascot-shop.js` riêng biệt; giữ `profile.html` tập trung vào hồ sơ, thành tích, lịch sử và chỉnh sửa thông tin |
| 4 | `Header`, `Sidebar`, `Navigation` chưa tách thành module JS/CSS riêng | Toàn bộ logic Header/Sidebar/Floating Widget nằm chung trong `common.js` và `layout.css` | `frontend/assets/js/common.js`, `frontend/assets/css/layout.css` | Trung bình | Tách `header.js`, `sidebar.js`, `navigation.js`, `header.css`, `sidebar.css` |
| 5 | `login.html` chưa có nút hiển thị/ẩn mật khẩu | Form đăng nhập chỉ có `<input type="password">` cơ bản | `frontend/login.html`, `frontend/assets/js/auth.js` | Thấp | Bổ sung nút toggle hiện/ẩn mật khẩu |
| 6 | Thiếu breadcrumb và nút quay lại thống nhất trên các trang con | Các trang trong `pages/` chỉ có tiêu đề `page-header` | `frontend/assets/js/navigation.js` | Trung bình | Tự động render breadcrumb + nút quay lại qua `navigation.js` |

## 3. Kết luận Khảo sát
Không cần xây dựng lại từ đầu. Tiến hành sửa chữa trực tiếp theo 5 giai đoạn tiếp theo: Typography → Tách trang & CSS/JS → Điều hướng → Kiểm tra API → Kiểm thử tổng thể (`UI_TEST_REPORT.md`).
