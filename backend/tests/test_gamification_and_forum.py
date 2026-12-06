from datetime import date, timedelta

import pytest

from app.models.user import User
from app.services.gamification_service import GamificationService


@pytest.mark.asyncio
async def test_streak_across_days(db_session):
    gamif = GamificationService(db_session)
    u = User(
        username="streak_tester",
        email="st@example.com",
        password_hash="x",
        current_streak=0,
        longest_streak=0,
    )
    d1 = date(2026, 12, 1)
    assert gamif.update_streak_on_study(u, d1) is True
    assert u.current_streak == 1

    # Same day again -> no increment
    assert gamif.update_streak_on_study(u, d1) is False
    assert u.current_streak == 1

    # Next day -> increment
    d2 = date(2026, 12, 2)
    assert gamif.update_streak_on_study(u, d2) is True
    assert u.current_streak == 2

    # Missed 1 day -> reset to 1
    d4 = date(2026, 12, 4)
    assert gamif.update_streak_on_study(u, d4) is True
    assert u.current_streak == 1
    assert u.longest_streak == 2


@pytest.mark.asyncio
async def test_mascot_shop_rules(client, learner_headers):
    # Learner starts with 100 XP -> can buy item 1 (40 XP), cannot buy item 2 (500 XP)
    buy_ok = await client.post("/api/mascots/items/1/purchase", headers=learner_headers)
    assert buy_ok.status_code == 200
    assert buy_ok.json()["remaining_xp"] == 60

    buy_fail = await client.post("/api/mascots/items/2/purchase", headers=learner_headers)
    assert buy_fail.status_code == 403

    # Cannot equip unowned item
    equip_fail = await client.post("/api/mascots/items/2/equip", headers=learner_headers)
    assert equip_fail.status_code == 403

    # Can toggle equip on owned item
    equip_ok = await client.post("/api/mascots/items/1/equip", headers=learner_headers)
    assert equip_ok.status_code == 200


@pytest.mark.asyncio
async def test_forum_crud_xss_and_likes(client, learner_headers, admin_headers):
    # Create post with script tag -> sanitized
    create_res = await client.post(
        "/api/forum/posts",
        json={
            "level_tag": "A1",
            "title": "Hỏi ngữ pháp <script>alert(1)</script>",
            "content": "Xin chào <b>mọi người</b>!",
        },
        headers=learner_headers,
    )
    assert create_res.status_code == 201
    post = create_res.json()
    assert "<script>" not in post["title"]
    post_id = post["id"]

    # Like once (calling twice still keeps likes_count == 1)
    l1 = await client.post(f"/api/forum/posts/{post_id}/like", headers=learner_headers)
    l2 = await client.post(f"/api/forum/posts/{post_id}/like", headers=learner_headers)
    assert l1.json()["likes_count"] == 1
    assert l2.json()["likes_count"] == 1

    # Unlike
    ul = await client.delete(f"/api/forum/posts/{post_id}/like", headers=learner_headers)
    assert ul.json()["likes_count"] == 0

    # Comment
    cmt = await client.post(
        f"/api/forum/posts/{post_id}/comments",
        json={"content": "Cố lên bạn nhé!"},
        headers=admin_headers,
    )
    assert cmt.status_code == 201

    # Another user cannot edit learner1's post unless ADMIN, wait admin CAN moderate, so check learner cannot delete admin's comment
    del_cmt_forbidden = await client.delete(f"/api/forum/comments/{cmt.json()['id']}", headers=learner_headers)
    assert del_cmt_forbidden.status_code == 403

    # Leaderboard works
    lb = await client.get("/api/leaderboard/xp", headers=learner_headers)
    assert lb.status_code == 200
    assert lb.json()["total_users"] >= 2
