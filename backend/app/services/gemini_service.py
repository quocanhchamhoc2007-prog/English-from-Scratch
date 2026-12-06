import asyncio
import base64
import json
import logging
import time
from typing import Any, Dict, Type, TypeVar

from google import genai
from google.genai import types
from pydantic import BaseModel, ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import AIServiceError
from app.models.ai_log import AIUsageLog
from app.models.user import User
from app.schemas.ai import (
    AIConversationRequest,
    AIConversationResponse,
    DictionaryRequest,
    DictionaryResponse,
    SpeakingEvaluateRequest,
    WritingEvaluateRequest,
)

logger = logging.getLogger("english_platform.ai")
T = TypeVar("T", bound=BaseModel)


class SpeakingLLMResult(BaseModel):
    match_percentage: float
    missing_words: list[str] = []
    extra_words: list[str] = []
    grammar_notes: list[str] = []
    natural_suggestions: list[str] = []
    clarity_note: str | None = None
    feedback_vi: str
    score: float


class WritingLLMResult(BaseModel):
    score: float
    corrected_text: str
    errors: list[dict[str, str]] = []
    explanation_vi: str
    suggestions: list[str] = []


class GeminiService:
    """Server-side Google Gemini integration using google-genai SDK."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.settings = get_settings()

    def _get_client(self) -> genai.Client:
        api_key = (self.settings.GEMINI_API_KEY or "").strip()
        if not api_key or api_key == "your_gemini_api_key_here":
            raise AIServiceError(
                "Chưa cấu hình GEMINI_API_KEY trên máy chủ. Vui lòng thiết lập biến môi trường GEMINI_API_KEY.",
                status_code=503,
            )
        return genai.Client(api_key=api_key)

    async def _log_usage(
        self,
        user_id: int | None,
        feature_type: str,
        model_name: str,
        status: str,
        latency_ms: int,
        error_message: str | None = None,
    ) -> None:
        try:
            self.db.add(
                AIUsageLog(
                    user_id=user_id,
                    feature_type=feature_type,
                    model_name=model_name,
                    status=status,
                    latency_ms=latency_ms,
                    error_message=(error_message or "")[:250] or None,
                )
            )
            await self.db.flush()
        except Exception as exc:
            logger.warning("Failed to record AI usage log: %s", exc)

    async def _generate_structured(
        self,
        user: User,
        feature_type: str,
        contents: Any,
        schema_cls: Type[T],
        use_pro: bool = False,
    ) -> T:
        model_name = self.settings.GEMINI_PRO_MODEL if use_pro else self.settings.GEMINI_DEFAULT_MODEL
        client = self._get_client()
        start = time.perf_counter()

        def _call_sync():
            return client.models.generate_content(
                model=model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.3,
                ),
            )

        try:
            response = await asyncio.wait_for(
                asyncio.to_thread(_call_sync),
                timeout=float(self.settings.GEMINI_TIMEOUT_SECONDS),
            )
        except asyncio.TimeoutError as exc:
            latency = int((time.perf_counter() - start) * 1000)
            await self._log_usage(user.id, feature_type, model_name, "TIMEOUT", latency, "Timeout")
            await self.db.commit()
            raise AIServiceError("Yêu cầu AI quá thời gian phản hồi. Vui lòng thử lại.", status_code=504) from exc
        except AIServiceError:
            raise
        except Exception as exc:
            latency = int((time.perf_counter() - start) * 1000)
            err_str = str(exc)
            await self._log_usage(user.id, feature_type, model_name, "ERROR", latency, err_str)
            await self.db.commit()
            lowered = err_str.lower()
            if "quota" in lowered or "429" in lowered or "resource_exhausted" in lowered:
                raise AIServiceError("AI đang hết hạn mức gọi tạm thời (quota). Vui lòng thử lại sau.", status_code=429) from exc
            if "api key" in lowered or "401" in lowered or "403" in lowered or "invalid" in lowered:
                raise AIServiceError("GEMINI_API_KEY không hợp lệ hoặc bị từ chối quyền.", status_code=503) from exc
            raise AIServiceError("Không thể kết nối dịch vụ Gemini AI lúc này.", status_code=503) from exc

        latency = int((time.perf_counter() - start) * 1000)
        raw_text = (getattr(response, "text", None) or "").strip()
        if raw_text.startswith("```"):
            raw_text = raw_text.strip("`").removeprefix("json").strip()

        try:
            parsed_json = json.loads(raw_text)
            validated = schema_cls.model_validate(parsed_json)
        except (json.JSONDecodeError, ValidationError) as exc:
            await self._log_usage(user.id, feature_type, model_name, "INVALID_JSON", latency, str(exc))
            await self.db.commit()
            raise AIServiceError("AI trả về dữ liệu không đúng cấu trúc chuẩn. Vui lòng thử lại.", status_code=502) from exc

        await self._log_usage(user.id, feature_type, model_name, "SUCCESS", latency)
        return validated

    async def dictionary_lookup(self, user: User, payload: DictionaryRequest) -> DictionaryResponse:
        prompt = f"""
