from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.user import User
from app.repositories.vocab_repo import VocabularyRepository
from app.schemas.learning import (
    FlashcardMarkRequest,
    VocabAnswerRequest,
    VocabAnswerResponse,
    VocabExampleOut,
    VocabularyOut,
)
from app.services.srs_service import SRSService

router = APIRouter(prefix="/api/flashcards", tags=["Flashcards"])


def _serialize_card(v, vp) -> VocabularyOut:
    return VocabularyOut(
        id=v.id,
        topic_id=v.topic_id,
        lesson_id=v.lesson_id,
        word=v.word,
        ipa=v.ipa,
        part_of_speech=v.part_of_speech,
        meaning_vi=v.meaning_vi,
        image_url=v.image_url,
        audio_url=v.audio_url or f"/api/vocabulary/{v.id}/audio",
        collocations_json=v.collocations_json,
        examples=[VocabExampleOut.model_validate(e) for e in v.examples],
        mastery_level=vp.mastery_level if vp else 0,
        is_known=vp.is_known if vp else False,
        wrong_count=vp.wrong_count if vp else 0,
        next_review_date=vp.next_review_date if vp else None,
    )


@router.get("", response_model=List[VocabularyOut])
async def get_flashcards(
    topic_id: Optional[int] = Query(default=None),
    limit: int = Query(default=20, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = VocabularyRepository(db)
    vocabs = await repo.list_vocabularies(topic_id=topic_id, limit=limit)
    vp_map = await repo.get_user_progress_map(current_user.id)
    return [_serialize_card(v, vp_map.get(v.id)) for v in vocabs]


@router.get("/review", response_model=List[VocabularyOut])
async def get_flashcards_for_review(
    limit: int = Query(default=20, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = VocabularyRepository(db)
    items = await repo.get_unknown_or_wrong_vocabs(current_user.id, limit=limit)
    return [_serialize_card(vp.vocabulary, vp) for vp in items if vp.vocabulary]


@router.post("/{vocab_id}/mark", response_model=VocabAnswerResponse)
async def mark_flashcard(
    vocab_id: int,
    payload: FlashcardMarkRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    resp = await SRSService(db).process_vocab_answer(
        current_user,
        vocab_id,
        VocabAnswerRequest(is_known=payload.known, mode="mark"),
    )
    await db.commit()
    return resp
