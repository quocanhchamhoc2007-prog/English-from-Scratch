from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_admin
from app.core.exceptions import ConflictError, NotFoundError
from app.database.connection import get_db
from app.models.community import ForumComment, ForumPost, ForumReport
from app.models.gamification import DailyActivity
from app.models.learning import Lesson, LessonProgress, LessonQuestion, Level, Topic
from app.models.user import User
from app.models.vocabulary import Vocabulary, VocabularyExample
from app.schemas.admin import (
    AdminLessonCreateRequest,
    AdminLessonUpdateRequest,
    AdminLevelCreateRequest,
    AdminLevelUpdateRequest,
    AdminPostModerationRequest,
    AdminQuestionCreateRequest,
    AdminQuestionUpdateRequest,
    AdminReportResolveRequest,
    AdminTopicCreateRequest,
    AdminTopicUpdateRequest,
    AdminUserUpdateRequest,
    AdminVocabCreateRequest,
    AdminVocabUpdateRequest,
)
from app.utils.timezone import today_vn, utc_now_naive

router = APIRouter(
    prefix="/api/admin",
    tags=["Admin"],
    dependencies=[Depends(get_current_admin)],
)


@router.get("/dashboard")
async def admin_dashboard(db: AsyncSession = Depends(get_db)):
    today = today_vn()
    total_users = int((await db.execute(select(func.count(User.id)))).scalar_one() or 0)
    active_users_today = int(
        (
            await db.execute(
                select(func.count(DailyActivity.id)).where(DailyActivity.activity_date == today)
            )
        ).scalar_one()
        or 0
    )
    total_lessons = int((await db.execute(select(func.count(Lesson.id)))).scalar_one() or 0)
    total_completions = int(
        (
            await db.execute(
                select(func.count(LessonProgress.id)).where(LessonProgress.status == "COMPLETED")
            )
        ).scalar_one()
        or 0
    )
    total_vocabs = int((await db.execute(select(func.count(Vocabulary.id)))).scalar_one() or 0)
    pending_reports = int(
        (
            await db.execute(
                select(func.count(ForumReport.id)).where(ForumReport.status == "PENDING")
            )
        ).scalar_one()
        or 0
    )

    level_dist_rows = (
        await db.execute(
            select(User.current_level, func.count(User.id)).group_by(User.current_level)
        )
    ).all()
    level_distribution = {row[0]: int(row[1]) for row in level_dist_rows}

    return {
        "total_users": total_users,
        "active_users_today": active_users_today,
        "total_lessons": total_lessons,
        "total_completions": total_completions,
        "total_vocabularies": total_vocabs,
        "pending_reports": pending_reports,
        "level_distribution": level_distribution,
    }


