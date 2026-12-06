# Test Log – English Communication Learning Platform

## 1. Môi trường kiểm thử đã chạy thực tế
- **OS:** Windows (`win32`)
- **Python:** 3.14.4
- **Test Runner:** `pytest 9.2.0` (`pytest-asyncio 1.5.0`, `httpx 0.28.1` + `ASGITransport`)
- **Test Database:** Async SQLite (`sqlite+aiosqlite:///:memory:`) dùng chung 25 SQLAlchemy ORM models.
- **Lưu ý môi trường:**
  - Kết nối MySQL 8.0.45 trên `localhost:3306` đã được kiểm tra: dịch vụ đang chạy và phản hồi `ERROR 1045 (Access denied for user 'root'@'localhost' using password: NO)` do cần mật khẩu root của máy cục bộ.
  - `GEMINI_API_KEY` chưa được cấu hình trong biến môi trường nên test tích hợp trực tiếp Gemini (`test_ai_live_gemini_integration`) được đánh dấu `SKIPPED`, trong khi toàn bộ các test AI với SDK mock (thành công + các tình huống lỗi `503`, `502`, `429`) đã chạy và đạt `PASSED`.

## 2. Kết quả chạy Pytest (`pytest -v`)
- Lệnh chạy: `pytest -v` (sau lần chỉnh sửa cuối cùng ở `backend/app/utils/timezone.py`)
- Tổng số test thu thập: **15 tests**
- **PASSED:** 14
- **SKIPPED:** 1 (`test_ai_live_gemini_integration` – yêu cầu `GEMINI_API_KEY` thực tế)
- **FAILED / ERROR:** 0
- Thời gian chạy: `10.31s`

### Chi tiết từng test case
1. `backend/tests/test_admin_and_audio.py::test_admin_crud_and_moderation` — **PASSED**
2. `backend/tests/test_admin_and_audio.py::test_dashboard_daily_review_and_frontend_serving` — **PASSED**
3. `backend/tests/test_ai.py::test_ai_dictionary_valid_json_mocked` — **PASSED**
4. `backend/tests/test_ai.py::test_ai_writing_and_speaking_mocked` — **PASSED**
5. `backend/tests/test_ai.py::test_ai_error_cases` — **PASSED**
6. `backend/tests/test_ai.py::test_ai_live_gemini_integration` — **SKIPPED** (không có `GEMINI_API_KEY`)
7. `backend/tests/test_auth.py::test_register_and_login_flow` — **PASSED**
8. `backend/tests/test_auth.py::test_refresh_and_logout_revocation` — **PASSED**
9. `backend/tests/test_auth.py::test_token_security_and_rbac` — **PASSED**
10. `backend/tests/test_gamification_and_forum.py::test_streak_across_days` — **PASSED**
11. `backend/tests/test_gamification_and_forum.py::test_mascot_shop_rules` — **PASSED**
12. `backend/tests/test_gamification_and_forum.py::test_forum_crud_xss_and_likes` — **PASSED**
13. `backend/tests/test_learning_and_vocab.py::test_learning_path_unlock_and_anti_duplicate_xp` — **PASSED**
14. `backend/tests/test_learning_and_vocab.py::test_listen_fill_and_spaced_repetition` — **PASSED**
15. `backend/tests/test_learning_and_vocab.py::test_quiz_and_speed_match_anti_cheat` — **PASSED**

## 3. Kiểm tra Server HTTP & Frontend Assets
- **OpenAPI Schema Check:** `OpenAPI paths: 73` (không lỗi schema).
- **Uvicorn Live Probe (`127.0.0.1:8765`):**
  - `GET /api/health` → `200 OK` (`{"status":"ok","app":"English Communication Learning Platform","env":"development"}`)
  - `GET /docs` → `200 OK`
  - `GET /` → `200 OK`
- **Frontend Asset & Secret Hygiene Check:**
  - 17 tệp HTML, 16 tệp JS, 5 tệp CSS, 25 tệp SVG.
  - `Missing frontend refs: []` (0 liên kết hỏng).
  - 0 rò rỉ `GEMINI_API_KEY` trong mã Frontend.
