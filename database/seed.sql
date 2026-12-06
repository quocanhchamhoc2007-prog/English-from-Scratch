-- ============================================================================
-- English Communication Learning Platform - Seed Data (MySQL 8.0+)
-- Charset: utf8mb4
-- Note: Admin & Demo users are created via backend/scripts/seed.py using env vars.
-- ============================================================================

USE english_comm_db;
SET NAMES utf8mb4;

-- 1. Mascots (3 required mascots)
INSERT INTO mascots (id, code, name, description, avatar_url) VALUES
(1, 'wise_owl', 'Cú Thông Thái', 'Điềm tĩnh, sâu sắc và luôn đồng hành giải thích ngữ pháp cặn kẽ.', '/assets/images/mascots/wise_owl.svg'),
(2, 'swift_fox', 'Cáo Nhanh Nhẹn', 'Năng động, nhạy bén và truyền cảm hứng phản xạ giao tiếp nhanh.', '/assets/images/mascots/swift_fox.svg'),
(3, 'steady_bear', 'Gấu Kiên Trì', 'Ấm áp, bền bỉ và cổ vũ bạn giữ vững chuỗi Streak mỗi ngày.', '/assets/images/mascots/steady_bear.svg')
ON DUPLICATE KEY UPDATE name=VALUES(name), description=VALUES(description), avatar_url=VALUES(avatar_url);

-- 2. Mascot Shop Items
INSERT INTO mascot_items (id, name, description, image_url, item_type, price_xp, css_class) VALUES
(1, 'Kính Tri Thức', 'Cặp kính tròn giúp linh vật trông thông thái hơn.', '/assets/images/items/glasses.svg', 'ACCESSORY', 40, 'item-glasses'),
(2, 'Khăn Choàng Xanh', 'Khăn choàng cổ học thuật màu xanh đại dương.', '/assets/images/items/scarf.svg', 'OUTFIT', 60, 'item-scarf'),
(3, 'Áo Choàng Học Giả', 'Trang phục cử nhân dành cho người chăm chỉ.', '/assets/images/items/robe.svg', 'OUTFIT', 120, 'item-robe'),
(4, 'Tai Nghe Giao Tiếp', 'Tai nghe luyện Listening chuyên nghiệp.', '/assets/images/items/headset.svg', 'ACCESSORY', 80, 'item-headset'),
(5, 'Mũ Tốt Nghiệp', 'Biểu tượng chinh phục cột mốc tiếng Anh.', '/assets/images/items/grad_cap.svg', 'ACCESSORY', 100, 'item-grad-cap'),
(6, 'Vương Miện Streak', 'Vương miện vàng danh giá cho thành tích cao.', '/assets/images/items/crown.svg', 'CROWN', 200, 'item-crown')
ON DUPLICATE KEY UPDATE name=VALUES(name), price_xp=VALUES(price_xp);

-- 3. Levels (A1 -> B2)
INSERT INTO levels (id, code, name, description, order_index, required_prev_completion_pct) VALUES
(1, 'A1', 'Beginner', 'Dành cho người mất gốc và mới bắt đầu làm quen giao tiếp cơ bản.', 1, 0),
(2, 'A2', 'Elementary', 'Giao tiếp tình huống hằng ngày: du lịch, nhà hàng, sức khỏe, công việc.', 2, 50),
(3, 'B1', 'Intermediate', 'Phỏng vấn, trình bày ý kiến, công nghệ, môi trường và công việc.', 3, 50),
(4, 'B2', 'Upper Intermediate', 'Đàm phán, thuyết trình, tư duy phản biện và giao tiếp chuyên nghiệp.', 4, 50)
ON DUPLICATE KEY UPDATE name=VALUES(name), description=VALUES(description), required_prev_completion_pct=VALUES(required_prev_completion_pct);