# --- Users Management ---
@router.get("/users")
async def admin_list_users(
    search: Optional[str] = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(User).order_by(desc(User.created_at))
    if search:
        pat = f"%{search.strip().lower()}%"
        stmt = stmt.where(
            or_(func.lower(User.username).like(pat), func.lower(User.email).like(pat))
        )
    users = (await db.execute(stmt)).scalars().all()
    return [
        {
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "role": u.role,
            "is_active": u.is_active,
            "current_level": u.current_level,
            "total_xp": u.total_xp,
            "current_streak": u.current_streak,
            "created_at": u.created_at,
        }
        for u in users
    ]


@router.put("/users/{user_id}")
async def admin_update_user(
    user_id: int,
    payload: AdminUserUpdateRequest,
    db: AsyncSession = Depends(get_db),
):
    user = (await db.execute(select(User).where(User.id == user_id))).scalar_one_or_none()
    if not user:
        raise NotFoundError("Không tìm thấy người dùng.")
    if payload.is_active is not None:
        user.is_active = payload.is_active
    if payload.role is not None:
        user.role = payload.role
    if payload.current_level is not None:
        user.current_level = payload.current_level
    await db.commit()
    return {"message": "Đã cập nhật người dùng.", "user_id": user.id}


# --- Levels CRUD ---
@router.get("/levels")
async def admin_list_levels(db: AsyncSession = Depends(get_db)):
    levels = (await db.execute(select(Level).order_by(Level.order_index.asc()))).scalars().all()
    return [
        {
            "id": l.id,
            "code": l.code,
            "name": l.name,
            "description": l.description,
            "order_index": l.order_index,
            "required_prev_completion_pct": l.required_prev_completion_pct,
        }
        for l in levels
    ]


@router.post("/levels", status_code=status.HTTP_201_CREATED)
async def admin_create_level(payload: AdminLevelCreateRequest, db: AsyncSession = Depends(get_db)):
    exists = (await db.execute(select(Level).where(Level.code == payload.code.upper()))).scalar_one_or_none()
    if exists:
        raise ConflictError("Mã cấp độ đã tồn tại.")
    lvl = Level(
        code=payload.code.upper(),
        name=payload.name,
        description=payload.description,
        order_index=payload.order_index,
        required_prev_completion_pct=payload.required_prev_completion_pct,
    )
    db.add(lvl)
    await db.commit()
    await db.refresh(lvl)
    return {"id": lvl.id, "code": lvl.code, "name": lvl.name}


@router.put("/levels/{level_id}")
async def admin_update_level(level_id: int, payload: AdminLevelUpdateRequest, db: AsyncSession = Depends(get_db)):
    lvl = (await db.execute(select(Level).where(Level.id == level_id))).scalar_one_or_none()
    if not lvl:
        raise NotFoundError("Không tìm thấy cấp độ.")
    for field, val in payload.model_dump(exclude_none=True).items():
        setattr(lvl, field, val)
    await db.commit()
    return {"message": "Đã cập nhật cấp độ."}


@router.delete("/levels/{level_id}")
async def admin_delete_level(level_id: int, db: AsyncSession = Depends(get_db)):
    lvl = (await db.execute(select(Level).where(Level.id == level_id))).scalar_one_or_none()
    if not lvl:
        raise NotFoundError("Không tìm thấy cấp độ.")
    topics_count = int(
        (await db.execute(select(func.count(Topic.id)).where(Topic.level_id == level_id))).scalar_one() or 0
    )
    if topics_count > 0:
        raise ConflictError("Không thể xóa cấp độ đang chứa chủ đề bài học.")
    await db.delete(lvl)
    await db.commit()
    return {"message": "Đã xóa cấp độ."}


# --- Topics CRUD ---
@router.get("/topics")
async def admin_list_topics(db: AsyncSession = Depends(get_db)):
    topics = (await db.execute(select(Topic).order_by(Topic.level_id.asc(), Topic.order_index.asc()))).scalars().all()
    return [
        {
            "id": t.id,
            "level_id": t.level_id,
            "level_code": t.level.code if t.level else "",
            "title": t.title,
            "title_vi": t.title_vi,
            "description": t.description,
            "icon": t.icon,
            "order_index": t.order_index,
            "is_published": t.is_published,
        }
        for t in topics
    ]


@router.post("/topics", status_code=status.HTTP_201_CREATED)
async def admin_create_topic(payload: AdminTopicCreateRequest, db: AsyncSession = Depends(get_db)):
    topic = Topic(**payload.model_dump())
    db.add(topic)
    await db.commit()
    await db.refresh(topic)
    return {"id": topic.id, "title": topic.title}


@router.put("/topics/{topic_id}")
async def admin_update_topic(topic_id: int, payload: AdminTopicUpdateRequest, db: AsyncSession = Depends(get_db)):
    topic = (await db.execute(select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()
    if not topic:
        raise NotFoundError("Không tìm thấy chủ đề.")
    for field, val in payload.model_dump(exclude_none=True).items():
        setattr(topic, field, val)
    await db.commit()
    return {"message": "Đã cập nhật chủ đề."}


@router.delete("/topics/{topic_id}")
async def admin_delete_topic(topic_id: int, db: AsyncSession = Depends(get_db)):
    topic = (await db.execute(select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()
    if not topic:
        raise NotFoundError("Không tìm thấy chủ đề.")
    await db.delete(topic)
    await db.commit()
    return {"message": "Đã xóa chủ đề."}


# --- Lessons CRUD ---
@router.get("/lessons")
async def admin_list_lessons(db: AsyncSession = Depends(get_db)):
    lessons = (await db.execute(select(Lesson).order_by(Lesson.topic_id.asc(), Lesson.order_index.asc()))).scalars().all()
    return [
        {
            "id": l.id,
            "topic_id": l.topic_id,
            "topic_title": l.topic.title if l.topic else "",
            "title": l.title,
            "description": l.description,
            "order_index": l.order_index,
            "estimated_minutes": l.estimated_minutes,
            "xp_reward": l.xp_reward,
            "is_published": l.is_published,
        }
        for l in lessons
    ]


@router.post("/lessons", status_code=status.HTTP_201_CREATED)
async def admin_create_lesson(payload: AdminLessonCreateRequest, db: AsyncSession = Depends(get_db)):
    lesson = Lesson(**payload.model_dump())
    db.add(lesson)
    await db.commit()
    await db.refresh(lesson)
    return {"id": lesson.id, "title": lesson.title}


@router.put("/lessons/{lesson_id}")
async def admin_update_lesson(lesson_id: int, payload: AdminLessonUpdateRequest, db: AsyncSession = Depends(get_db)):
    lesson = (await db.execute(select(Lesson).where(Lesson.id == lesson_id))).scalar_one_or_none()
    if not lesson:
        raise NotFoundError("Không tìm thấy bài học.")
    for field, val in payload.model_dump(exclude_none=True).items():
        setattr(lesson, field, val)
    await db.commit()
    return {"message": "Đã cập nhật bài học."}


@router.delete("/lessons/{lesson_id}")
async def admin_delete_lesson(lesson_id: int, db: AsyncSession = Depends(get_db)):
    lesson = (await db.execute(select(Lesson).where(Lesson.id == lesson_id))).scalar_one_or_none()
    if not lesson:
        raise NotFoundError("Không tìm thấy bài học.")
    await db.delete(lesson)
    await db.commit()
    return {"message": "Đã xóa bài học."}


# --- Lesson Questions CRUD ---
@router.get("/questions")
async def admin_list_questions(lesson_id: Optional[int] = None, db: AsyncSession = Depends(get_db)):
    stmt = select(LessonQuestion).order_by(LessonQuestion.lesson_id.asc(), LessonQuestion.order_index.asc())
    if lesson_id is not None:
        stmt = stmt.where(LessonQuestion.lesson_id == lesson_id)
    rows = (await db.execute(stmt)).scalars().all()
    return [
        {
            "id": q.id,
            "lesson_id": q.lesson_id,
            "skill_type": q.skill_type,
            "question_type": q.question_type,
            "question_content": q.question_content,
            "options_json": q.options_json,
            "correct_answer": q.correct_answer,
            "explanation": q.explanation,
            "order_index": q.order_index,
        }
        for q in rows
    ]


@router.post("/questions", status_code=status.HTTP_201_CREATED)
async def admin_create_question(payload: AdminQuestionCreateRequest, db: AsyncSession = Depends(get_db)):
    q = LessonQuestion(**payload.model_dump())
    db.add(q)
    await db.commit()
    await db.refresh(q)
    return {"id": q.id}


@router.put("/questions/{question_id}")
async def admin_update_question(question_id: int, payload: AdminQuestionUpdateRequest, db: AsyncSession = Depends(get_db)):
    q = (await db.execute(select(LessonQuestion).where(LessonQuestion.id == question_id))).scalar_one_or_none()
    if not q:
        raise NotFoundError("Không tìm thấy câu hỏi.")
    for field, val in payload.model_dump(exclude_none=True).items():
        setattr(q, field, val)
    await db.commit()
    return {"message": "Đã cập nhật câu hỏi."}


@router.delete("/questions/{question_id}")
async def admin_delete_question(question_id: int, db: AsyncSession = Depends(get_db)):
    q = (await db.execute(select(LessonQuestion).where(LessonQuestion.id == question_id))).scalar_one_or_none()
    if not q:
        raise NotFoundError("Không tìm thấy câu hỏi.")
    await db.delete(q)
    await db.commit()
    return {"message": "Đã xóa câu hỏi."}


# --- Vocabularies CRUD ---
@router.get("/vocabulary")
async def admin_list_vocab(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Vocabulary).order_by(Vocabulary.id.asc()))).scalars().unique().all()
    return [
        {
            "id": v.id,
            "topic_id": v.topic_id,
            "lesson_id": v.lesson_id,
            "word": v.word,
            "ipa": v.ipa,
            "part_of_speech": v.part_of_speech,
            "meaning_vi": v.meaning_vi,
            "image_url": v.image_url,
            "audio_url": v.audio_url,
            "collocations_json": v.collocations_json,
        }
        for v in rows
    ]


@router.post("/vocabulary", status_code=status.HTTP_201_CREATED)
async def admin_create_vocab(payload: AdminVocabCreateRequest, db: AsyncSession = Depends(get_db)):
    data = payload.model_dump(exclude={"example_en", "example_vi"})
    vocab = Vocabulary(**data)
    db.add(vocab)
    await db.flush()
    if payload.example_en and payload.example_vi:
        db.add(
            VocabularyExample(
                vocabulary_id=vocab.id,
                sentence_en=payload.example_en,
                sentence_vi=payload.example_vi,
            )
        )
    await db.commit()
    await db.refresh(vocab)
    return {"id": vocab.id, "word": vocab.word}


@router.put("/vocabulary/{vocab_id}")
async def admin_update_vocab(vocab_id: int, payload: AdminVocabUpdateRequest, db: AsyncSession = Depends(get_db)):
    vocab = (await db.execute(select(Vocabulary).where(Vocabulary.id == vocab_id))).scalar_one_or_none()
    if not vocab:
        raise NotFoundError("Không tìm thấy từ vựng.")
    for field, val in payload.model_dump(exclude_none=True).items():
        setattr(vocab, field, val)
    await db.commit()
    return {"message": "Đã cập nhật từ vựng."}


@router.delete("/vocabulary/{vocab_id}")
async def admin_delete_vocab(vocab_id: int, db: AsyncSession = Depends(get_db)):
    vocab = (await db.execute(select(Vocabulary).where(Vocabulary.id == vocab_id))).scalar_one_or_none()
    if not vocab:
        raise NotFoundError("Không tìm thấy từ vựng.")
    await db.delete(vocab)
    await db.commit()
    return {"message": "Đã xóa từ vựng."}


# --- Forum Moderation ---
@router.get("/forum/posts")
async def admin_list_forum_posts(db: AsyncSession = Depends(get_db)):
    posts = (await db.execute(select(ForumPost).order_by(desc(ForumPost.created_at)))).scalars().all()
    return [
        {
            "id": p.id,
            "title": p.title,
            "level_tag": p.level_tag,
            "author": p.author.username if p.author else "",
            "is_hidden": p.is_hidden,
            "likes_count": p.likes_count,
            "comments_count": p.comments_count,
            "created_at": p.created_at,
        }
        for p in posts
    ]


@router.put("/forum/posts/{post_id}")
async def admin_moderate_post(
    post_id: int,
    payload: AdminPostModerationRequest,
    db: AsyncSession = Depends(get_db),
):
    post = (await db.execute(select(ForumPost).where(ForumPost.id == post_id))).scalar_one_or_none()
    if not post:
        raise NotFoundError("Không tìm thấy bài viết.")
    post.is_hidden = payload.is_hidden
    await db.commit()
    return {"message": "Đã cập nhật trạng thái hiển thị bài viết.", "is_hidden": post.is_hidden}


@router.get("/forum/reports")
async def admin_list_reports(db: AsyncSession = Depends(get_db)):
    reports = (await db.execute(select(ForumReport).order_by(desc(ForumReport.created_at)))).scalars().all()
    return [
        {
            "id": r.id,
            "reporter_id": r.reporter_id,
            "post_id": r.post_id,
            "comment_id": r.comment_id,
            "reason": r.reason,
            "status": r.status,
            "created_at": r.created_at,
            "resolved_at": r.resolved_at,
        }
        for r in reports
    ]


@router.put("/forum/reports/{report_id}")
async def admin_resolve_report(
    report_id: int,
    payload: AdminReportResolveRequest,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    report = (await db.execute(select(ForumReport).where(ForumReport.id == report_id))).scalar_one_or_none()
    if not report:
        raise NotFoundError("Không tìm thấy báo cáo.")
    report.status = payload.status
    report.resolved_by = current_admin.id
    report.resolved_at = utc_now_naive()

    if payload.status == "RESOLVED" and payload.hide_target:
        if report.post_id:
            post = (await db.execute(select(ForumPost).where(ForumPost.id == report.post_id))).scalar_one_or_none()
            if post:
                post.is_hidden = True
        if report.comment_id:
            comment = (await db.execute(select(ForumComment).where(ForumComment.id == report.comment_id))).scalar_one_or_none()
            if comment:
                comment.is_hidden = True

    await db.commit()
    return {"message": "Đã xử lý báo cáo."}
