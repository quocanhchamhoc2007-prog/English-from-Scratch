import pytest


@pytest.mark.asyncio
async def test_admin_crud_and_moderation(client, admin_headers, learner_headers):
    # Admin cannot delete level that still has topics
    del_lvl = await client.delete("/api/admin/levels/1", headers=admin_headers)
    assert del_lvl.status_code == 409

    # Create & delete empty level succeeds
    new_lvl = await client.post(
        "/api/admin/levels",
        json={"code": "C1", "name": "Advanced", "order_index": 5, "required_prev_completion_pct": 80},
        headers=admin_headers,
    )
    assert new_lvl.status_code == 201
    c1_id = new_lvl.json()["id"]
    del_c1 = await client.delete(f"/api/admin/levels/{c1_id}", headers=admin_headers)
    assert del_c1.status_code == 200

    # Admin create vocabulary + update + delete
    v_res = await client.post(
        "/api/admin/vocabulary",
        json={
            "topic_id": 1,
            "word": "Polite",
            "ipa": "/pəˈlaɪt/",
            "part_of_speech": "Adjective",
            "meaning_vi": "Lịch sự",
            "example_en": "Be polite to everyone.",
            "example_vi": "Hãy lịch sự với mọi người.",
        },
        headers=admin_headers,
    )
    assert v_res.status_code == 201
    vid = v_res.json()["id"]

    upd_v = await client.put(f"/api/admin/vocabulary/{vid}", json={"meaning_vi": "Lễ phép"}, headers=admin_headers)
    assert upd_v.status_code == 200

    del_v = await client.delete(f"/api/admin/vocabulary/{vid}", headers=admin_headers)
    assert del_v.status_code == 200

    # Admin resolves forum report and hides target post
    p = await client.post(
        "/api/forum/posts",
        json={"level_tag": "GENERAL", "title": "Spam post", "content": "Spam content here"},
        headers=learner_headers,
    )
    pid = p.json()["id"]
    rep = await client.post(
        "/api/forum/reports",
        json={"post_id": pid, "reason": "Quảng cáo không phù hợp"},
        headers=admin_headers,
    )
    assert rep.status_code == 201
    reports = (await client.get("/api/admin/forum/reports", headers=admin_headers)).json()
    rid = reports[0]["id"]

    res_rep = await client.put(
        f"/api/admin/forum/reports/{rid}",
        json={"status": "RESOLVED", "hide_target": True},
        headers=admin_headers,
    )
    assert res_rep.status_code == 200

    hidden_check = await client.get(f"/api/forum/posts/{pid}", headers=learner_headers)
    assert hidden_check.status_code == 404


@pytest.mark.asyncio
async def test_dashboard_daily_review_and_frontend_serving(client, learner_headers):
    dash = await client.get("/api/dashboard", headers=learner_headers)
    assert dash.status_code == 200
    d = dash.json()
    assert d["user"]["username"] == "learner1"
    assert len(d["levels"]) == 2
    assert len(d["achievements"]) == 9

    # Daily review initially empty -> mark word unknown -> appears in daily review
    await client.post("/api/flashcards/1/mark", json={"known": False}, headers=learner_headers)
    dr = await client.get("/api/review/daily", headers=learner_headers)
    assert dr.status_code == 200
    assert dr.json()["due_count"] >= 1

    submit_dr = await client.post(
        "/api/review/daily/submit",
        json={"items": [{"vocabulary_id": 1, "is_known": True}]},
        headers=learner_headers,
    )
    assert submit_dr.status_code == 200
    assert submit_dr.json()["xp_awarded"] >= 10

    # Audio endpoint serves real WAV
    audio_res = await client.get("/api/vocabulary/1/audio")
    assert audio_res.status_code == 200
    assert audio_res.headers["content-type"].startswith("audio/wav")

    # Frontend pages served cleanly
    for page in [
        "/",
        "/login.html",
        "/register.html",
        "/pages/dashboard.html",
        "/pages/learning-path.html",
        "/pages/lesson.html",
        "/pages/vocabulary.html",
        "/pages/listening.html",
        "/pages/speaking.html",
        "/pages/writing.html",
        "/pages/review.html",
        "/pages/flashcard.html",
        "/pages/speed-match.html",
        "/pages/ai-dictionary.html",
        "/pages/community.html",
        "/pages/leaderboard.html",
        "/pages/profile.html",
        "/pages/mascot-shop.html",
        "/pages/admin.html",
    ]:
        resp = await client.get(page)
        assert resp.status_code == 200
