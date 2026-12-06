# UI Test Report – English Communication Learning Platform

## 1. Kết quả Kiểm tra Hệ thống Typography & Encoding
- Tất cả 19 file HTML đều đặt `<html lang="vi">` và `<meta charset="UTF-8">`, mã hóa UTF-8 chuẩn.
- Hệ thống biến `--font-primary: Inter, Arial, sans-serif;`, `--font-size-xs..3xl`, `--font-weight-normal..bold` được khai báo tập trung trong [variables.css](file:///c:/Users/Admin/Desktop/English%20from%20Scratch/frontend/assets/css/variables.css), kế thừa đồng nhất qua [reset.css](file:///c:/Users/Admin/Desktop/English%20from%20Scratch/frontend/assets/css/reset.css) và [typography.css](file:///c:/Users/Admin/Desktop/English%20from%20Scratch/frontend/assets/css/typography.css).
- Toàn bộ thẻ `button`, `input`, `select`, `textarea`, `nav-link`, `table` đều kế thừa cùng font family, không phụ thuộc CDN ngoài.

## 2. Kết quả Kiểm tra Tách trang & Điều hướng (20 Routes Live HTTP 200)
Kiểm tra trực tiếp trên server đang chạy `http://127.0.0.1:8000` qua script kiểm thử tự động:

| Menu / Trang | Đường dẫn | HTTP Status | Ghi chú |
|---|---|---|---|
| Landing Page | `/` & `/index.html` | `200 OK` | Giới thiệu nền tảng, 3 linh vật, CTA Đăng ký/Đăng nhập |
| Đăng nhập | `/login.html` | `200 OK` | Form đăng nhập + nút hiện/ẩn mật khẩu |
| Đăng ký | `/register.html` | `200 OK` | Validate username không dấu/khoảng trắng, mật khẩu mạnh |
| Dashboard | `/pages/dashboard.html` | `200 OK` | Thống kê thực, tiếp tục học, lộ trình, huy hiệu |
| Lộ trình học | `/pages/learning-path.html` | `200 OK` | 4 cấp độ A1–B2, chủ đề, mở khóa tuần tự |
| Chi tiết bài học | `/pages/lesson.html` | `200 OK` | 4 kỹ năng trong bài học + nút hoàn thành |
| Từ vựng | `/pages/vocabulary.html` | `200 OK` | Flashcard từ vựng + Nghe & Điền chữ |
| Luyện nghe | `/pages/listening.html` | `200 OK` | Audio WAV/Web Speech, câu hỏi, transcript |
| Luyện nói | `/pages/speaking.html` | `200 OK` | Web Speech API, fallback nhập tay, Gemini + Roleplay |
| Luyện viết | `/pages/writing.html` | `200 OK` | Bài viết theo trình độ, Gemini chấm & giải thích |
| Ôn tập | `/pages/review.html` | `200 OK` | Daily Review theo Spaced Repetition |
| Flashcard | `/pages/flashcard.html` | `200 OK` | Thẻ lật 3D, đánh dấu Đã thuộc / Chưa thuộc |
| Mini-game | `/pages/speed-match.html` | `200 OK` | Nối từ tính giờ, chấm điểm Backend |
| Từ điển AI | `/pages/ai-dictionary.html` | `200 OK` | Trang tra cứu riêng biệt kết nối `/api/ai/dictionary` |
| Cộng đồng | `/pages/community.html` | `200 OK` | Bài viết, lọc cấp độ, tìm kiếm, like, bình luận |
| Bảng xếp hạng | `/pages/leaderboard.html` | `200 OK` | Tab Top XP & Top Streak + vị trí cá nhân |
| Hồ sơ cá nhân | `/pages/profile.html` | `200 OK` | Thông tin, chọn linh vật, placement test, đổi mật khẩu |
| Cửa hàng linh vật | `/pages/mascot-shop.html` | `200 OK` | Trang riêng mua & trang bị vật phẩm bằng XP |
| Quản trị Admin | `/pages/admin.html` | `200 OK` | Kiểm tra role `ADMIN`, quản lý user/khóa học/từ vựng/forum |

- Toàn bộ **34 tài nguyên CSS/JS/SVG** được tham chiếu đều trả về `200 OK`, không có lỗi 404.
- Mọi trang con đều có thanh Breadcrumb + nút quay lại Dashboard qua [navigation.js](file:///c:/Users/Admin/Desktop/English%20from%20Scratch/frontend/assets/js/navigation.js), và menu active đồng bộ qua [sidebar.js](file:///c:/Users/Admin/Desktop/English%20from%20Scratch/frontend/assets/js/sidebar.js).

## 3. Kết quả Pytest Backend & Serving Frontend
- Lệnh: `pytest -v`
- Kết quả: **14 passed, 1 skipped** (test tích hợp live Gemini chỉ chạy khi thiết lập `GEMINI_API_KEY` Google AI Studio hợp lệ trong biến môi trường).

## 4. Điểm lưu ý còn lại
- Chức năng AI trên web cần `GEMINI_API_KEY` chuẩn của Google AI Studio (`AIza...`) trong `backend/.env` (key `AQ.Ab8RN6...` hiện trả 404 từ Google `generativelanguage.googleapis.com`).
