# Tiến độ dự án – English Communication Learning Platform (AI Powered)

> Cập nhật dựa trên kết quả triển khai và kiểm thử thực tế (`pytest -v`: 14 passed, 1 skipped live Gemini test).

| Module | Trạng thái | Ghi chú |
|---|---|---|
| Architecture & Design (Stage 1) | Completed | `docs/ARCHITECTURE.md`, `docs/ERD.md`, `docs/API_DOCUMENTATION.md` |
| Authentication | Completed | Đăng ký, đăng nhập, JWT + Refresh Token rotation & revocation, RBAC (`test_auth.py` PASSED) |
| Dashboard | Completed | Stats thực từ DB, continue learning, roadmap, activities, badges (`test_admin_and_audio.py` PASSED) |
| Learning Path | Completed | 4 levels (A1–B2), 40 topics, 41 lessons trong `seed.sql`, unlock & chống farm XP (`test_learning_and_vocab.py` PASSED) |
| Vocabulary | Completed | Media cards SVG, audio WAV 1.0x/0.6x, Listen & Fill ẩn đáp án (`test_learning_and_vocab.py` PASSED) |
| Listening | Completed | 5 dạng câu hỏi, tốc độ phát, transcript sau nộp, chấm điểm server (`test_learning_and_vocab.py` PASSED) |
| Speaking | Completed | Web Speech API + fallback nhập tay, đánh giá qua Gemini (`test_ai.py` mocked PASSED; live Gemini cần `GEMINI_API_KEY`) |
| Writing | Completed | 5 dạng bài tập, đánh giá Grammar/Vocab/Structure & giải thích tiếng Việt (`test_ai.py` mocked PASSED) |
| Daily Review | Completed | Spaced Repetition 1/2/4/7/14/30 ngày, ưu tiên `wrong_count` (`test_admin_and_audio.py` PASSED) |
| Flashcard | Completed | Thẻ lật 3D, đánh dấu thuộc/chưa thuộc (`test_learning_and_vocab.py` PASSED) |
| Speed Match | Completed | Phiên chơi UUID chống gian lận & leaderboard (`test_learning_and_vocab.py` PASSED) |
| AI Dictionary | Completed | Floating widget mọi trang học, JSON validation (`test_ai.py` mocked PASSED) |
| Community | Completed | CRUD bài viết/bình luận, like chống trùng, report, chống XSS (`test_gamification_and_forum.py` PASSED) |
| Leaderboard | Completed | Top XP (all/month/week) & Top Streak + vị trí cá nhân (`test_gamification_and_forum.py` PASSED) |
| Admin | Completed | RBAC ADMIN, thống kê, CRUD users/levels/topics/lessons/vocab, kiểm duyệt (`test_admin_and_audio.py` PASSED) |
| Testing | Completed | 14/14 unit & API integration tests PASS trên SQLite ORM; MySQL & Live Gemini sẵn sàng cấu hình qua `.env` |
