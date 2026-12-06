# Kiến trúc Hệ thống – English Communication Learning Platform (AI Powered)

## 1. Tổng quan Kiến trúc

Hệ thống được thiết kế theo mô hình **Client–Server 3 lớp** tách biệt rõ ràng:

1. **Presentation Layer (Frontend – Pure HTML5/CSS3/Vanilla JS ES6+):**
   - Giao diện responsive (320px → 1440px+), dùng CSS Custom Properties, Flexbox, Grid.
   - Không phụ thuộc thư viện/framework JS/CSS bên ngoài.
   - Tích hợp Web Speech API (`speechSynthesis` cho phát âm 1.0x/0.6x và `SpeechRecognition` cho nhận diện giọng nói kèm fallback nhập văn bản).
   - Toàn bộ trạng thái thực tế (XP, Streak, tiến độ bài học, từ vựng, bảng xếp hạng, cộng đồng, kết quả AI) giao tiếp qua REST API bằng `fetch` + JWT Bearer Token (tự động refresh token khi access token hết hạn).

2. **Application Layer (Backend – Python FastAPI Async):**
   - Kiến trúc phân tầng: `Routers` → `Services` → `Repositories` → `Models (SQLAlchemy ORM)`.
   - Dependency Injection cho DB session, Current User, Admin RBAC, và Rate Limiter.
   - Xử lý ngoại lệ thống nhất qua custom exception handlers (không lộ stack trace cho client).
   - Tích hợp Google Gemini (`google-genai`) hoàn toàn ở server-side; `GEMINI_API_KEY` không bao giờ lộ ra frontend.

3. **Data Layer (MySQL 8.0+ – `english_comm_db`):**
   - Charset `utf8mb4`, collation `utf8mb4_unicode_ci`.
   - Quản lý schema qua Alembic migration + file `database/init.sql` và `database/seed.sql`.

```
[Browser: HTML/CSS/JS + Web Speech API]
        │  HTTPS / REST JSON (JWT Auth)
        ▼
[FastAPI Backend: Middlewares -> Routers -> Services -> Repositories]
        │                                       │
        ▼                                       ▼
[MySQL 8.0+ (english_comm_db)]      [Google Gemini API (google-genai)]
```

---

## 2. Phân tích Các Phân hệ (12 Modules)

| # | Module | Trách nhiệm chính |
|---|---|---|
| 1 | Auth & Account | Đăng ký, đăng nhập (email/username), JWT Access + Refresh Token thu hồi được, onboarding chọn linh vật & mục tiêu, placement test hoặc bắt đầu A1, hồ sơ cá nhân |
| 2 | Dashboard | Thống kê thực (XP, Streak, số bài/từ, % hoàn thành, phút học), tiếp tục học, lộ trình 4 cấp độ, lịch học hằng ngày, huy hiệu, đề xuất bài & từ ôn tập |
| 3 | Learning Path (A1→B2) | 4 cấp độ (mỗi cấp 10 chủ đề), quy tắc mở khóa tuần tự theo tiến độ, khóa truy cập bài chưa mở |
| 4 | 4 Skills Learning | Vocabulary (IPA, nghĩa, ảnh SVG/tĩnh, audio 1.0x/0.6x, collocations, ví dụ), Listening (5 dạng + transcript sau khi nộp), Speaking (Web Speech + Gemini phân tích), Writing (5 dạng + Gemini chấm & giải thích tiếng Việt) |
| 5 | Listen & Fill Letters | Phát âm tự động, hiển thị ô chữ cái ẩn gợi ý 1–2 chữ, không lộ đáp án trong HTML, kiểm tra tại Backend, hỗ trợ dấu cách/gạch nối, lưu tiến độ & đưa từ sai vào ôn tập |
| 6 | Daily Review & SRS | Kiểm tra `last_study_date`, lấy 5–10 từ đến hạn ưu tiên `wrong_count` cao, thuật toán SRS (1/2/4/7/14/30 ngày), Flashcard 3D lật mặt |
| 7 | Speed Match Mini-game | Phiên chơi do Backend tạo (`session_token`), kiểm tra cặp đúng & thời gian hoàn thành tại server, thưởng XP chống gian lận, bảng kỷ lục |
| 8 | Gamification & Mascot | XP cấu hình tập trung, chống nhận XP trùng, Streak theo múi giờ `Asia/Ho_Chi_Minh`, 9 huy hiệu, 3 linh vật với 6 biểu cảm & Mascot Shop mua/trang bị bằng XP |
| 9 | AI Floating Dictionary | Widget nổi mọi trang học, gọi Gemini trả JSON có cấu trúc (dịch, IPA, ngữ cảnh, tone, đồng/trái nghĩa, ví dụ), parse & validate an toàn |
| 10 | Community Forum | Bài viết theo cấp độ (A1–B2, GENERAL), CRUD bài/bình luận theo chủ sở hữu, thả tim/bỏ thích chống trùng, báo cáo vi phạm, chống XSS bằng HTML escaping |
| 11 | Leaderboard | Top XP và Top Streak với bộ lọc thời gian (tuần/tháng/toàn thời gian), phân trang, vị trí của người dùng hiện tại |
| 12 | Admin Dashboard | Phân quyền ADMIN bắt buộc tại Backend, quản lý người dùng, cấp độ, chủ đề, bài học, câu hỏi, từ vựng, kiểm duyệt cộng đồng, thống kê hệ thống |

