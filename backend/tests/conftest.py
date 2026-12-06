import os
import sys
from pathlib import Path

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.core.rate_limit import rate_limiter
from app.core.security import create_access_token, hash_password
from app.database.base import Base
from app.database.connection import get_db
from app.main import app as fastapi_app
import app.models  # noqa: F401
from app.models.learning import Lesson, LessonQuestion, Level, Topic
from app.models.mascot import Mascot, MascotItem
from app.models.user import LearningGoal, User
from app.models.vocabulary import Vocabulary, VocabularyExample


@pytest_asyncio.fixture
async def db_session():
    test_db_url = os.getenv("TEST_DATABASE_URL", "sqlite+aiosqlite:///:memory:")
    engine = create_async_engine(test_db_url, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        # Seed baseline fixtures
        m1 = Mascot(id=1, code="wise_owl", name="Cú Thông Thái", description="Owl", avatar_url="/owl.svg")
        m2 = Mascot(id=2, code="swift_fox", name="Cáo Nhanh Nhẹn", description="Fox", avatar_url="/fox.svg")
        session.add_all([m1, m2])

        item1 = MascotItem(id=1, name="Kính Tri Thức", description="Glasses", image_url="/g.svg", item_type="ACCESSORY", price_xp=40, css_class="item-glasses")
        item2 = MascotItem(id=2, name="Vương Miện", description="Crown", image_url="/c.svg", item_type="CROWN", price_xp=500, css_class="item-crown")
        session.add_all([item1, item2])

        lvl1 = Level(id=1, code="A1", name="Beginner", description="A1", order_index=1, required_prev_completion_pct=0)
        lvl2 = Level(id=2, code="A2", name="Elementary", description="A2", order_index=2, required_prev_completion_pct=50)
        session.add_all([lvl1, lvl2])
        await session.flush()

        t1 = Topic(id=1, level_id=lvl1.id, title="Greetings", title_vi="Chào hỏi", description="Basic", icon="wave", order_index=1, is_published=True)
        t2 = Topic(id=2, level_id=lvl2.id, title="Travel", title_vi="Du lịch", description="A2 topic", icon="plane", order_index=1, is_published=True)
        session.add_all([t1, t2])
        await session.flush()

        l1 = Lesson(id=1, topic_id=t1.id, title="Lesson 1", description="L1", order_index=1, estimated_minutes=10, xp_reward=20, is_published=True)
        l2 = Lesson(id=2, topic_id=t1.id, title="Lesson 2", description="L2", order_index=2, estimated_minutes=10, xp_reward=20, is_published=True)
        l3 = Lesson(id=3, topic_id=t2.id, title="A2 Lesson", description="L3", order_index=1, estimated_minutes=15, xp_reward=25, is_published=True)
        session.add_all([l1, l2, l3])
        await session.flush()

        v1 = Vocabulary(id=1, topic_id=t1.id, lesson_id=l1.id, word="Hello", ipa="/həˈloʊ/", part_of_speech="Interjection", meaning_vi="Xin chào")
        v2 = Vocabulary(id=2, topic_id=t1.id, lesson_id=l1.id, word="Good morning", ipa="/ɡʊd ˈmɔːrnɪŋ/", part_of_speech="Phrase", meaning_vi="Chào buổi sáng")
        v3 = Vocabulary(id=3, topic_id=t1.id, lesson_id=l1.id, word="Thank you", ipa="/ˈθæŋk juː/", part_of_speech="Phrase", meaning_vi="Cảm ơn")
        v4 = Vocabulary(id=4, topic_id=t1.id, lesson_id=l1.id, word="Goodbye", ipa="/ˌɡʊdˈbaɪ/", part_of_speech="Interjection", meaning_vi="Tạm biệt")
        session.add_all([v1, v2, v3, v4])
        await session.flush()

        session.add(VocabularyExample(vocabulary_id=v1.id, sentence_en="Hello everyone!", sentence_vi="Xin chào mọi người!"))
        session.add(
            LessonQuestion(
                id=1,
                lesson_id=l1.id,
                skill_type="LISTENING",
                question_type="dialogue_mcq",
                question_content='Listen: "Hello, I am great."',
                options_json=["Rất khỏe", "Mệt mỏi"],
                correct_answer="Rất khỏe",
                explanation="I am great = Rất khỏe",
                order_index=1,
            )
        )

        learner = User(
            id=1,
            username="learner1",
            email="learner1@example.com",
            password_hash=hash_password("LearnerPass1"),
            role="USER",
            mascot_id=1,
            current_level="A1",
            total_xp=100,
            current_streak=2,
            longest_streak=2,
            onboarding_completed=True,
        )
        admin = User(
            id=2,
            username="admin1",
            email="admin1@example.com",
            password_hash=hash_password("AdminPass1"),
            role="ADMIN",
            mascot_id=1,
            current_level="B2",
            total_xp=500,
            current_streak=5,
            longest_streak=5,
            onboarding_completed=True,
        )
        session.add_all([learner, admin])
        await session.flush()
        session.add_all([
            LearningGoal(user_id=learner.id, daily_xp_target=30, daily_minutes_target=15),
            LearningGoal(user_id=admin.id, daily_xp_target=50, daily_minutes_target=30),
        ])
        await session.commit()

        yield session

    await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession):
    rate_limiter.reset()

    async def _override_get_db():
        yield db_session

    fastapi_app.dependency_overrides[get_db] = _override_get_db
    transport = ASGITransport(app=fastapi_app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    fastapi_app.dependency_overrides.clear()


@pytest.fixture
def learner_headers() -> dict[str, str]:
    token = create_access_token(1, "USER")
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers() -> dict[str, str]:
    token = create_access_token(2, "ADMIN")
    return {"Authorization": f"Bearer {token}"}
