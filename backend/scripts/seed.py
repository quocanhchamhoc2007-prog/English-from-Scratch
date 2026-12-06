"""Seed database content and optionally create an ADMIN account via environment variables."""

import asyncio
import os
import sys
from pathlib import Path

from sqlalchemy import select, text

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.core.security import hash_password
from app.database.base import Base
from app.database.connection import close_db, get_engine, get_session_factory
import app.models  # noqa: F401
from app.models.community import ForumPost
from app.models.learning import Lesson, LessonQuestion, Level, Topic
from app.models.mascot import Mascot, MascotItem
from app.models.user import LearningGoal, User
from app.models.vocabulary import Vocabulary, VocabularyExample


async def seed_core_data() -> None:
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = get_session_factory()
    async with session_factory() as db:
        # 1. Mascots
        mascots_data = [
            (1, "wise_owl", "Cú Thông Thái", "Điềm tĩnh, sâu sắc và luôn đồng hành giải thích ngữ pháp cặn kẽ.", "/assets/images/mascots/wise_owl.svg"),
            (2, "swift_fox", "Cáo Nhanh Nhẹn", "Năng động, nhạy bén và truyền cảm hứng phản xạ giao tiếp nhanh.", "/assets/images/mascots/swift_fox.svg"),
            (3, "steady_bear", "Gấu Kiên Trì", "Ấm áp, bền bỉ và cổ vũ bạn giữ vững chuỗi Streak mỗi ngày.", "/assets/images/mascots/steady_bear.svg"),
        ]
        for mid, code, name, desc, img in mascots_data:
            existing = (await db.execute(select(Mascot).where(Mascot.code == code))).scalar_one_or_none()
            if not existing:
                db.add(Mascot(id=mid, code=code, name=name, description=desc, avatar_url=img))

        # 2. Mascot Shop Items
        items_data = [
            (1, "Kính Tri Thức", "Cặp kính tròn giúp linh vật trông thông thái hơn.", "/assets/images/items/glasses.svg", "ACCESSORY", 40, "item-glasses"),
            (2, "Khăn Choàng Xanh", "Khăn choàng cổ học thuật màu xanh đại dương.", "/assets/images/items/scarf.svg", "OUTFIT", 60, "item-scarf"),
            (3, "Áo Choàng Học Giả", "Trang phục cử nhân dành cho người chăm chỉ.", "/assets/images/items/robe.svg", "OUTFIT", 120, "item-robe"),
            (4, "Tai Nghe Giao Tiếp", "Tai nghe luyện Listening chuyên nghiệp.", "/assets/images/items/headset.svg", "ACCESSORY", 80, "item-headset"),
            (5, "Mũ Tốt Nghiệp", "Biểu tượng chinh phục cột mốc tiếng Anh.", "/assets/images/items/grad_cap.svg", "ACCESSORY", 100, "item-grad-cap"),
            (6, "Vương Miện Streak", "Vương miện vàng danh giá cho thành tích cao.", "/assets/images/items/crown.svg", "CROWN", 200, "item-crown"),
        ]
        for iid, name, desc, img, itype, price, css in items_data:
            existing = (await db.execute(select(MascotItem).where(MascotItem.id == iid))).scalar_one_or_none()
            if not existing:
                db.add(MascotItem(id=iid, name=name, description=desc, image_url=img, item_type=itype, price_xp=price, css_class=css))

        # 3. Levels
        levels_data = [
            (1, "A1", "Beginner", "Dành cho người mất gốc và mới bắt đầu làm quen giao tiếp cơ bản.", 1, 0),
            (2, "A2", "Elementary", "Giao tiếp tình huống hằng ngày: du lịch, nhà hàng, sức khỏe, công việc.", 2, 50),
            (3, "B1", "Intermediate", "Phỏng vấn, trình bày ý kiến, công nghệ, môi trường và công việc.", 3, 50),
            (4, "B2", "Upper Intermediate", "Đàm phán, thuyết trình, tư duy phản biện và giao tiếp chuyên nghiệp.", 4, 50),
        ]
        for lid, code, name, desc, order_idx, req_pct in levels_data:
            existing = (await db.execute(select(Level).where(Level.code == code))).scalar_one_or_none()
            if not existing:
                db.add(Level(id=lid, code=code, name=name, description=desc, order_index=order_idx, required_prev_completion_pct=req_pct))
        await db.flush()

        # 4. Run SQL statements from database/seed.sql for topics, lessons, vocabs, questions if topics table is empty
        topic_exists = (await db.execute(select(Topic.id).limit(1))).scalar_one_or_none()
        if not topic_exists:
            seed_sql_path = ROOT_DIR / "database" / "seed.sql"
            if seed_sql_path.exists():
                sql_text = seed_sql_path.read_text(encoding="utf-8").replace("\r\n", "\n")
                for raw_stmt in sql_text.split(";\n"):
                    lines = [ln for ln in raw_stmt.splitlines() if not ln.strip().startswith("--")]
                    clean = "\n".join(lines).strip()
                    if not clean or clean.upper().startswith("USE ") or clean.upper().startswith("SET "):
                        continue
                    if clean.upper().startswith("INSERT INTO"):
                        await db.execute(text(clean))

        # 5. Create sample Admin & Learner accounts only if configured via env vars (no hardcoded prod password in app)
        admin_password = os.getenv("SEED_ADMIN_PASSWORD")
        admin_username = os.getenv("SEED_ADMIN_USERNAME", "admin")
        admin_email = os.getenv("SEED_ADMIN_EMAIL", "admin@englishplatform.local")

        if admin_password:
            existing_admin = (await db.execute(select(User).where(User.username == admin_username))).scalar_one_or_none()
            if not existing_admin:
                admin_user = User(
                    username=admin_username,
                    email=admin_email,
                    password_hash=hash_password(admin_password),
                    role="ADMIN",
                    mascot_id=1,
                    current_level="B2",
                    total_xp=500,
                    current_streak=7,
                    longest_streak=7,
                    onboarding_completed=True,
                )
                db.add(admin_user)
                await db.flush()
                db.add(LearningGoal(user_id=admin_user.id, daily_xp_target=50, daily_minutes_target=30))

        # Ensure at least one initial forum discussion post exists if forum_posts is empty and a user exists
        any_user = (await db.execute(select(User).limit(1))).scalar_one_or_none()
        any_post = (await db.execute(select(ForumPost.id).limit(1))).scalar_one_or_none()
        if any_user and not any_post:
            db.add(
                ForumPost(
                    user_id=any_user.id,
                    level_tag="A1",
                    title="Chào mừng đến với cộng đồng học tiếng Anh giao tiếp!",
                    content="Hãy chia sẻ mục tiêu học tập và thắc mắc của bạn ở đây để cùng nhau tiến bộ mỗi ngày nhé.",
                )
            )

        await db.commit()
    await close_db()
    print("Seed completed successfully.")


if __name__ == "__main__":
    asyncio.run(seed_core_data())