-- 4. Topics (40 topics: 10 per level)
INSERT INTO topics (id, level_id, title, title_vi, description, icon, order_index, is_published) VALUES
-- A1 (1..10)
(1, 1, 'Greetings', 'Chào hỏi', 'Học cách chào hỏi, tạm biệt và hỏi thăm lịch sự.', 'wave', 1, 1),
(2, 1, 'Introducing Yourself', 'Giới thiệu bản thân', 'Nói tên, tuổi, quốc tịch và nghề nghiệp cơ bản.', 'user', 2, 1),
(3, 1, 'Family', 'Gia đình', 'Từ vựng và câu giới thiệu các thành viên gia đình.', 'home', 3, 1),
(4, 1, 'Numbers and Time', 'Số đếm và thời gian', 'Đếm số, hỏi giờ và nói lịch trình đơn giản.', 'clock', 4, 1),
(5, 1, 'Food and Drinks', 'Đồ ăn và thức uống', 'Gọi món ăn, đồ uống và nói về sở thích ẩm thực.', 'coffee', 5, 1),
(6, 1, 'Shopping', 'Mua sắm', 'Hỏi giá tiền, kích cỡ và thanh toán tại cửa hàng.', 'bag', 6, 1),
(7, 1, 'Daily Activities', 'Hoạt động hằng ngày', 'Miêu tả thói quen buổi sáng, đi làm và nghỉ ngơi.', 'sun', 7, 1),
(8, 1, 'Directions', 'Hỏi đường', 'Hỏi và chỉ đường cơ bản trong thành phố.', 'map', 8, 1),
(9, 1, 'At School', 'Ở trường học', 'Giao tiếp trong lớp học, hỏi bài và đồ dùng học tập.', 'book', 9, 1),
(10, 1, 'Hobbies', 'Sở thích', 'Chia sẻ sở thích cá nhân và hoạt động cuối tuần.', 'star', 10, 1),
-- A2 (11..20)
(11, 2, 'Travel', 'Du lịch', 'Đặt vé, hỏi thông tin sân bay và điểm tham quan.', 'plane', 1, 1),
(12, 2, 'Hotel', 'Khách sạn', 'Nhận phòng, trả phòng và yêu cầu dịch vụ phòng.', 'building', 2, 1),
(13, 2, 'Restaurant', 'Nhà hàng', 'Đặt bàn, gọi món và xử lý tình huống khi ăn uống.', 'utensils', 3, 1),
(14, 2, 'Health', 'Sức khỏe', 'Mô tả triệu chứng thông thường và hỏi thăm sức khỏe.', 'heart', 4, 1),
(15, 2, 'Transportation', 'Giao thông', 'Đi xe buýt, tàu điện, taxi và hỏi tuyến đường.', 'bus', 5, 1),
(16, 2, 'Weather', 'Thời tiết', 'Hỏi đáp về thời tiết và dự báo theo mùa.', 'cloud', 6, 1),
(17, 2, 'Work', 'Công việc', 'Nói về nhiệm vụ hằng ngày và đồng nghiệp nơi công sở.', 'briefcase', 7, 1),
(18, 2, 'Making Plans', 'Lên kế hoạch', 'Mời bạn bè, hẹn lịch và sắp xếp cuộc gặp.', 'calendar', 8, 1),
(19, 2, 'Shopping Advanced', 'Mua sắm nâng cao', 'Đổi trả hàng, so sánh chất lượng và mặc cả lịch sự.', 'tag', 9, 1),
(20, 2, 'Social Communication', 'Giao tiếp xã hội', 'Bắt chuyện tự nhiên, khen ngợi và cảm ơn.', 'chat', 10, 1),
-- B1 (21..30)
(21, 3, 'Job Interview', 'Phỏng vấn', 'Trả lời câu hỏi phỏng vấn về điểm mạnh và kinh nghiệm.', 'award', 1, 1),
(22, 3, 'Education', 'Giáo dục', 'Thảo luận về phương pháp học tập và kỹ năng.', 'graduation', 2, 1),
(23, 3, 'Technology', 'Công nghệ', 'Trao đổi về thiết bị số, AI và thói quen sử dụng.', 'cpu', 3, 1),
(24, 3, 'Environment', 'Môi trường', 'Bàn luận về tái chế, biến đổi khí hậu và sống xanh.', 'leaf', 4, 1),
(25, 3, 'Relationships', 'Các mối quan hệ', 'Giao tiếp thấu hiểu trong gia đình và bạn bè.', 'users', 5, 1),
(26, 3, 'Travel Experiences', 'Trải nghiệm du lịch', 'Kể lại kỷ niệm chuyến đi và đánh giá dịch vụ.', 'compass', 6, 1),
(27, 3, 'Expressing Opinions', 'Trình bày ý kiến', 'Nêu quan điểm đồng tình hoặc phản đối lịch sự.', 'message', 7, 1),
(28, 3, 'Problem Solving', 'Giải quyết vấn đề', 'Đề xuất giải pháp và xử lý sự cố phát sinh.', 'wrench', 8, 1),
(29, 3, 'Work Communication', 'Giao tiếp công việc', 'Viết email, báo cáo tiến độ và họp nhóm.', 'mail', 9, 1),
(30, 3, 'News and Media', 'Tin tức và truyền thông', 'Tóm tắt tin tức và đánh giá độ tin cậy thông tin.', 'newspaper', 10, 1),
-- B2 (31..40)
(31, 4, 'Business Communication', 'Giao tiếp kinh doanh', 'Trao đổi chuyên nghiệp với đối tác và khách hàng.', 'building', 1, 1),
(32, 4, 'Negotiation', 'Đàm phán', 'Thương lượng điều khoản, giá cả và đạt thỏa thuận.', 'handshake', 2, 1),
(33, 4, 'Presentation Skills', 'Kỹ năng thuyết trình', 'Mở đầu, dẫn dắt số liệu và kết luận ấn tượng.', 'presentation', 3, 1),
(34, 4, 'Professional Interviews', 'Phỏng vấn chuyên sâu', 'Trả lời tình huống theo phương pháp STAR.', 'briefcase', 4, 1),
(35, 4, 'Academic Discussion', 'Thảo luận học thuật', 'Phân tích luận điểm và dẫn chứng khách quan.', 'book', 5, 1),
(36, 4, 'Social Issues', 'Vấn đề xã hội', 'Thảo luận đa chiều về đô thị hóa, giáo dục và việc làm.', 'globe', 6, 1),
(37, 4, 'Critical Thinking', 'Tư duy phản biện', 'Đặt câu hỏi phản biện và nhận diện lập luận.', 'brain', 7, 1),
(38, 4, 'Advanced Travel Communication', 'Giao tiếp du lịch nâng cao', 'Xử lý sự cố mất hành lý, đổi chuyến và khiếu nại.', 'plane', 8, 1),
(39, 4, 'Leadership', 'Kỹ năng lãnh đạo', 'Truyền cảm hứng, phân công và phản hồi xây dựng.', 'crown', 9, 1),
(40, 4, 'Complex Conversations', 'Hội thoại phức tạp', 'Xử lý bất đồng quan điểm và ngôn ngữ ẩn ý.', 'chat', 10, 1)
ON DUPLICATE KEY UPDATE title=VALUES(title), title_vi=VALUES(title_vi), is_published=VALUES(is_published);