---

## 3. Các Luồng Nghiệp vụ Trọng yếu

### 3.1. Luồng Đăng ký & Onboarding Linh vật
1. Client gửi `POST /api/auth/register` (username, email, password, confirm_password).
2. Backend validate định dạng email, độ mạnh mật khẩu (>=8 ký tự, chữ hoa, chữ thường, số), kiểm tra trùng username/email, băm mật khẩu bằng `bcrypt`.
3. Tạo user (mặc định `role=USER`, `current_level=A1`), tạo `learning_goals` mặc định, trả về Access Token + Refresh Token (lưu hash trong `refresh_tokens`).
4. Frontend chuyển sang bước chọn linh vật (Cú Thông Thái / Cáo Nhanh Nhẹn / Gấu Kiên Trì) qua `POST /api/users/me/mascot`, thiết lập mục tiêu ngày, và tùy chọn làm Placement Test ngắn để xếp cấp độ hoặc bắt đầu từ A1.

### 3.2. Luồng Hoàn thành Bài học & Chống nhận XP trùng
1. User mở bài học (`GET /api/lessons/{lesson_id}`). Backend kiểm tra điều kiện mở khóa cấp độ & bài học; nếu chưa mở khóa → `403 Forbidden`.
2. User làm các phần Vocabulary / Listening / Speaking / Writing.
3. Khi hoàn thành (`POST /api/lessons/{lesson_id}/complete`):
   - Backend xác minh bài học hợp lệ và chưa được đánh dấu `xp_claimed=True` trong `lesson_progress`.
   - Nếu là lần hoàn thành đầu tiên: cộng `lesson.xp_reward` (mặc định 20 XP), cập nhật `xp_claimed=True`, ghi `daily_activities`, cập nhật Streak theo ngày `Asia/Ho_Chi_Minh`, kiểm tra mở khóa Achievement và kiểm tra mở khóa cấp độ tiếp theo.
   - Nếu gọi lại lần 2+: vẫn trả về trạng thái đã hoàn thành nhưng `xp_awarded = 0` (chống farm XP).

### 3.3. Luồng Nghe & Điền chữ (Module 5) – Bảo mật Đáp án
1. Frontend gọi `GET /api/vocabulary/challenge?topic_id=...` (hoặc lấy từ danh sách bài).
2. Backend chọn từ vựng, tạo mặt nạ ký tự (`_ E _ _ O`) bằng cách mở ngẫu nhiên 1–2 chữ cái (không bao giờ trả trường `word` trong payload thử thách trước khi nộp!).
3. Frontend phát âm qua Web Speech API (hoặc `audio_url` nếu có) và render các ô nhập cho ký tự còn thiếu, giữ nguyên dấu cách/gạch nối.
4. User bấm Kiểm tra → `POST /api/vocabulary/{vocab_id}/answer` với `{ "user_input": "...", "mode": "listen_fill" }`.
5. Backend chuẩn hóa (trim, lowercase/case-insensitive), so sánh với `vocab.word`, cập nhật `user_vocab_progress` (SRS level, `wrong_count`, `next_review_date`), và **sau khi kiểm tra** mới trả về `word`, `ipa`, `part_of_speech`, `meaning_vi`, `examples`.

### 3.4. Luồng Spaced Repetition & Streak (`Asia/Ho_Chi_Minh`)
- Mọi tính toán ngày học quy đổi `datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date()`.
- **Streak:**
  - Nếu `last_study_date == today`: giữ nguyên `current_streak` (không tăng trùng trong ngày).
  - Nếu `last_study_date == today - 1 day`: `current_streak += 1`, cập nhật `longest_streak`.
  - Ngược lại (`None` hoặc `< today - 1 day`): `current_streak = 1`.
  - Cập nhật `last_study_date = today`.
- **Spaced Repetition intervals:** `{0: 1, 1: 2, 2: 4, 3: 7, 4: 14, 5: 30}` ngày.
  - Trả lời đúng: `mastery_level = min(5, mastery_level + 1)`.
  - Trả lời sai: `mastery_level = max(0, mastery_level - 1)`, `wrong_count += 1`.
  - `next_review_date = today + timedelta(days=INTERVALS[mastery_level])`.