You are a bilingual English-Vietnamese communication dictionary for Vietnamese learners.
Analyze the query: "{payload.query}" (direction: {payload.direction}).
If Vietnamese, translate to the most natural English word/phrase first and treat "word" as the English term and "translation" as Vietnamese.
Return ONLY valid JSON matching this exact schema:
{{
  "word": "string (English word or phrase)",
  "translation": "string (Vietnamese meaning)",
  "pronunciation": "string (IPA e.g. /həˈloʊ/)",
  "part_of_speech": "string (Noun/Verb/Adjective/Phrase/Interjection/...)",
  "context": "string (Ngữ cảnh sử dụng bằng tiếng Việt)",
  "tone": "string (Friendly / Formal / Informal / Neutral)",
  "synonyms": ["string"],
  "antonyms": ["string"],
  "examples": [
    {{"english": "string", "vietnamese": "string"}},
    {{"english": "string", "vietnamese": "string"}}
  ]
}}
"""
        result = await self._generate_structured(
            user=user,
            feature_type="DICTIONARY",
            contents=prompt,
            schema_cls=DictionaryResponse,
        )
        await self.db.commit()
        return result

    async def evaluate_speaking(
        self, user: User, payload: SpeakingEvaluateRequest
    ) -> SpeakingLLMResult:
        has_audio = bool(payload.audio_base64 and payload.audio_mime_type)
        audio_instruction = (
            "Audio recording is attached: also provide a brief clarity_note based on audio clarity."
            if has_audio
            else "No raw audio stream was provided (Speech-to-Text transcript only). "
            "Set clarity_note to null and DO NOT claim phoneme-level acoustic grading."
        )
        prompt = f"""
You are an encouraging English speaking tutor for Vietnamese beginners/intermediate learners.
Expected sentence/prompt: "{payload.expected_text}"
Learner recognized transcript: "{payload.recognized_text}"
{audio_instruction}
Compare expected vs recognized text, identify missing words, extra words, grammar issues, and suggest more natural expressions.
Write feedback_vi in clear, supportive Vietnamese.
Return ONLY valid JSON matching:
{{
  "match_percentage": number (0 to 100),
  "missing_words": ["string"],
  "extra_words": ["string"],
  "grammar_notes": ["string"],
  "natural_suggestions": ["string"],
  "clarity_note": string or null,
  "feedback_vi": "string",
  "score": number (0 to 100)
}}
"""
        contents: Any = prompt
        if has_audio and payload.audio_base64 and payload.audio_mime_type:
            try:
                audio_bytes = base64.b64decode(payload.audio_base64)
                contents = [
                    prompt,
                    types.Part.from_bytes(data=audio_bytes, mime_type=payload.audio_mime_type),
                ]
            except Exception:
                contents = prompt

        return await self._generate_structured(
            user=user,
            feature_type="SPEAKING_EVAL",
            contents=contents,
            schema_cls=SpeakingLLMResult,
        )

    async def evaluate_writing(
        self, user: User, payload: WritingEvaluateRequest
    ) -> WritingLLMResult:
        prompt = f"""
You are an English writing coach for Vietnamese learners.
Task prompt: "{payload.prompt}"
Learner answer: "{payload.user_text}"

Evaluate across Grammar, Vocabulary, Sentence Structure, Context Relevance, Spelling, and Natural Expression.
Explain mistakes clearly in Vietnamese so a beginner understands why and how to fix them.
Return ONLY valid JSON matching:
{{
  "score": number (0 to 100),
  "corrected_text": "string",
  "errors": [
    {{
      "category": "Grammar|Vocabulary|Spelling|Structure|Context",
      "original": "string",
      "correction": "string",
      "explanation_vi": "string"
    }}
  ],
  "explanation_vi": "string (overall Vietnamese explanation)",
  "suggestions": ["string (actionable tips in Vietnamese)"]
}}
"""
        return await self._generate_structured(
            user=user,
            feature_type="WRITING_EVAL",
            contents=prompt,
            schema_cls=WritingLLMResult,
            use_pro=payload.use_pro_model,
        )

    async def conversation_turn(
        self, user: User, payload: AIConversationRequest
    ) -> AIConversationResponse:
        history_text = "\n".join(
            f"{m.role.upper()}: {m.content}" for m in payload.history[-6:]
        )
        prompt = f"""
You are a friendly English conversation partner for a CEFR {payload.level} learner.
Scenario: {payload.scenario}
Conversation so far:
{history_text}
USER: {payload.user_message}

Respond naturally in English at {payload.level} level, translate your reply to Vietnamese, give brief constructive Vietnamese feedback on the user's message, and suggest 2-3 natural replies the user can say next.
Return ONLY valid JSON matching:
{{
  "reply_en": "string",
  "translation_vi": "string",
  "feedback_vi": "string",
  "suggested_replies": ["string", "string"]
}}
"""
        result = await self._generate_structured(
            user=user,
            feature_type="CONVERSATION",
            contents=prompt,
            schema_cls=AIConversationResponse,
        )
        await self.db.commit()
        return result