-- 5. Lessons (40+ lessons across topics so every topic is runnable)
INSERT INTO lessons (id, topic_id, title, description, order_index, estimated_minutes, xp_reward, is_published) VALUES
(1, 1, 'Chào hỏi cơ bản mỗi ngày', 'Làm quen với Hello, Good morning, How are you và cách đáp lại tự nhiên.', 1, 10, 20, 1),
(2, 1, 'Tạm biệt & Hẹn gặp lại', 'Sử dụng Goodbye, See you later, Take care trong giao tiếp thực tế.', 2, 10, 20, 1),
(3, 2, 'Nói tên, tuổi và quê quán', 'Cấu trúc I am..., I come from..., Nice to meet you.', 1, 12, 20, 1),
(4, 3, 'Giới thiệu các thành viên gia đình', 'Từ vựng bố mẹ, anh chị em và nói về gia đình mình.', 1, 12, 20, 1),
(5, 4, 'Đếm số & Hỏi giờ chính xác', 'Cách hỏi What time is it và đọc số đếm cơ bản.', 1, 12, 20, 1),
(6, 5, 'Gọi món ăn & thức uống', 'Mẫu câu lịch sự I would like... tại quán ăn.', 1, 15, 20, 1),
(7, 6, 'Hỏi giá và mua sắm', 'How much is it? và giao tiếp thanh toán.', 1, 15, 20, 1),
(8, 7, 'Thói quen buổi sáng và buổi tối', 'Diễn đạt hoạt động hằng ngày bằng thì hiện tại đơn.', 1, 15, 20, 1),
(9, 8, 'Hỏi đường đến địa điểm gần nhất', 'Turn left, turn right, go straight ahead.', 1, 15, 20, 1),
(10, 9, 'Giao tiếp trong lớp học', 'Hỏi giáo viên và mượn đồ dùng học tập.', 1, 12, 20, 1),
(11, 10, 'Chia sẻ sở thích cá nhân', 'I enjoy reading, listening to music, playing sports.', 1, 12, 20, 1),
-- A2 lessons
(12, 11, 'Làm thủ tục sân bay', 'Check-in, boarding pass và hỏi cổng khởi hành.', 1, 15, 25, 1),
(13, 12, 'Nhận phòng khách sạn', 'Check-in khách sạn và hỏi mật khẩu Wi-Fi, bữa sáng.', 1, 15, 25, 1),
(14, 13, 'Đặt bàn và gọi món tại nhà hàng', 'Yêu cầu thực đơn, món đặc biệt và thanh toán hóa đơn.', 1, 15, 25, 1),
(15, 14, 'Nói về triệu chứng sức khỏe', 'Đau đầu, sốt, cảm cúm và lời khuyên nghỉ ngơi.', 1, 15, 25, 1),
(16, 15, 'Di chuyển bằng phương tiện công cộng', 'Mua vé tàu, hỏi trạm dừng và bắt taxi.', 1, 15, 25, 1),
(17, 16, 'Trò chuyện về thời tiết', 'Nắng, mưa, dự báo cuối tuần và trang phục.', 1, 12, 25, 1),
(18, 17, 'Trao đổi công việc hằng ngày', 'Lịch họp, hạn chót và phối hợp với đồng nghiệp.', 1, 15, 25, 1),
(19, 18, 'Hẹn lịch gặp mặt bạn bè', 'Đề xuất thời gian, đồng ý hoặc dời lịch.', 1, 15, 25, 1),
(20, 19, 'Đổi trả hàng & So sánh sản phẩm', 'Kiểm tra bảo hành, size và yêu cầu đổi hàng.', 1, 15, 25, 1),
(21, 20, 'Khen ngợi và giữ cuộc trò chuyện', 'Small talk tự nhiên trong buổi gặp mặt.', 1, 15, 25, 1),
-- B1 lessons
(22, 21, 'Giới thiệu kinh nghiệm khi phỏng vấn', 'Trả lời Tell me about yourself và điểm mạnh bản thân.', 1, 18, 30, 1),
(23, 22, 'Thảo luận phương pháp học hiệu quả', 'So sánh tự học và học nhóm.', 1, 18, 30, 1),
(24, 23, 'Công nghệ và trí tuệ nhân tạo', 'Ảnh hưởng của AI đến học tập và công việc.', 1, 18, 30, 1),
(25, 24, 'Bảo vệ môi trường sống xanh', 'Thói quen giảm nhựa và tiết kiệm năng lượng.', 1, 18, 30, 1),
(26, 25, 'Lắng nghe và chia sẻ trong mối quan hệ', 'Giải quyết hiểu lầm bằng giao tiếp tích cực.', 1, 18, 30, 1),
(27, 26, 'Kể lại chuyến đi đáng nhớ', 'Dùng thì quá khứ để mô tả trải nghiệm du lịch.', 1, 18, 30, 1),
(28, 27, 'Bày tỏ quan điểm lịch sự', 'In my opinion, I partially agree, However...', 1, 18, 30, 1),
(29, 28, 'Phân tích và giải quyết sự cố', 'Tìm nguyên nhân và đề xuất phương án khắc phục.', 1, 18, 30, 1),
(30, 29, 'Họp nhóm và báo cáo tiến độ', 'Cập nhật trạng thái công việc rõ ràng, súc tích.', 1, 18, 30, 1),
(31, 30, 'Tóm tắt tin tức thời sự', 'Nêu ý chính bài báo và phân biệt sự thật/ý kiến.', 1, 18, 30, 1),
-- B2 lessons
(32, 31, 'Giao tiếp chuyên nghiệp với đối tác', 'Trao đổi hợp tác và tạo dựng uy tín.', 1, 20, 35, 1),
(33, 32, 'Kỹ năng đàm phán win-win', 'Đưa ra đề nghị, nhượng bộ có điều kiện và chốt thỏa thuận.', 1, 20, 35, 1),
(34, 33, 'Thuyết trình dữ liệu thuyết phục', 'Dẫn dắt biểu đồ và xử lý câu hỏi Q&A.', 1, 20, 35, 1),
(35, 34, 'Phỏng vấn hành vi theo mô hình STAR', 'Trình bày Situation, Task, Action, Result.', 1, 20, 35, 1),
(36, 35, 'Tranh luận học thuật khách quan', 'Phân tích ưu nhược điểm bằng lập luận chặt chẽ.', 1, 20, 35, 1),
(37, 36, 'Thảo luận vấn đề xã hội hiện đại', 'Chuyển đổi số, cân bằng công việc và cuộc sống.', 1, 20, 35, 1),
(38, 37, 'Tư duy phản biện trong giao tiếp', 'Đánh giá lập luận và đặt câu hỏi sắc bén.', 1, 20, 35, 1),
(39, 38, 'Xử lý sự cố du lịch quốc tế', 'Khiếu nại chuyến bay trễ và yêu cầu bồi thường.', 1, 20, 35, 1),
(40, 39, 'Giao tiếp lãnh đạo và phản hồi', 'Đưa ra nhận xét mang tính xây dựng cho đội ngũ.', 1, 20, 35, 1),
(41, 40, 'Hội thoại đa tầng và sắc thái ngôn ngữ', 'Hiểu ẩn ý và điều chỉnh văn phong linh hoạt.', 1, 20, 35, 1)
ON DUPLICATE KEY UPDATE title=VALUES(title), is_published=VALUES(is_published);

