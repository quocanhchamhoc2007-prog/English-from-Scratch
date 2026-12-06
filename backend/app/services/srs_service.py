import hashlib
import random
from datetime import timedelta
from typing import List, Tuple

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import SRS_INTERVAL_DAYS, XP_REWARDS
from app.core.exceptions import NotFoundError, ValidationAppError
from app.models.user import User
from app.models.vocabulary import UserVocabProgress, Vocabulary
from app.repositories.vocab_repo import VocabularyRepository
from app.schemas.learning import (
    ListenFillChallengeOut,
    VocabAnswerRequest,
    VocabAnswerResponse,
    VocabExampleOut,
)
from app.services.gamification_service import GamificationService
from app.utils.sanitizer import normalize_answer
from app.utils.timezone import today_vn, utc_now_naive


class SRSService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = VocabularyRepository(db)
        self.gamification = GamificationService(db)

    @staticmethod
    def build_listen_fill_challenge(vocab: Vocabulary) -> ListenFillChallengeOut:
        word = vocab.word.strip()
        letter_indices = [i for i, ch in enumerate(word) if ch.isalpha()]
        if not letter_indices:
            hint_indices: List[int] = []
        else:
            hint_count = 1 if len(letter_indices) <= 4 else 2
            rng = random.SystemRandom()
            hint_indices = sorted(rng.sample(letter_indices, k=min(hint_count, len(letter_indices))))

        slots: List[str | None] = []
        pattern_chars: List[str] = []
        for idx, ch in enumerate(word):
            if ch in (" ", "-"):
                slots.append(ch)
                pattern_chars.append("/" if ch == " " else "-")
            elif idx in hint_indices:
                slots.append(ch.upper())
                pattern_chars.append(ch.upper())
            else:
                slots.append(None)
                pattern_chars.append("_")

        token = hashlib.sha256(f"{vocab.id}:{word}".encode("utf-8")).hexdigest()[:16]
        return ListenFillChallengeOut(
            vocabulary_id=vocab.id,
            topic_id=vocab.topic_id,
            meaning_vi=vocab.meaning_vi,
            part_of_speech=vocab.part_of_speech,
            audio_url=vocab.audio_url or f"/api/vocabulary/{vocab.id}/audio",
            masked_pattern=" ".join(pattern_chars),
            slots=slots,
            length=len(word),
            hint_indices=hint_indices,
            speech_text_token=token,
        )

    async def process_vocab_answer(
        self,
        user: User,
        vocab_id: int,
        payload: VocabAnswerRequest,
    ) -> VocabAnswerResponse:
        vocab = await self.repo.get_vocabulary(vocab_id)
        if not vocab:
            raise NotFoundError("Không tìm thấy từ vựng.")

        today = today_vn()
        progress = await self.repo.get_user_progress(user.id, vocab.id)
        if progress is None:
            progress = UserVocabProgress(
                user_id=user.id,
                vocabulary_id=vocab.id,
                mastery_level=0,
                wrong_count=0,
                correct_count=0,
                is_known=False,
                next_review_date=today,
                last_reviewed_at=utc_now_naive(),
            )
            self.db.add(progress)

        if payload.mode == "listen_fill":
            if payload.user_input is None or not payload.user_input.strip():
                raise ValidationAppError("Vui lòng nhập đáp án của bạn.")
            cleaned_input = payload.user_input.strip()
            # Reject invalid characters (allow letters, spaces, hyphens, apostrophes)
            if not all(ch.isalpha() or ch in (" ", "-", "'") for ch in cleaned_input):
                raise ValidationAppError("Đáp án chỉ được chứa chữ cái, dấu cách hoặc dấu gạch nối.")
            is_correct = normalize_answer(cleaned_input) == normalize_answer(vocab.word)
        else:
            if payload.is_known is None:
                raise ValidationAppError("Vui lòng chọn trạng thái đã thuộc hoặc chưa thuộc.")
            is_correct = bool(payload.is_known)

        xp_awarded = 0
        if is_correct:
            progress.mastery_level = min(5, progress.mastery_level + 1)
            progress.correct_count += 1
            progress.is_known = True
            interval = SRS_INTERVAL_DAYS.get(progress.mastery_level, 30)
            progress.next_review_date = today + timedelta(days=interval)
            xp_awarded = await self.gamification.award_xp(
                user, XP_REWARDS["VOCAB_CORRECT"], study_minutes=1
            )
            message = "Chính xác! Từ vựng đã được nâng cấp trong lịch ôn tập."
        else:
            progress.mastery_level = max(0, progress.mastery_level - 1)
            progress.wrong_count += 1
            progress.is_known = False
            progress.next_review_date = today + timedelta(days=SRS_INTERVAL_DAYS[0])
            self.gamification.update_streak_on_study(user, today)
            message = "Chưa chính xác. Từ này đã được đưa vào danh sách ôn tập."

        progress.last_reviewed_at = utc_now_naive()
        await self.db.flush()
        await self.gamification.check_and_unlock_achievements(user)

        return VocabAnswerResponse(
            vocabulary_id=vocab.id,
            is_correct=is_correct,
            word=vocab.word,
            ipa=vocab.ipa,
            part_of_speech=vocab.part_of_speech,
            meaning_vi=vocab.meaning_vi,
            examples=[VocabExampleOut.model_validate(ex) for ex in vocab.examples],
            mastery_level=progress.mastery_level,
            next_review_date=progress.next_review_date,
            wrong_count=progress.wrong_count,
            xp_awarded=xp_awarded,
            message=message,
        )
