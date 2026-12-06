# Entity Relationship Diagram (ERD) & Database Schema

Database: `english_comm_db` | Engine: MySQL 8.0+ (`InnoDB`) | Charset: `utf8mb4` | Collation: `utf8mb4_unicode_ci`

## 1. Sơ đồ ERD (Mermaid)

```mermaid
erDiagram
    mascots ||--o{ users : "chosen_by"
    levels ||--o{ topics : "contains"
    topics ||--o{ lessons : "contains"
    topics ||--o{ vocabularies : "groups"
    lessons ||--o{ vocabularies : "teaches"
    vocabularies ||--o{ vocabulary_examples : "has"
    lessons ||--o{ lesson_questions : "contains"

    users ||--o{ refresh_tokens : "owns"
    users ||--o| learning_goals : "sets"
    users ||--o{ lesson_progress : "tracks"
    lessons ||--o{ lesson_progress : "tracked_in"
    users ||--o{ user_vocab_progress : "tracks"
    vocabularies ||--o{ user_vocab_progress : "tracked_in"
    users ||--o{ quiz_results : "submits"
    lessons ||--o{ quiz_results : "evaluated_by"
    users ||--o{ speaking_attempts : "practices"
    users ||--o{ writing_attempts : "practices"
    users ||--o{ speed_match_sessions : "plays"
    users ||--o{ daily_activities : "logs"
    users ||--o{ user_achievements : "unlocks"

    mascot_items ||--o{ user_mascot_items : "owned_via"
    users ||--o{ user_mascot_items : "purchases"

    users ||--o{ forum_posts : "authors"
    forum_posts ||--o{ forum_comments : "receives"
    users ||--o{ forum_comments : "writes"
    users ||--o{ user_likes : "likes"
    forum_posts ||--o{ user_likes : "liked_by"
    users ||--o{ forum_reports : "submits"
    forum_posts ||--o{ forum_reports : "reported_in"
    forum_comments ||--o{ forum_reports : "reported_in"

    users ||--o{ ai_usage_logs : "triggers"
```

---

## 2. Chi tiết 9 Bảng Nền tảng & Các Bảng Mở rộng

### Nhóm 1: Tài khoản & Linh vật

#### 1. `mascots` (Bảng nền tảng #1)
| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | INT AUTO_INCREMENT | PK | ID linh vật |
| `code` | VARCHAR(50) | UNIQUE, NOT NULL | `wise_owl`, `swift_fox`, `steady_bear` |
| `name` | VARCHAR(100) | NOT NULL | Cú Thông Thái, Cáo Nhanh Nhẹn, Gấu Kiên Trì |
| `description` | TEXT | NOT NULL | Mô tả tính cách linh vật |
| `avatar_url` | VARCHAR(255) | NOT NULL | Đường dẫn ảnh/SVG đại diện |
| `created_at` | DATETIME | DEFAULT CURRENT_TIMESTAMP | Ngày tạo |

#### 2. `users` (Bảng nền tảng #2)
| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | INT AUTO_INCREMENT | PK | ID người dùng |
| `username` | VARCHAR(50) | UNIQUE, NOT NULL, INDEX | Tên đăng nhập |
| `email` | VARCHAR(120) | UNIQUE, NOT NULL, INDEX | Email |
| `password_hash` | VARCHAR(255) | NOT NULL | Mật khẩu băm bcrypt |
| `role` | ENUM('USER','ADMIN') | DEFAULT 'USER', NOT NULL | Phân quyền |
| `is_active` | BOOLEAN | DEFAULT TRUE, NOT NULL | Trạng thái hoạt động |
| `avatar_url` | VARCHAR(255) | NULL | Ảnh đại diện |
| `mascot_id` | INT | FK -> `mascots.id` ON DELETE SET NULL | Linh vật đã chọn |
| `current_level` | VARCHAR(10) | DEFAULT 'A1', NOT NULL | Cấp độ hiện tại (A1/A2/B1/B2) |
| `total_xp` | INT | DEFAULT 0, NOT NULL, INDEX | Tổng XP tích lũy |
| `current_streak` | INT | DEFAULT 0, NOT NULL, INDEX | Chuỗi ngày học hiện tại |
| `longest_streak` | INT | DEFAULT 0, NOT NULL | Chuỗi dài nhất |
| `last_study_date` | DATE | NULL | Ngày học gần nhất (`Asia/Ho_Chi_Minh`) |
| `onboarding_completed` | BOOLEAN | DEFAULT FALSE | Đã hoàn thành chọn linh vật/mục tiêu |
| `created_at` | DATETIME | DEFAULT CURRENT_TIMESTAMP | Ngày tham gia |
| `updated_at` | DATETIME | ON UPDATE CURRENT_TIMESTAMP | Ngày cập nhật |

#### 3. `refresh_tokens`
- `id` (PK), `user_id` (FK -> `users.id` ON DELETE CASCADE, INDEX), `token_hash` (VARCHAR(128) UNIQUE), `expires_at` (DATETIME), `revoked_at` (DATETIME NULL), `created_at` (DATETIME).