-- 6. Vocabularies (Rich vocabulary across A1-B2 with custom SVG images)
INSERT INTO vocabularies (id, topic_id, lesson_id, word, ipa, part_of_speech, meaning_vi, image_url, audio_url, collocations_json) VALUES
(1, 1, 1, 'Hello', '/həˈloʊ/', 'Interjection', 'Xin chào', '/assets/images/vocab/greeting.svg', NULL, '["say hello", "hello everyone", "hello there"]'),
(2, 1, 1, 'Good morning', '/ɡʊd ˈmɔːrnɪŋ/', 'Phrase', 'Chào buổi sáng', '/assets/images/vocab/sun.svg', NULL, '["good morning sir", "wish someone good morning"]'),
(3, 1, 2, 'Goodbye', '/ˌɡʊdˈbaɪ/', 'Interjection', 'Tạm biệt', '/assets/images/vocab/greeting.svg', NULL, '["say goodbye", "wave goodbye"]'),
(4, 1, 1, 'Thank you', '/ˈθæŋk juː/', 'Phrase', 'Cảm ơn bạn', '/assets/images/vocab/heart.svg', NULL, '["thank you very much", "say thank you"]'),
(5, 1, 1, 'Sorry', '/ˈsɒri/', 'Adjective', 'Xin lỗi', '/assets/images/vocab/chat.svg', NULL, '["feel sorry", "sorry about that", "I am sorry"]'),
(6, 1, 1, 'Welcome', '/ˈwelkəm/', 'Interjection', 'Chào mừng / Không có gì', '/assets/images/vocab/greeting.svg', NULL, '["warm welcome", "you are welcome"]'),
(7, 2, 3, 'Name', '/neɪm/', 'Noun', 'Tên gọi', '/assets/images/vocab/user.svg', NULL, '["first name", "full name", "my name is"]'),
(8, 2, 3, 'Student', '/ˈstjuːdnt/', 'Noun', 'Học sinh / Sinh viên', '/assets/images/vocab/book.svg', NULL, '["university student", "exchange student"]'),
(9, 3, 4, 'Family', '/ˈfæməli/', 'Noun', 'Gia đình', '/assets/images/vocab/home.svg', NULL, '["family member", "close family", "family dinner"]'),
(10, 4, 5, 'Schedule', '/ˈskedʒuːl/', 'Noun', 'Lịch trình', '/assets/images/vocab/clock.svg', NULL, '["on schedule", "busy schedule", "daily schedule"]'),
(11, 5, 6, 'Breakfast', '/ˈbrekfəst/', 'Noun', 'Bữa sáng', '/assets/images/vocab/food.svg', NULL, '["have breakfast", "healthy breakfast"]'),
(12, 6, 7, 'Receipt', '/rɪˈsiːt/', 'Noun', 'Hóa đơn biên nhận', '/assets/images/vocab/bag.svg', NULL, '["keep the receipt", "ask for a receipt"]'),
(13, 8, 9, 'Direction', '/dəˈrekʃn/', 'Noun', 'Phương hướng / Chỉ đường', '/assets/images/vocab/map.svg', NULL, '["ask for directions", "in this direction"]'),
(14, 11, 12, 'Passport', '/ˈpæspɔːrt/', 'Noun', 'Hộ chiếu', '/assets/images/vocab/plane.svg', NULL, '["check passport", "valid passport", "passport control"]'),
(15, 12, 13, 'Reservation', '/ˌrezərˈveɪʃn/', 'Noun', 'Sự đặt trước', '/assets/images/vocab/building.svg', NULL, '["make a reservation", "confirm a reservation"]'),
(16, 13, 14, 'Recommend', '/ˌrekəˈmend/', 'Verb', 'Gợi ý / Đề xuất', '/assets/images/vocab/food.svg', NULL, '["highly recommend", "recommend a dish"]'),
(17, 21, 22, 'Experience', '/ɪkˈspɪriəns/', 'Noun', 'Kinh nghiệm', '/assets/images/vocab/briefcase.svg', NULL, '["work experience", "gain experience", "hands-on experience"]'),
(18, 23, 24, 'Innovation', '/ˌɪnəˈveɪʃn/', 'Noun', 'Sự đổi mới / Sáng tạo', '/assets/images/vocab/cpu.svg', NULL, '["technological innovation", "drive innovation"]'),
(19, 31, 32, 'Collaborate', '/kəˈlæbəreɪt/', 'Verb', 'Hợp tác', '/assets/images/vocab/briefcase.svg', NULL, '["collaborate closely", "collaborate with partners"]'),
(20, 32, 33, 'Negotiation', '/nɪˌɡoʊʃiˈeɪʃn/', 'Noun', 'Sự đàm phán', '/assets/images/vocab/briefcase.svg', NULL, '["salary negotiation", "enter negotiations"]')
ON DUPLICATE KEY UPDATE meaning_vi=VALUES(meaning_vi), ipa=VALUES(ipa), image_url=VALUES(image_url);

