import random
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.core.exceptions import NotFoundError
from app.database.connection import get_db
from app.models.user import User
from app.repositories.vocab_repo import VocabularyRepository
from app.schemas.learning import (
    ListenFillChallengeOut,
    VocabAnswerRequest,
    VocabAnswerResponse,
    VocabExampleOut,
    VocabularyOut,
)
from app.services.srs_service import SRSService
from app.utils.audio import get_or_create_tts_wav

router = APIRouter(prefix="/api/vocabulary", tags=["Vocabulary & Listen-Fill"])


def _to_vocab_out(v, vp) -> VocabularyOut:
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
async def list_vocabularies(
    topic_id: Optional[int] = Query(default=None),
    lesson_id: Optional[int] = Query(default=None),
    search: Optional[str] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = VocabularyRepository(db)
    vocabs = await repo.list_vocabularies(
        topic_id=topic_id, lesson_id=lesson_id, search=search, limit=limit, offset=offset
    )
    vp_map = await repo.get_user_progress_map(current_user.id)
    return [_to_vocab_out(v, vp_map.get(v.id)) for v in vocabs]


@router.get("/review", response_model=List[VocabularyOut])
async def list_vocab_review(
    limit: int = Query(default=20, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = VocabularyRepository(db)
    items = await repo.get_unknown_or_wrong_vocabs(current_user.id, limit=limit)
    return [_to_vocab_out(vp.vocabulary, vp) for vp in items if vp.vocabulary]


@router.get("/listen-fill", response_model=ListenFillChallengeOut)
async def get_listen_fill_challenge(
    topic_id: Optional[int] = Query(default=None),
    vocab_id: Optional[int] = Query(default=None),
    exclude_ids: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = VocabularyRepository(db)
    if vocab_id is not None:
        vocab = await repo.get_vocabulary(vocab_id)
        if not vocab:
            raise NotFoundError("Không tìm thấy từ vựng.")
        return SRSService.build_listen_fill_challenge(vocab)

    vocabs = await repo.list_vocabularies(topic_id=topic_id, limit=100)
    if not vocabs:
        raise NotFoundError("Chưa có từ vựng nào cho chủ đề này.")

    excluded = set()
    if exclude_ids:
        for part in exclude_ids.split(","):
            if part.strip().isdigit():
                excluded.add(int(part.strip()))
    candidates = [v for v in vocabs if v.id not in excluded] or vocabs
    chosen = random.SystemRandom().choice(candidates)
    return SRSService.build_listen_fill_challenge(chosen)


@router.get("/{vocab_id}/audio")
async def get_vocabulary_audio(
    vocab_id: int,
    db: AsyncSession = Depends(get_db),
):
    vocab = await VocabularyRepository(db).get_vocabulary(vocab_id)
    if not vocab:
        raise NotFoundError("Không tìm thấy từ vựng.")
    wav_path = await get_or_create_tts_wav(vocab.word, prefix=f"v{vocab.id}")
    return FileResponse(path=str(wav_path), media_type="audio/wav", filename=f"vocab_{vocab.id}.wav")


@router.get("/{vocab_id}", response_model=VocabularyOut)
async def get_vocabulary_detail(
    vocab_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = VocabularyRepository(db)
    vocab = await repo.get_vocabulary(vocab_id)
    if not vocab:
        raise NotFoundError("Không tìm thấy từ vựng.")
    vp = await repo.get_user_progress(current_user.id, vocab.id)
    return _to_vocab_out(vocab, vp)


@router.post("/{vocab_id}/answer", response_model=VocabAnswerResponse)
async def submit_vocabulary_answer(
    vocab_id: int,
    payload: VocabAnswerRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    resp = await SRSService(db).process_vocab_answer(current_user, vocab_id, payload)
    await db.commit()
    return resp
