from typing import List, Optional

from pydantic import BaseModel, Field


class DictionaryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=150)
    direction: str = Field(default="auto", pattern=r"^(auto|en_to_vi|vi_to_en)$")


class DictionaryExample(BaseModel):
    english: str
    vietnamese: str


class DictionaryResponse(BaseModel):
    word: str
    translation: str
    pronunciation: str
    part_of_speech: str
    context: str
    tone: str
    synonyms: List[str] = []
    antonyms: List[str] = []
    examples: List[DictionaryExample] = []


class SpeakingEvaluateRequest(BaseModel):
    expected_text: str = Field(..., min_length=1, max_length=1000)
    recognized_text: str = Field(..., min_length=1, max_length=1000)
    lesson_id: Optional[int] = None
    question_id: Optional[int] = None
    audio_base64: Optional[str] = Field(None, max_length=3_000_000)
    audio_mime_type: Optional[str] = Field(None, pattern=r"^audio/(webm|wav|ogg|mp3|mpeg)$")


class SpeakingEvaluateResponse(BaseModel):
    attempt_id: int
    expected_text: str
    recognized_text: str
    match_percentage: float
    missing_words: List[str] = []
    extra_words: List[str] = []
    grammar_notes: List[str] = []
    natural_suggestions: List[str] = []
    clarity_note: Optional[str] = None
    feedback_vi: str
    score: float
    xp_awarded: int


class WritingEvaluateRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=1000)
    user_text: str = Field(..., min_length=2, max_length=3000)
    lesson_id: Optional[int] = None
    question_id: Optional[int] = None
    use_pro_model: bool = False


class WritingErrorItem(BaseModel):
    category: str
    original: str
    correction: str
    explanation_vi: str


class WritingEvaluateResponse(BaseModel):
    attempt_id: int
    score: float
    original_text: str
    corrected_text: str
    errors: List[WritingErrorItem] = []
    explanation_vi: str
    suggestions: List[str] = []
    xp_awarded: int


class ConversationMessage(BaseModel):
    role: str = Field(..., pattern=r"^(user|assistant)$")
    content: str = Field(..., min_length=1, max_length=1000)


class AIConversationRequest(BaseModel):
    scenario: str = Field(..., min_length=2, max_length=300)
    level: str = Field(default="A1", pattern=r"^(A1|A2|B1|B2)$")
    user_message: str = Field(..., min_length=1, max_length=1000)
    history: List[ConversationMessage] = []


class AIConversationResponse(BaseModel):
    reply_en: str
    translation_vi: str
    feedback_vi: str
    suggested_replies: List[str] = []
