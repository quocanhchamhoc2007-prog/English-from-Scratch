# English Communication Learning Platform – AI Powered

Nền tảng Web học tiếng Anh giao tiếp toàn diện dành cho người mất gốc và người muốn nâng cao kỹ năng giao tiếp (lộ trình **A1 → A2 → B1 → B2**), tích hợp **Google Gemini AI** (`google-genai`), **FastAPI**, **MySQL 8.0+**, và **Pure HTML5/CSS3/Vanilla JavaScript**.

## 1. Tính năng nổi bật
- **Xác thực & Hồ sơ:** Đăng ký, đăng nhập (email/username), JWT Access + Refresh Token có thu hồi khi đăng xuất, đổi mật khẩu, bài kiểm tra xếp lớp.
- **Hệ thống Linh vật & Mascot Shop:** 3 linh vật (`Cú Thông Thái`, `Cáo Nhanh Nhẹn`, `Gấu Kiên Trì`), 6 trạng thái biểu cảm và cửa hàng mở khóa/trang bị phụ kiện bằng XP.
- **Lộ trình A1 → B2 (40 chủ đề):** Quy tắc mở khóa cấp độ và bài học theo tiến độ thực tế.
- **4 Kỹ năng trong mỗi bài học:** Vocabulary (1.0x/0.6x, IPA, hình ảnh SVG, collocations), Listening (transcript + giải thích), Speaking (Web Speech API + Gemini), Writing (Gemini sửa lỗi & giải thích tiếng Việt).
- **Học từ vựng Nghe & Điền chữ:** Phát âm từ Backend, gợi ý 1–2 ký tự, không lộ đáp án trong HTML, hỗ trợ dấu cách & gạch nối.
- **Daily Review & Spaced Repetition:** Chu kỳ 1, 2, 4, 7, 14, 30 ngày, ưu tiên từ sai nhiều + Flashcard 3D.
- **Mini-game Speed Match:** Chống gian lận điểm/XP tại Backend, lưu kỷ lục & bảng xếp hạng.
- **Từ điển AI nổi (Floating Widget):** Tra Anh ↔ Việt trả JSON có cấu trúc qua Gemini.
- **Cộng đồng & Bảng xếp hạng:** Đăng bài, bình luận, thả tim chống trùng, báo cáo vi phạm, chống XSS; Leaderboard Top XP & Top Streak.
- **Quản trị Admin:** Phân quyền `ADMIN` thực tế tại Backend, quản lý người dùng, khóa học, từ vựng, câu hỏi và kiểm duyệt cộng đồng.

## 2. Yêu cầu môi trường
- Python **3.10+** (đã kiểm thử trên Python 3.14.4)
- MySQL **8.0+**
- Google Gemini API Key (`GEMINI_API_KEY`)

## 3. Hướng dẫn cài đặt & khởi chạy

### Bước 1: Tạo Database MySQL
Đăng nhập MySQL với tài khoản của bạn và chạy file khởi tạo + dữ liệu mẫu:
```bash
mysql -u root -p < database/init.sql
mysql -u root -p english_comm_db < database/seed.sql
```

### Bước 2: Cấu hình biến môi trường `.env`
Sao chép file mẫu và điền thông tin MySQL + Gemini API Key của bạn:
```bash
copy backend\.env.example backend\.env
```
Chỉnh sửa `backend/.env`:
- `DATABASE_URL=mysql+aiomysql://root:<MYSQL_PASSWORD>@127.0.0.1:3306/english_comm_db?charset=utf8mb4`
- `SYNC_DATABASE_URL=mysql+pymysql://root:<MYSQL_PASSWORD>@127.0.0.1:3306/english_comm_db?charset=utf8mb4`
- `SECRET_KEY=<chuỗi_bí_mật_ngẫu_nhiên_ít_nhất_32_ký_tự>`
- `GEMINI_API_KEY=<gemini_api_key_của_bạn>`
- (Tùy chọn khi chạy seed admin): `SEED_ADMIN_PASSWORD=<mật_khẩu_admin_mạnh>`

### Bước 3: Cài đặt thư viện Python
```bash
pip install -r backend/requirements.txt
```

### Bước 4: Chạy Alembic Migration & Seed script
```bash
cd backend
alembic upgrade head
python scripts/seed.py
```

### Bước 5: Khởi chạy Backend & Frontend
Từ thư mục `backend/`:
```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
- **Giao diện Web Frontend:** `http://127.0.0.1:8000/`
- **Swagger UI API Docs:** `http://127.0.0.1:8000/docs`

### Bước 6: Chạy kiểm thử tự động (Pytest)
Từ thư mục gốc dự án:
```bash
pytest -v
```
Để chạy cả test tích hợp thực tế với Gemini, thiết lập biến môi trường `GEMINI_API_KEY` trước khi chạy `pytest -v`. Để chạy test trên MySQL test DB, đặt `TEST_DATABASE_URL=mysql+aiomysql://...`.

## 4. Tài liệu liên quan
- [Kiến trúc hệ thống](docs/ARCHITECTURE.md)
- [Sơ đồ ERD & Database](docs/ERD.md)
- [Đặc tả REST API](docs/API_DOCUMENTATION.md)
- [Danh sách Test Cases](docs/TEST_CASES.md) & [Test Log](docs/TEST_LOG.md)
- [Hướng dẫn sử dụng](docs/USER_GUIDE.md)
