import pytest


@pytest.mark.asyncio
async def test_learning_path_unlock_and_anti_duplicate_xp(client, learner_headers):
    levels_res = await client.get("/api/levels", headers=learner_headers)
    assert levels_res.status_code == 200
    levels = levels_res.json()
    assert levels[0]["code"] == "A1" and levels[0]["is_unlocked"] is True
    assert levels[1]["code"] == "A2" and levels[1]["is_unlocked"] is False

    # Accessing locked A2 lesson -> 403
    locked_a2 = await client.get("/api/lessons/3", headers=learner_headers)
    assert locked_a2.status_code == 403

    # Accessing lesson 2 in A1 before lesson 1 is completed -> 403
    locked_l2 = await client.get("/api/lessons/2", headers=learner_headers)
    assert locked_l2.status_code == 403

    # Lesson 1 accessible
    l1_res = await client.get("/api/lessons/1", headers=learner_headers)
    assert l1_res.status_code == 200

    # Complete lesson 1 -> awards 20 XP (+ possible 10 daily goal bonus if >= target)
    c1 = await client.post("/api/lessons/1/complete", json={"study_minutes": 10}, headers=learner_headers)
    assert c1.status_code == 200
    xp_first = c1.json()["xp_awarded"]
    assert xp_first >= 20

    # Completing lesson 1 again must NOT award duplicate XP
    c2 = await client.post("/api/lessons/1/complete", json={"study_minutes": 10}, headers=learner_headers)
    assert c2.status_code == 200
    assert c2.json()["xp_awarded"] == 0

    # Now lesson 2 is unlocked!
    l2_ok = await client.get("/api/lessons/2", headers=learner_headers)
    assert l2_ok.status_code == 200


@pytest.mark.asyncio
async def test_listen_fill_and_spaced_repetition(client, learner_headers):
    ch_res = await client.get("/api/vocabulary/listen-fill?vocab_id=2", headers=learner_headers)
    assert ch_res.status_code == 200
    ch = ch_res.json()
    # Ensure answer word is NOT leaked in challenge JSON
    assert "word" not in ch
    assert ch["length"] == len("Good morning")
    assert " " in ch["slots"]

    # Invalid characters rejected
    bad_chars = await client.post(
        "/api/vocabulary/2/answer",
        json={"user_input": "Good123!", "mode": "listen_fill"},
        headers=learner_headers,
    )
    assert bad_chars.status_code == 422

    # Wrong answer increases wrong_count and sets mastery 0
    wrong = await client.post(
        "/api/vocabulary/2/answer",
        json={"user_input": "Bad morning", "mode": "listen_fill"},
        headers=learner_headers,
    )
    assert wrong.status_code == 200
    assert wrong.json()["is_correct"] is False
    assert wrong.json()["wrong_count"] == 1

    # Correct answer (case-insensitive) increments mastery_level and updates next_review_date
    right = await client.post(
        "/api/vocabulary/2/answer",
        json={"user_input": "  good morning ", "mode": "listen_fill"},
        headers=learner_headers,
    )
    assert right.status_code == 200
    assert right.json()["is_correct"] is True
    assert right.json()["mastery_level"] == 1
    assert right.json()["word"] == "Good morning"

    # Daily review sees due/wrong vocab and flashcard marking works
    fc = await client.post("/api/flashcards/1/mark", json={"known": True}, headers=learner_headers)
    assert fc.status_code == 200
    assert fc.json()["is_correct"] is True


@pytest.mark.asyncio
async def test_quiz_and_speed_match_anti_cheat(client, learner_headers, admin_headers):
    quiz_res = await client.post(
        "/api/quiz/submit",
        json={"lesson_id": 1, "quiz_type": "LISTENING", "answers": [{"question_id": 1, "answer": "Rất khỏe"}]},
        headers=learner_headers,
    )
    assert quiz_res.status_code == 200
    assert quiz_res.json()["score"] == 100.0

    # Start Speed Match
    sm_start = await client.get("/api/games/speed-match?count=4", headers=learner_headers)
    assert sm_start.status_code == 200
    sm_data = sm_start.json()
    token = sm_data["session_token"]

    # Another user cannot submit someone else's session
    other_submit = await client.post(
        "/api/games/speed-match/submit",
        json={
            "session_token": token,
            "matches": [{"vocab_id": sm_data["english_items"][0]["vocab_id"], "matched_meaning": "Xin chào"}],
        },
        headers=admin_headers,
    )
    assert other_submit.status_code == 403

    # Owner submits valid matches
    meaning_lookup = {1: "Xin chào", 2: "Chào buổi sáng", 3: "Cảm ơn", 4: "Tạm biệt"}
    matches = [
        {"vocab_id": item["vocab_id"], "matched_meaning": meaning_lookup[item["vocab_id"]]}
        for item in sm_data["english_items"]
    ]
    submit_ok = await client.post(
        "/api/games/speed-match/submit",
        json={"session_token": token, "matches": matches},
        headers=learner_headers,
    )
    assert submit_ok.status_code == 200
    assert submit_ok.json()["correct_pairs"] == len(matches)
    assert submit_ok.json()["xp_awarded"] <= 15

    # Resubmitting same session token -> 409 Conflict
    resubmit = await client.post(
        "/api/games/speed-match/submit",
        json={"session_token": token, "matches": matches},
        headers=learner_headers,
    )
    assert resubmit.status_code == 409
