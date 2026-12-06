# Danh sách Test Cases – English Communication Learning Platform

| Mã TC | Phân hệ | Kịch bản kiểm thử | Kết quả kỳ vọng |
|---|---|---|---|
| TC-AUTH-01 | Authentication | Đăng ký tài khoản hợp lệ (`username`, `email`, `password` mạnh, `confirm_password`) | `201 Created`, trả Access Token & Refresh Token |
| TC-AUTH-02 | Authentication | Đăng ký trùng email hoặc trùng username | `409 Conflict`, thông báo lỗi rõ ràng |
| TC-AUTH-03 | Authentication | Đăng nhập đúng & sai mật khẩu | Đúng → `200 OK`; Sai → `401 Unauthorized` |
| TC-AUTH-04 | Authentication | Xoay vòng Refresh Token & thu hồi khi Logout | Token cũ sau rotate/logout → `401 Unauthorized` |
| TC-AUTH-05 | Security/RBAC | Truy cập API không token, token hết hạn, USER gọi API ADMIN | Không token/hết hạn → `401`; USER gọi `/api/admin/*` → `403 Forbidden` |
| TC-LRN-01 | Learning Path | Kiểm tra mở khóa A1 → A2 và khóa bài học chưa hoàn thành bài trước | A1 mở, A2 khóa → `403`; hoàn thành bài 1 mới mở bài 2 |
| TC-LRN-02 | Learning Path | Hoàn thành bài học lần 1 & gọi lại lần 2 | Lần 1 cộng XP; lần 2 `xp_awarded == 0` (chống farm XP) |
| TC-VOC-01 | Listen & Fill | Lấy thử thách Nghe & Điền chữ | Payload không lộ `word`, giữ nguyên dấu cách/gạch nối |
| TC-VOC-02 | Listen & Fill | Nhập ký tự không hợp lệ, trả lời sai, trả lời đúng (không phân biệt hoa/thường) | Ký tự lạ → `422`; Sai → tăng `wrong_count`; Đúng → tăng `mastery_level`, cập nhật `next_review_date` |
| TC-VOC-03 | Audio | Tải âm thanh từ vựng `/api/vocabulary/{id}/audio` | `200 OK`, `audio/wav` thực tế |
| TC-GAM-01 | Streak | Tính Streak qua ngày mới (`Asia/Ho_Chi_Minh`) | Cùng ngày không tăng trùng; ngày liên tiếp +1; bỏ 1 ngày reset về 1 |
| TC-GAM-02 | Mascot Shop | Mua vật phẩm khi đủ/thiếu XP & trang bị vật phẩm chưa sở hữu | Đủ XP → `200`; Thiếu XP → `403`; Trang bị khi chưa mua → `403` |
| TC-GAM-03 | Speed Match | Bắt đầu phiên chơi, nộp chéo user, nộp lại token cũ | Nộp chéo user → `403`; Nộp đúng → tính XP <= 15; Nộp lại → `409` |
| TC-AI-01 | AI Gemini | Tra từ điển AI, chấm Writing, đánh giá Speaking (mocked & live) | JSON chuẩn Pydantic, lưu `ai_usage_logs` |
| TC-AI-02 | AI Error Handling | Thiếu API Key, JSON sai định dạng, vượt quota | Thiếu key → `503`; JSON lỗi → `502`; Quota → `429` |
| TC-COM-01 | Community | Tạo bài chứa `<script>`, like/unlike chống trùng, comment, báo cáo | Script bị escape; like 2 lần vẫn `likes_count=1`; xóa comment người khác → `403` |
| TC-ADM-01 | Admin | Tạo/sửa/xóa từ vựng, khóa xóa level còn topic, duyệt báo cáo ẩn bài | Xóa level có topic → `409`; duyệt báo cáo ẩn bài → user xem trả `404` |
