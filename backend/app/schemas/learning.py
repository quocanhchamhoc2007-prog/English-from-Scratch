from datetime import date, datetime
from typing import Any, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class LevelOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    description: Optional[str] = None
    order_index: int
    required_prev_completion_pct: int
    is_unlocked: bool = True
    completion_pct: float = 0.0
    total_topics: int = 0
    completed_lessons: int = 0
    total_lessons: int = 0


class TopicOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    level_id: int
    level_code: str = ""
    title: str
    title_vi: str
    description: Optional[str] = None
    icon: str
    order_index: int
    is_published: bool
    is_unlocked: bool = True
    total_lessons: int = 0
    completed_lessons: int = 0
    completion_pct: float = 0.0


class LessonBriefOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    topic_id: int
    title: str
    description: Optional[str] = None
    order_index: int
    estimated_minutes: int
    xp_reward: int
    is_published: bool
    status: str = "NOT_STARTED"
    completion_percentage: int = 0
    is_unlocked: bool = True


class LessonQuestionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    lesson_id: int
    skill_type: str
    question_type: str
    question_content: str
    options_json: Optional[List[str]] = None
    audio_url: Optional[str] = None
    image_url: Optional[str] = None
    order_index: int
    # Note: correct_answer and explanation are intentionally omitted before submission for quiz/listening


class VocabExampleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sentence_en: str
    sentence_vi: str
    audio_url: Optional[str] = None


class VocabularyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    topic_id: int
    lesson_id: Optional[int] = None
    word: str
    ipa: str
    part_of_speech: str
    meaning_vi: str
    image_url: str
    audio_url: Optional[str] = None
    collocations_json: Optional[List[str]] = None
    examples: List[VocabExampleOut] = []
    mastery_level: int = 0
    is_known: bool = False
    wrong_count: int = 0
    next_review_date: Optional[date] = None


class LessonDetailOut(BaseModel):
    lesson: LessonBriefOut
    topic_title: str
    topic_title_vi: str
    level_code: str
    vocabularies: List[VocabularyOut]
    questions_by_skill: dict[str, List[LessonQuestionOut]]


class LessonCompleteRequest(BaseModel):
    study_minutes: int = Field(default=5, ge=1, le=180)
    completion_percentage: int = Field(default=100, ge=50, le=100)


class LessonCompleteResponse(BaseModel):
    lesson_id: int
    status: str
    xp_awarded: int
    total_xp: int
    current_streak: int
    newly_unlocked_achievements: List[str] = []
    next_level_unlocked: Optional[str] = None
    message: str


class ListenFillChallengeOut(BaseModel):
    """Challenge payload intentionally omits the answer `word` to prevent HTML inspection cheating."""

    vocabulary_id: int
    topic_id: int
    meaning_vi: str
    part_of_speech: str
    audio_url: Optional[str] = None
    masked_pattern: str
    slots: List[Optional[str]]
    length: int
    hint_indices: List[int]
    speech_text_token: str


class VocabAnswerRequest(BaseModel):
    user_input: Optional[str] = Field(None, max_length=120)
    is_known: Optional[bool] = None
    mode: str = Field(default="listen_fill", pattern=r"^(listen_fill|mark)$")


class VocabAnswerResponse(BaseModel):
    vocabulary_id: int
    is_correct: bool
    word: str
    ipa: str
    part_of_speech: str
    meaning_vi: str
    examples: List[VocabExampleOut] = []
    mastery_level: int
    next_review_date: date
    wrong_count: int
    xp_awarded: int
    message: str


class QuizAnswerItem(BaseModel):
    question_id: int
    answer: str = Field(..., max_length=500)


class QuizSubmitRequest(BaseModel):
    lesson_id: int
    quiz_type: str = Field(default="LISTENING", max_length=50)
    answers: List[QuizAnswerItem] = Field(..., min_length=1)


class QuizQuestionReview(BaseModel):
    question_id: int
    question_content: str
    user_answer: str
    correct_answer: str
    is_correct: bool
    explanation: Optional[str] = None


class QuizSubmitResponse(BaseModel):
    result_id: int
    score: float
    total_questions: int
    correct_answers: int
    xp_awarded: int
    reviews: List[QuizQuestionReview]
    newly_unlocked_achievements: List[str] = []


class DailyReviewAnswerItem(BaseModel):
    vocabulary_id: int
    user_input: Optional[str] = None
    is_known: Optional[bool] = None


class DailyReviewSubmitRequest(BaseModel):
    items: List[DailyReviewAnswerItem] = Field(..., min_length=1)


class DailyReviewSubmitResponse(BaseModel):
    total_reviewed: int
    correct_count: int
    xp_awarded: int
    results: List[VocabAnswerResponse]


class FlashcardMarkRequest(BaseModel):
    known: bool