-- 7. Vocabulary Examples
INSERT INTO vocabulary_examples (id, vocabulary_id, sentence_en, sentence_vi) VALUES
(1, 1, 'Hello, how are you today?', 'Xin chào, hôm nay bạn thế nào?'),
(2, 1, 'Hello, nice to meet you!', 'Xin chào, rất vui được gặp bạn!'),
(3, 2, 'Good morning! Did you sleep well?', 'Chào buổi sáng! Bạn ngủ có ngon không?'),
(4, 3, 'Goodbye, see you tomorrow morning!', 'Tạm biệt, hẹn gặp bạn sáng mai!'),
(5, 4, 'Thank you for helping me with English.', 'Cảm ơn bạn đã giúp mình học tiếng Anh.'),
(6, 5, 'I am sorry, I arrived a little late.', 'Tôi xin lỗi, tôi đến hơi muộn một chút.'),
(7, 6, 'Welcome to our English learning community!', 'Chào mừng bạn đến với cộng đồng học tiếng Anh của chúng tôi!'),
(8, 7, 'My name is Linh and I am from Hanoi.', 'Tên tôi là Linh và tôi đến từ Hà Nội.'),
(9, 8, 'I am a first-year student at university.', 'Tôi là sinh viên năm nhất đại học.'),
(10, 9, 'My family usually has dinner together at 7 PM.', 'Gia đình tôi thường ăn tối cùng nhau lúc 7 giờ tối.'),
(11, 10, 'Let me check my schedule before we meet.', 'Để tôi kiểm tra lịch trình trước khi chúng ta gặp nhau.'),
(12, 11, 'I always eat a healthy breakfast before work.', 'Tôi luôn ăn bữa sáng lành mạnh trước khi đi làm.'),
(13, 12, 'Could I have the receipt, please?', 'Làm ơn cho tôi xin hóa đơn nhé?'),
(14, 13, 'Excuse me, could you give me directions to the station?', 'Xin lỗi, bạn có thể chỉ đường cho tôi tới nhà ga được không?'),
(15, 14, 'Please show your passport at the check-in counter.', 'Vui lòng xuất trình hộ chiếu tại quầy làm thủ tục.'),
(16, 15, 'I have a room reservation under the name Minh.', 'Tôi có đặt phòng trước dưới tên Minh.'),
(17, 16, 'What local dish would you recommend here?', 'Bạn gợi ý món đặc sản nào ở đây?'),
(18, 17, 'I have two years of experience in customer service.', 'Tôi có hai năm kinh nghiệm trong lĩnh vực chăm sóc khách hàng.'),
(19, 18, 'Artificial intelligence is driving rapid innovation.', 'Trí tuệ nhân tạo đang thúc đẩy sự đổi mới nhanh chóng.'),
(20, 19, 'Our teams collaborate closely to deliver great products.', 'Đội ngũ của chúng tôi hợp tác chặt chẽ để tạo ra sản phẩm tuyệt vời.'),
(21, 20, 'Successful negotiation creates value for both sides.', 'Đàm phán thành công tạo ra giá trị cho cả hai bên.')
ON DUPLICATE KEY UPDATE sentence_en=VALUES(sentence_en), sentence_vi=VALUES(sentence_vi);

