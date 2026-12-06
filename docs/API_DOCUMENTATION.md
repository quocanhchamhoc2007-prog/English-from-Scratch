# API Specification – English Communication Learning Platform

Base URL: `/api` | Auth Header: `Authorization: Bearer <access_token>`

## Quy ước Lỗi Thống nhất
Mọi lỗi trả về dạng JSON:
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Thông báo tiếng Việt rõ ràng",
    "details": []
  }
}
```
Mã HTTP chuẩn: `200 OK`, `201 Created`, `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`, `409 Conflict`, `422 Unprocessable Entity`, `429 Too Many Requests`, `503 Service Unavailable`.

---

## 1. Authentication (`/api/auth`)
| Method | Endpoint | Auth | Mô tả |
|---|---|---|---|
| POST | `/api/auth/register` | Public | Đăng ký tài khoản (`username`, `email`, `password`, `confirm_password`) → `201` trả tokens + user |
| POST | `/api/auth/login` | Public | Đăng nhập bằng `identifier` (email hoặc username) + `password` → `200` trả tokens + user |
| POST | `/api/auth/refresh` | Public | Đổi `refresh_token` hợp lệ lấy Access Token mới (xoay vòng/thu hồi token cũ nếu cần) |
| POST | `/api/auth/logout` | Auth | Thu hồi `refresh_token` trong DB (`revoked_at = now()`) |
| GET | `/api/auth/me` | Auth | Lấy thông tin user hiện tại kèm linh vật & mục tiêu |
| PUT | `/api/auth/change-password` | Auth | Đổi mật khẩu (`current_password`, `new_password`, `confirm_password`) |

## 2. Users & Placement (`/api/users`)
| Method | Endpoint | Auth | Mô tả |
|---|---|---|---|
| GET | `/api/users/me` | Auth | Hồ sơ chi tiết cá nhân |
| PUT | `/api/users/me` | Auth | Cập nhật `username`, `avatar_url`, mục tiêu học tập (`daily_xp_target`, `daily_minutes_target`) |
| GET | `/api/users/me/statistics` | Auth | Thống kê học tập tổng hợp (XP, streak, từ đã học, bài đã hoàn thành, phút học, lịch sử speaking/writing) |
| GET | `/api/users/me/placement-test` | Auth | Lấy câu hỏi kiểm tra xếp lớp nhanh (A1→B2) |
| POST | `/api/users/me/placement-test` | Auth | Nộp bài xếp lớp, cập nhật `current_level` ban đầu và đánh dấu hoàn thành onboarding |

## 3. Mascots & Shop (`/api/mascots`, `/api/users/me/mascot`)
| Method | Endpoint | Auth | Mô tả |
|---|---|---|---|
| GET | `/api/mascots` | Public | Danh sách 3 linh vật hệ thống |
| POST | `/api/users/me/mascot` | Auth | Chọn/đổi linh vật (`mascot_id`) và cập nhật onboarding |
| GET | `/api/mascots/items` | Auth | Danh sách vật phẩm linh vật kèm trạng thái `owned`, `equipped` của user |
| POST | `/api/mascots/items/{item_id}/purchase` | Auth | Mua vật phẩm bằng XP (kiểm tra đủ XP & chưa sở hữu, trừ XP atomic) |
| POST | `/api/mascots/items/{item_id}/equip` | Auth | Trang bị hoặc tháo vật phẩm đã sở hữu |

## 4. Dashboard (`/api/dashboard`)
| Method | Endpoint | Auth | Mô tả |
|---|---|---|---|
| GET | `/api/dashboard` | Auth | Dữ liệu tổng hợp Dashboard (user, mascot state, stats, continue_lesson, level_progress, daily_goal, recommended_lessons, due_vocab_count, streak_warning) |
| GET | `/api/dashboard/activity` | Auth | Lịch học 14/30 ngày gần nhất & lịch sử XP |
| GET | `/api/dashboard/progress` | Auth | Tiến độ chi tiết 4 cấp độ A1–B2 và danh sách huy hiệu |

## 5. Learning Path & Lessons (`/api/levels`, `/api/topics`, `/api/lessons`)
| Method | Endpoint | Auth | Mô tả |
|---|---|---|---|
| GET | `/api/levels` | Auth | Danh sách 4 cấp độ với trạng thái `is_unlocked`, `completion_pct` |
| GET | `/api/topics` | Auth | Danh sách chủ đề (filter `level_code`), kèm tiến độ và trạng thái khóa |
| GET | `/api/topics/{topic_id}` | Auth | Chi tiết chủ đề & danh sách bài học |
| GET | `/api/lessons/{lesson_id}` | Auth | Chi tiết bài học (vocabularies + lesson_questions theo 4 kỹ năng); trả `403` nếu chưa mở khóa |
| POST | `/api/lessons/{lesson_id}/start` | Auth | Đánh dấu bắt đầu học (`IN_PROGRESS`) |
| POST | `/api/lessons/{lesson_id}/complete` | Auth | Hoàn thành bài học, cộng XP 1 lần duy nhất, cập nhật Streak & Achievements |
| GET | `/api/lessons/{lesson_id}/progress` | Auth | Tiến độ hiện tại của bài học |

## 6. Vocabulary & Listen-Fill (`/api/vocabulary`)
| Method | Endpoint | Auth | Mô tả |
|---|---|---|---|
| GET | `/api/vocabulary` | Auth | Danh sách từ vựng (filter `topic_id`, `lesson_id`, `search`, phân trang) kèm trạng thái tiến độ của user |
| GET | `/api/vocabulary/review` | Auth | Danh sách từ cần ôn tập (`wrong_count > 0` hoặc `is_known = false` hoặc đến hạn) |
| GET | `/api/vocabulary/listen-fill` | Auth | Tạo thử thách Nghe & Điền chữ (trả về độ dài, vị trí gợi ý, mask `_ E _ _ O`, `audio_url`, **không trả đáp án `word`**) |
| GET | `/api/vocabulary/{vocab_id}` | Auth | Chi tiết 1 từ vựng (IPA, nghĩa, ảnh, collocations, examples) |
| POST | `/api/vocabulary/{vocab_id}/answer` | Auth | Kiểm tra đáp án Nghe & Điền chữ hoặc đánh dấu thuộc/chưa thuộc; cập nhật SRS & trả đáp án đầy đủ |

## 7. Quiz & Listening (`/api/quiz`)
| Method | Endpoint | Auth | Mô tả |
|---|---|---|---|
| POST | `/api/quiz/submit` | Auth | Nộp bài tập Listening/Quiz theo `lesson_id` & `answers`, chấm điểm server, trả transcript & giải thích |
| GET | `/api/quiz/history` | Auth | Lịch sử các lần làm bài kiểm tra |
| GET | `/api/quiz/results/{result_id}` | Auth | Chi tiết 1 kết quả quiz (kiểm tra quyền sở hữu `user_id`) |

## 8. Daily Review (`/api/review/daily`)
| Method | Endpoint | Auth | Mô tả |
|---|---|---|---|
| GET | `/api/review/daily` | Auth | Lấy 5–10 từ đến hạn ôn tập ưu tiên `wrong_count` cao |
| POST | `/api/review/daily/submit` | Auth | Nộp kết quả Daily Review, cập nhật SRS cho từng từ, cộng 10 XP (tối đa 1 lần/ngày) |

## 9. Flashcard (`/api/flashcards`)
| Method | Endpoint | Auth | Mô tả |
|---|---|---|---|
| GET | `/api/flashcards` | Auth | Lấy bộ flashcard (filter `topic_id`, `limit`) |
| POST | `/api/flashcards/{vocab_id}/mark` | Auth | Đánh dấu `known=true/false`, cập nhật `user_vocab_progress` & SRS |
| GET | `/api/flashcards/review` | Auth | Lấy các flashcard được đánh dấu chưa thuộc |

## 10. Mini-game Speed Match (`/api/games/speed-match`)
| Method | Endpoint | Auth | Mô tả |
|---|---|---|---|
| GET | `/api/games/speed-match` | Auth | Khởi tạo phiên chơi mới (`session_token`, danh sách từ EN và nghĩa VI xáo trộn) |
| POST | `/api/games/speed-match/submit` | Auth | Nộp `session_token` & `matches`, Backend chấm điểm, tính thời gian, cộng tối đa 15 XP |
| GET | `/api/games/speed-match/leaderboard` | Auth | Kỷ lục cá nhân & top điểm Speed Match |

## 11. AI Engine – Gemini (`/api/ai`)
| Method | Endpoint | Auth | Mô tả |
|---|---|---|---|
| POST | `/api/ai/dictionary` | Auth (Rate-limited) | Từ điển AI Anh-Việt / Việt-Anh trả JSON có cấu trúc |
| POST | `/api/ai/speaking/evaluate` | Auth (Rate-limited) | Đánh giá bài luyện nói (văn bản nhận diện + câu mẫu + tùy chọn audio) |
| POST | `/api/ai/writing/evaluate` | Auth (Rate-limited) | Chấm & phân tích bài viết (điểm, bản sửa, lỗi, giải thích tiếng Việt, gợi ý) |
| POST | `/api/ai/conversation` | Auth (Rate-limited) | Luyện hội thoại theo tình huống với Gemini |
| GET | `/api/ai/usage` | Auth | Lịch sử sử dụng AI của người dùng |

## 12. Community Forum (`/api/forum`)
| Method | Endpoint | Auth | Mô tả |
|---|---|---|---|
| GET | `/api/forum/posts` | Auth | Danh sách bài viết (filter `level_tag`, `search`, phân trang) |
| POST | `/api/forum/posts` | Auth | Tạo bài viết mới (escape XSS) |
| GET | `/api/forum/posts/{post_id}` | Auth | Chi tiết bài viết kèm trạng thái `liked_by_me` |
| PUT | `/api/forum/posts/{post_id}` | Auth | Sửa bài viết (chỉ tác giả hoặc ADMIN) |
| DELETE | `/api/forum/posts/{post_id}` | Auth | Xóa bài viết (chỉ tác giả hoặc ADMIN) |
| POST | `/api/forum/posts/{post_id}/like` | Auth | Thả tim (1 lần/user, chống tăng `likes_count` giả) |
| DELETE | `/api/forum/posts/{post_id}/like` | Auth | Bỏ thích |
| GET | `/api/forum/posts/{post_id}/comments` | Auth | Danh sách bình luận |
| POST | `/api/forum/posts/{post_id}/comments` | Auth | Thêm bình luận |
| DELETE | `/api/forum/comments/{comment_id}` | Auth | Xóa bình luận (chỉ tác giả hoặc ADMIN) |
| POST | `/api/forum/reports` | Auth | Báo cáo bài viết/bình luận vi phạm |

## 13. Leaderboard (`/api/leaderboard`)
| Method | Endpoint | Auth | Mô tả |
|---|---|---|---|
| GET | `/api/leaderboard/xp` | Auth | Top XP (`period=all|week|month`, phân trang + thứ hạng của `current_user`) |
| GET | `/api/leaderboard/streak` | Auth | Top Streak (phân trang + thứ hạng của `current_user`) |

## 14. Admin (`/api/admin`) — Yêu cầu `role == ADMIN`
| Method | Endpoint | Mô tả |
|---|---|---|
| GET | `/api/admin/dashboard` | Thống kê hệ thống (tổng user, active user, tổng bài học, lượt hoàn thành, phân bố cấp độ) |
| GET/PUT | `/api/admin/users`, `/api/admin/users/{user_id}` | Danh sách, tìm kiếm, khóa/mở khóa `is_active`, đổi `role` |
| GET/POST/PUT/DELETE | `/api/admin/levels`, `/api/admin/levels/{level_id}` | Quản lý cấp độ (không cho xóa nếu còn topics) |
| GET/POST/PUT/DELETE | `/api/admin/topics`, `/api/admin/topics/{topic_id}` | Quản lý chủ đề |
| GET/POST/PUT/DELETE | `/api/admin/lessons`, `/api/admin/lessons/{lesson_id}` | Quản lý bài học (xuất bản/ẩn, thứ tự, XP) |
| GET/POST/PUT/DELETE | `/api/admin/questions`, `/api/admin/questions/{question_id}` | Quản lý câu hỏi 4 kỹ năng |
| GET/POST/PUT/DELETE | `/api/admin/vocabulary`, `/api/admin/vocabulary/{vocab_id}` | Quản lý từ vựng, IPA, ví dụ, ảnh, âm thanh |
| GET/PUT/DELETE | `/api/admin/forum/posts`, `/api/admin/forum/reports`, `/api/admin/forum/reports/{report_id}` | Kiểm duyệt bài viết, bình luận và xử lý báo cáo |
