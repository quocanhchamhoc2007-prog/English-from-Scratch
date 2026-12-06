"""Centralized gamification, SRS, and learning constants."""

XP_REWARDS = {
    "LESSON_COMPLETE_DEFAULT": 20,
    "DAILY_REVIEW_COMPLETE": 10,
    "SPEED_MATCH_MAX": 15,
    "DAILY_GOAL_COMPLETE": 10,
    "VOCAB_CORRECT": 2,
    "SPEAKING_PRACTICE": 5,
    "WRITING_PRACTICE": 5,
}

# Spaced Repetition intervals in days indexed by mastery_level (0..5)
SRS_INTERVAL_DAYS = {
    0: 1,
    1: 2,
    2: 4,
    3: 7,
    4: 14,
    5: 30,
}

ACHIEVEMENT_DEFINITIONS = {
    "FIRST_LESSON": {
        "title": "First Lesson",
        "description": "Hoàn thành bài học đầu tiên trên hành trình chinh phục tiếng Anh.",
    },
    "FIRST_100_XP": {
        "title": "First 100 XP",
        "description": "Tích lũy thành công 100 điểm kinh nghiệm XP.",
    },
    "STREAK_3": {
        "title": "3 Days Streak",
        "description": "Duy trì chuỗi học tập 3 ngày liên tiếp.",
    },
    "STREAK_7": {
        "title": "7 Days Streak",
        "description": "Duy trì chuỗi học tập 7 ngày liên tiếp.",
    },
    "STREAK_30": {
        "title": "30 Days Streak",
        "description": "Kỷ luật thép với chuỗi học tập 30 ngày liên tiếp.",
    },
    "VOCAB_MASTER": {
        "title": "Vocabulary Master",
        "description": "Thành thạo ít nhất 15 từ vựng (hoặc đánh dấu đã thuộc).",
    },
    "LISTENING_BEGINNER": {
        "title": "Listening Beginner",
        "description": "Hoàn thành bài kiểm tra Listening đầu tiên đạt từ 60% trở lên.",
    },
    "SPEAKING_STAR": {
        "title": "Speaking Star",
        "description": "Hoàn thành bài luyện nói với điểm đánh giá từ 75 trở lên.",
    },
    "WRITING_EXPERT": {
        "title": "Writing Expert",
        "description": "Hoàn thành bài luyện viết với điểm đánh giá từ 80 trở lên.",
    },
}

MASCOT_STATES = (
    "normal",
    "happy",
    "clap",
    "encourage",
    "streak_warning",
    "crown",
)