-- 8. Lesson Questions across 4 skills (Listening 5 types, Speaking 5 types, Writing 5 types, Vocabulary)
INSERT INTO lesson_questions (id, lesson_id, skill_type, question_type, question_content, options_json, correct_answer, explanation, order_index) VALUES
-- Lesson 1 Listening (5 types)
(1, 1, 'LISTENING', 'dialogue_mcq', 'Nghe đoạn hội thoại: "A: Good morning, Sarah! How are you? B: Good morning, Tom! I am great, thanks." — Sarah cảm thấy thế nào?', '["Rất khỏe", "Đang mệt", "Đang vội", "Buồn ngủ"]', 'Rất khỏe', 'Sarah trả lời "I am great, thanks." nghĩa là rất ổn/khỏe.', 1),
(2, 1, 'LISTENING', 'fill_blank', 'Nghe câu: "Hello, ___ to meet you!" — Điền từ còn thiếu.', NULL, 'nice', 'Cụm giao tiếp quen thuộc khi gặp mặt lần đầu là "Nice to meet you!"', 2),
(3, 1, 'LISTENING', 'sentence_meaning', 'Nghe câu: "Thank you very much for your help." — Nghĩa đúng nhất là gì?', '["Cảm ơn rất nhiều vì sự giúp đỡ của bạn.", "Xin lỗi vì đã làm phiền bạn.", "Chào mừng bạn đến lớp học.", "Hẹn gặp lại bạn ngày mai."]', 'Cảm ơn rất nhiều vì sự giúp đỡ của bạn.', '"Thank you very much" = Cảm ơn rất nhiều.', 3),
(4, 1, 'LISTENING', 'dialogue_qa', 'Nghe hội thoại: "A: Excuse me, I am sorry I am late. B: No problem, you are welcome to sit here." — Người A nói gì đầu tiên?', '["Xin lỗi vì đến muộn", "Hỏi giờ hiện tại", "Giới thiệu tên", "Tạm biệt"]', 'Xin lỗi vì đến muộn', '"I am sorry I am late" nghĩa là tôi xin lỗi vì đến muộn.', 4),
(5, 1, 'LISTENING', 'passage_main_idea', 'Nghe đoạn ngắn: "Every morning at 8 AM, Anna greets her coworkers with a warm smile and says Good morning everyone." — Nội dung chính là gì?', '["Anna chào hỏi đồng nghiệp mỗi sáng", "Anna đi làm muộn mỗi ngày", "Anna ăn sáng tại văn phòng", "Anna tan làm lúc 8 giờ"]', 'Anna chào hỏi đồng nghiệp mỗi sáng', 'Đoạn văn nói về thói quen chào buổi sáng thân thiện của Anna.', 5),
-- Lesson 1 Speaking (5 types)
(6, 1, 'SPEAKING', 'read_word', 'Hello', NULL, 'Hello', 'Đọc to rõ từ "Hello" (/həˈloʊ/).', 1),
(7, 1, 'SPEAKING', 'read_sentence', 'Good morning, how are you today?', NULL, 'Good morning, how are you today?', 'Lên giọng nhẹ ở cuối câu hỏi "how are you today?".', 2),
(8, 1, 'SPEAKING', 'read_dialogue', 'Hello! Nice to meet you. My name is Anna.', NULL, 'Hello! Nice to meet you. My name is Anna.', 'Ngắt nghỉ tự nhiên sau dấu chấm câu.', 3),
(9, 1, 'SPEAKING', 'answer_question', 'How are you today? (Trả lời tự nhiên bằng tiếng Anh)', NULL, 'I am doing great today, thank you! How about you?', 'Bạn có thể trả lời tình trạng của mình và hỏi lại đối phương.', 4),
(10, 1, 'SPEAKING', 'roleplay', 'Tình huống: Bạn gặp một người bạn mới tại buổi giao lưu. Hãy chào hỏi và giới thiệu ngắn gọn.', NULL, 'Hello! Nice to meet you. Welcome to our group!', 'Dùng lời chào thân thiện kết hợp câu chào mừng.', 5),
-- Lesson 1 Writing (5 types)
(11, 1, 'WRITING', 'word_order', 'Sắp xếp thành câu hoàn chỉnh: [you / Nice / meet / to / !]', '["you", "Nice", "meet", "to", "!"]', 'Nice to meet you!', 'Cấu trúc chuẩn: Nice + to + V + O.', 1),
(12, 1, 'WRITING', 'fill_blank', 'Điền từ thích hợp: "Good _____, everyone! Have a great day ahead."', NULL, 'morning', 'Chúc mọi người một ngày tốt lành thường dùng với "Good morning".', 2),
(13, 1, 'WRITING', 'situational_sentence', 'Viết một câu tiếng Anh lịch sự để cảm ơn đồng nghiệp đã giúp bạn chuẩn bị tài liệu.', NULL, 'Thank you very much for helping me prepare the documents.', 'Dùng "Thank you for + V-ing".', 3),
(14, 1, 'WRITING', 'answer_question', 'Trả lời bằng tiếng Anh: "What do you say when you arrive late to a meeting?"', NULL, 'I am sorry I am late. Thank you for waiting.', 'Xin lỗi ngắn gọn và cảm ơn người đã chờ.', 4),
(15, 1, 'WRITING', 'short_paragraph', 'Viết một đoạn văn ngắn (2–3 câu) chào hỏi một người bạn quốc tế mới đến Việt Nam.', NULL, 'Hello! Welcome to Vietnam. I am very happy to meet you and hope you enjoy your stay here.', 'Kết hợp chào hỏi, chào mừng và lời chúc thân thiện.', 5),
-- Additional lessons questions (Lesson 2, 3, 12, 22, 32)
(16, 2, 'LISTENING', 'dialogue_mcq', 'Nghe: "It is 5 PM. Goodbye, see you tomorrow!" — Hai người hẹn khi nào gặp lại?', '["Ngày mai", "Tuần sau", "Cuối tuần", "Tối nay"]', 'Ngày mai', '"See you tomorrow" nghĩa là hẹn gặp lại vào ngày mai.', 1),
(17, 2, 'SPEAKING', 'read_sentence', 'Goodbye, take care and see you later!', NULL, 'Goodbye, take care and see you later!', 'Phát âm rõ "take care".', 1),
(18, 2, 'WRITING', 'situational_sentence', 'Viết câu tạm biệt lịch sự cuối buổi học với giáo viên.', NULL, 'Goodbye teacher, thank you for today''s lesson. See you next class!', 'Lời chào lịch sự kèm cảm ơn.', 1),
(19, 3, 'LISTENING', 'dialogue_mcq', 'Nghe: "Hi, my name is David and I am a software engineer from Canada." — David làm nghề gì?', '["Kỹ sư phần mềm", "Giáo viên", "Bác sĩ", "Sinh viên"]', 'Kỹ sư phần mềm', '"Software engineer" = Kỹ sư phần mềm.', 1),
(20, 3, 'SPEAKING', 'answer_question', 'Introduce your name and where you come from.', NULL, 'Hello, my name is Minh and I come from Vietnam.', 'Trả lời đầy đủ tên và quốc gia/thành phố.', 1),
(21, 3, 'WRITING', 'short_paragraph', 'Viết 3 câu giới thiệu tên, nghề nghiệp/việc học và sở thích của bạn.', NULL, 'Hello, my name is Lan. I am a university student in Hanoi. In my free time, I love reading books.', 'Sử dụng thì hiện tại đơn rõ ràng.', 1),
(22, 12, 'LISTENING', 'dialogue_mcq', 'Nghe: "Please have your passport and boarding pass ready at Gate 12." — Hành khách cần chuẩn bị gì?', '["Hộ chiếu và thẻ lên máy bay", "Hóa đơn khách sạn", "Bản đồ thành phố", "Vé xe buýt"]', 'Hộ chiếu và thẻ lên máy bay', '"Passport" là hộ chiếu, "boarding pass" là thẻ lên máy bay.', 1),
(23, 12, 'SPEAKING', 'roleplay', 'Tại quầy check-in sân bay, hãy hỏi nhân viên xem cổng lên máy bay ở đâu.', NULL, 'Excuse me, could you tell me where my boarding gate is?', 'Dùng "Could you tell me..." để hỏi lịch sự.', 1),
(24, 12, 'WRITING', 'situational_sentence', 'Viết câu hỏi nhân viên sân bay xem chuyến bay có đúng giờ không.', NULL, 'Excuse me, is flight VN123 on schedule today?', 'Dùng cụm "on schedule" hoặc "on time".', 1),
(25, 22, 'LISTENING', 'dialogue_mcq', 'Nghe: "I have three years of experience working in marketing teams." — Ứng viên có bao nhiêu năm kinh nghiệm?', '["3 năm", "1 năm", "5 năm", "2 năm"]', '3 năm', '"Three years of experience".', 1),
(26, 22, 'SPEAKING', 'answer_question', 'What is your greatest strength at work or school?', NULL, 'My greatest strength is my ability to collaborate well and solve problems calmly.', 'Nêu 1 điểm mạnh kèm ví dụ ngắn.', 1),
(27, 22, 'WRITING', 'short_paragraph', 'Viết đoạn giới thiệu ngắn (3–4 câu) trả lời câu hỏi phỏng vấn "Tell me about yourself".', NULL, 'I am a dedicated developer with two years of experience building web applications. I enjoy collaborating in agile teams and continuously learning new technologies.', 'Trình bày mạch lạc về nền tảng, kinh nghiệm và mục tiêu.', 1),
(28, 32, 'LISTENING', 'dialogue_mcq', 'Nghe: "We would love to collaborate closely on this long-term project." — Mục tiêu của đối tác là gì?', '["Hợp tác chặt chẽ dài hạn", "Hủy hợp đồng", "Trì hoãn dự án", "Thay đổi nhân sự"]', 'Hợp tác chặt chẽ dài hạn', '"Collaborate closely on this long-term project".', 1),
(29, 32, 'SPEAKING', 'roleplay', 'Mở đầu cuộc họp trực tuyến với đối tác nước ngoài một cách chuyên nghiệp.', NULL, 'Good morning everyone, thank you for joining today''s call. Let''s review our collaboration goals.', 'Chào hỏi, cảm ơn và nêu mục tiêu cuộc họp.', 1),
(30, 32, 'WRITING', 'short_paragraph', 'Viết một đoạn email ngắn đề xuất lịch họp đàm phán hợp tác tuần tới.', NULL, 'Dear Partner, thank you for your proposal. Would you be available next Tuesday at 10 AM to discuss the collaboration terms in detail?', 'Văn phong trang trọng, lịch sự và rõ khung giờ.', 1)
ON DUPLICATE KEY UPDATE question_content=VALUES(question_content);