#### 4. `learning_goals`
- `id` (PK), `user_id` (FK -> `users.id` ON DELETE CASCADE, UNIQUE), `daily_xp_target` (INT DEFAULT 30), `daily_minutes_target` (INT DEFAULT 15), `created_at`, `updated_at`.

#### 5. `mascot_items` & 6. `user_mascot_items`
- `mascot_items`: `id` (PK), `name`, `description`, `image_url`, `item_type` (ENUM `'OUTFIT','ACCESSORY','CROWN'`), `price_xp` (INT), `css_class` (VARCHAR(64)).
- `user_mascot_items`: `id` (PK), `user_id` (FK -> `users.id` ON DELETE CASCADE), `item_id` (FK -> `mascot_items.id` ON DELETE CASCADE), `purchased_at`, `is_equipped` (BOOLEAN DEFAULT FALSE). UNIQUE(`user_id`, `item_id`).

---

### Nhóm 2: Lộ trình Học tập & Từ vựng

#### 7. `levels`
- `id` (PK), `code` (VARCHAR(10) UNIQUE: `A1`, `A2`, `B1`, `B2`), `name` (VARCHAR(100)), `description` (TEXT), `order_index` (INT UNIQUE), `required_prev_completion_pct` (INT DEFAULT 80).

#### 8. `topics` (Bảng nền tảng #3)
- `id` (PK), `level_id` (FK -> `levels.id` ON DELETE RESTRICT, INDEX), `title` (VARCHAR(150)), `title_vi` (VARCHAR(150)), `description` (TEXT), `icon` (VARCHAR(50)), `order_index` (INT), `is_published` (BOOLEAN DEFAULT TRUE), `created_at`.

#### 9. `lessons`
- `id` (PK), `topic_id` (FK -> `topics.id` ON DELETE CASCADE, INDEX), `title` (VARCHAR(180)), `description` (TEXT), `order_index` (INT), `estimated_minutes` (INT DEFAULT 15), `xp_reward` (INT DEFAULT 20), `is_published` (BOOLEAN DEFAULT TRUE), `created_at`.

#### 10. `lesson_questions`
- `id` (PK), `lesson_id` (FK -> `lessons.id` ON DELETE CASCADE, INDEX), `skill_type` (ENUM `'VOCABULARY','LISTENING','SPEAKING','WRITING'`), `question_type` (VARCHAR(50)), `question_content` (TEXT), `options_json` (JSON NULL), `correct_answer` (TEXT NULL), `explanation` (TEXT NULL), `audio_url` (VARCHAR(255) NULL), `image_url` (VARCHAR(255) NULL), `order_index` (INT DEFAULT 1).

#### 11. `vocabularies` (Bảng nền tảng #4)
- `id` (PK), `topic_id` (FK -> `topics.id` ON DELETE CASCADE, INDEX), `lesson_id` (FK -> `lessons.id` ON DELETE SET NULL, INDEX), `word` (VARCHAR(120), INDEX), `ipa` (VARCHAR(120)), `part_of_speech` (VARCHAR(50)), `meaning_vi` (VARCHAR(255)), `image_url` (VARCHAR(255)), `audio_url` (VARCHAR(255) NULL), `collocations_json` (JSON NULL), `created_at`.

#### 12. `vocabulary_examples` (Bảng nền tảng #5)
- `id` (PK), `vocabulary_id` (FK -> `vocabularies.id` ON DELETE CASCADE, INDEX), `sentence_en` (TEXT), `sentence_vi` (TEXT), `audio_url` (VARCHAR(255) NULL).

---

### Nhóm 3: Tiến độ, Ôn tập, Đánh giá & Gamification

#### 13. `user_vocab_progress` (Bảng nền tảng #6)
- `id` (PK), `user_id` (FK -> `users.id` ON DELETE CASCADE), `vocabulary_id` (FK -> `vocabularies.id` ON DELETE CASCADE), `mastery_level` (TINYINT DEFAULT 0), `wrong_count` (INT DEFAULT 0), `correct_count` (INT DEFAULT 0), `is_known` (BOOLEAN DEFAULT FALSE), `next_review_date` (DATE INDEX), `last_reviewed_at` (DATETIME). UNIQUE(`user_id`, `vocabulary_id`).

#### 14. `lesson_progress`
- `id` (PK), `user_id` (FK -> `users.id` ON DELETE CASCADE), `lesson_id` (FK -> `lessons.id` ON DELETE CASCADE), `status` (ENUM `'NOT_STARTED','IN_PROGRESS','COMPLETED'`), `completion_percentage` (INT DEFAULT 0), `xp_claimed` (BOOLEAN DEFAULT FALSE), `completed_at` (DATETIME NULL), `updated_at` (DATETIME). UNIQUE(`user_id`, `lesson_id`).