### 3.5. Luồng Mini-game Speed Match (Chống gian lận)
1. `GET /api/games/speed-match`: Backend chọn ngẫu nhiên 5–8 cặp từ vựng, tạo `speed_match_sessions` với `session_token` (UUID), `started_at = now()`, lưu đáp án ở DB, trả về danh sách `english_items` và `vietnamese_items` đã xáo trộn độc lập (không kèm mapping đáp án).
2. `POST /api/games/speed-match/submit`: Client gửi `session_token` và danh sách `matches: [{vocab_id, matched_meaning}]`.
3. Backend kiểm tra session tồn tại, thuộc `current_user`, chưa `submitted_at`. Tính `duration_seconds = (now - started_at)`, đếm `correct_pairs` đối chiếu DB, tính XP (tối đa 15 XP dựa theo số cặp đúng và thưởng thời gian), cộng XP 1 lần duy nhất và lưu kỷ lục.

### 3.6. Luồng Gemini AI
- Sử dụng SDK `google-genai` với `gemini-2.5-flash` (mặc định) và `gemini-2.5-pro` (tác vụ phân tích sâu khi cấu hình).
- Ép định dạng JSON bằng `response_mime_type="application/json"` kết hợp Pydantic validation.
- Có timeout (mặc định 20s), retry/fallback an toàn khi Gemini lỗi/hết quota/chưa cấu hình key, và ghi log vào `ai_usage_logs`.
- **Speaking note:** Khi trình duyệt chỉ gửi văn bản Speech-to-Text (`recognized_text`), hệ thống đánh giá mức độ khớp từ, từ thiếu/thừa, ngữ pháp và gợi ý diễn đạt tự nhiên — tuyệt đối không tuyên bố chấm âm vị vật lý nếu không có audio stream gửi lên mô hình đa phương thức. Nếu client đính kèm audio (Base64/file MIME `audio/webm` hoặc `audio/wav` hợp lệ), backend chuyển audio cùng prompt cho Gemini đa phương thức để nhận xét độ rõ ràng.

---

## 4. Rủi ro Kỹ thuật & Giải pháp

| Rủi ro | Giải pháp |
|---|---|
| `passlib` lỗi với `bcrypt >= 4.1` trên Python 3.14 | Sử dụng trực tiếp thư viện `bcrypt` (`hashpw`/`checkpw`) trong `core/security.py`, đảm bảo chuẩn bcrypt cost factor 12. |
| Mất kết nối hoặc chưa cấu hình `GEMINI_API_KEY` | Trả mã lỗi rõ ràng (`503 Service Unavailable` với thông báo thân thiện tiếng Việt), ghi log `ai_usage_logs`, và hỗ trợ mock trong Pytest. |
| XSS từ nội dung Community Forum | Escape toàn bộ dữ liệu người dùng ở cả Backend (strip/sanitize HTML tags) và Frontend (`textContent` thay cho `innerHTML` cho dữ liệu user). |
| Lộ đáp án trong Listen & Fill / Speed Match | Payload khởi tạo không bao giờ chứa đáp án hoặc mapping ghép cặp; chấm điểm thực hiện 100% tại Backend. |
| Trình duyệt không hỗ trợ `SpeechRecognition` | Phát hiện tính năng ở JS; tự động hiển thị khung nhập tay câu đã đọc/nói để người dùng vẫn luyện tập và nhận phản hồi AI bình thường. |
| Người dùng spam API hoàn thành bài học / nhận XP | Dùng flag `xp_claimed` trên `lesson_progress` + `daily_goal_xp_claimed` trên `daily_activities` + `submitted_at` trên `speed_match_sessions` với DB transaction. |

---

## 5. Kế hoạch Triển khai 6 Giai đoạn

1. **Giai đoạn 1 – Phân tích & Thiết kế:** Tài liệu kiến trúc, ERD, Schema MySQL, API Spec, cấu trúc thư mục, `PROJECT_PROGRESS.md`.
2. **Giai đoạn 2 – Backend & Database:** `init.sql`, `seed.sql`, SQLAlchemy models, Alembic, Auth/JWT, toàn bộ 14 nhóm Router + Services + Repositories, cấu hình MySQL.
3. **Giai đoạn 3 – Frontend Nền tảng & Trang:** Hệ thống CSS design tokens, layout responsive (320px–1440px), Sidebar/Header/Mascot/AI Floating Widget, và toàn bộ 17 trang HTML/JS kết nối API thật.
4. **Giai đoạn 4 – Hệ thống Học tập:** Lộ trình A1–B2, 4 kỹ năng, Listen & Fill, Daily Review, Spaced Repetition, Flashcard 3D, Speed Match.
5. **Giai đoạn 5 – Tích hợp Gemini & Gamification:** AI Dictionary, AI Writing/Speaking/Conversation, XP, Streak, Achievement, Mascot Shop, Leaderboard, Admin Dashboard.
6. **Giai đoạn 6 – Kiểm thử & Hoàn thiện:** Viết & chạy Pytest (Auth, Learning, Vocab, Gamification, AI, Forum, Admin), kiểm tra MySQL thực tế, kiểm tra luồng UI/responsive, lập `TEST_CASES.md`, `TEST_LOG.md`, `USER_GUIDE.md`, `README.md`.