#### 15. `quiz_results` (Bảng nền tảng #7)
- `id` (PK), `user_id` (FK -> `users.id` ON DELETE CASCADE, INDEX), `lesson_id` (FK -> `lessons.id` ON DELETE SET NULL), `quiz_type` (VARCHAR(50)), `score` (FLOAT), `total_questions` (INT), `correct_answers` (INT), `xp_awarded` (INT DEFAULT 0), `details_json` (JSON NULL), `completed_at` (DATETIME DEFAULT CURRENT_TIMESTAMP).

#### 16. `speaking_attempts` & 17. `writing_attempts`
- `speaking_attempts`: `id` (PK), `user_id` (FK -> `users.id` ON DELETE CASCADE, INDEX), `lesson_id` (FK -> `lessons.id` ON DELETE SET NULL), `question_id` (FK -> `lesson_questions.id` ON DELETE SET NULL), `expected_text` (TEXT), `recognized_text` (TEXT), `evaluation_json` (JSON), `audio_reference` (VARCHAR(255) NULL), `score` (FLOAT), `created_at`.
- `writing_attempts`: `id` (PK), `user_id` (FK -> `users.id` ON DELETE CASCADE, INDEX), `lesson_id` (FK -> `lessons.id` ON DELETE SET NULL), `question_id` (FK -> `lesson_questions.id` ON DELETE SET NULL), `original_text` (TEXT), `corrected_text` (TEXT), `evaluation_json` (JSON), `score` (FLOAT), `created_at`.

#### 18. `speed_match_sessions`
- `id` (PK), `session_token` (VARCHAR(64) UNIQUE), `user_id` (FK -> `users.id` ON DELETE CASCADE, INDEX), `pairs_json` (JSON), `started_at` (DATETIME), `submitted_at` (DATETIME NULL), `duration_seconds` (FLOAT NULL), `correct_pairs` (INT DEFAULT 0), `score` (INT DEFAULT 0), `xp_awarded` (INT DEFAULT 0).

#### 19. `daily_activities`
- `id` (PK), `user_id` (FK -> `users.id` ON DELETE CASCADE), `activity_date` (DATE INDEX), `xp_earned` (INT DEFAULT 0), `study_minutes` (INT DEFAULT 0), `completed_lessons` (INT DEFAULT 0), `daily_goal_xp_claimed` (BOOLEAN DEFAULT FALSE). UNIQUE(`user_id`, `activity_date`).

#### 20. `user_achievements`
- `id` (PK), `user_id` (FK -> `users.id` ON DELETE CASCADE), `achievement_code` (VARCHAR(64)), `title` (VARCHAR(120)), `description` (VARCHAR(255)), `unlocked_at` (DATETIME DEFAULT CURRENT_TIMESTAMP). UNIQUE(`user_id`, `achievement_code`).

---

### Nhóm 4: Cộng đồng & AI Logs

#### 21. `forum_posts` (Bảng nền tảng #8)
- `id` (PK), `user_id` (FK -> `users.id` ON DELETE CASCADE, INDEX), `level_tag` (ENUM `'A1','A2','B1','B2','GENERAL'`, INDEX), `title` (VARCHAR(200)), `content` (TEXT), `likes_count` (INT DEFAULT 0), `comments_count` (INT DEFAULT 0), `is_hidden` (BOOLEAN DEFAULT FALSE), `created_at` (DATETIME, INDEX), `updated_at` (DATETIME).

#### 22. `forum_comments` (Bảng nền tảng #9)
- `id` (PK), `post_id` (FK -> `forum_posts.id` ON DELETE CASCADE, INDEX), `user_id` (FK -> `users.id` ON DELETE CASCADE), `content` (TEXT), `is_hidden` (BOOLEAN DEFAULT FALSE), `created_at` (DATETIME).

#### 23. `user_likes`
- `id` (PK), `user_id` (FK -> `users.id` ON DELETE CASCADE), `post_id` (FK -> `forum_posts.id` ON DELETE CASCADE), `created_at`. UNIQUE(`user_id`, `post_id`).

#### 24. `forum_reports`
- `id` (PK), `reporter_id` (FK -> `users.id` ON DELETE CASCADE), `post_id` (FK -> `forum_posts.id` ON DELETE CASCADE NULL), `comment_id` (FK -> `forum_comments.id` ON DELETE CASCADE NULL), `reason` (VARCHAR(255)), `status` (ENUM `'PENDING','RESOLVED','DISMISSED'` DEFAULT `'PENDING'`), `resolved_by` (FK -> `users.id` ON DELETE SET NULL NULL), `created_at`, `resolved_at`.

#### 25. `ai_usage_logs`
- `id` (PK), `user_id` (FK -> `users.id` ON DELETE SET NULL, INDEX), `feature_type` (VARCHAR(50)), `model_name` (VARCHAR(80)), `status` (ENUM `'SUCCESS','ERROR','TIMEOUT','INVALID_JSON'`), `latency_ms` (INT NULL), `error_message` (VARCHAR(255) NULL), `created_at` (DATETIME, INDEX).
