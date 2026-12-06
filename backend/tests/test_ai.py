import json
import os
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from app.core.config import get_settings


@pytest.mark.asyncio
async def test_ai_dictionary_valid_json_mocked(client, learner_headers):
    mock_payload = {
        "word": "Hello",
        "translation": "Xin chào",
        "pronunciation": "/həˈloʊ/",
        "part_of_speech": "Interjection",
        "context": "Lời chào thông dụng",
        "tone": "Friendly",
        "synonyms": ["Hi", "Hey"],
        "antonyms": ["Goodbye"],
        "examples": [{"english": "Hello, how are you?", "vietnamese": "Xin chào, bạn khỏe không?"}],
    }
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = SimpleNamespace(text=json.dumps(mock_payload))

    settings = get_settings()
    with patch.object(settings, "GEMINI_API_KEY", "fake-test-key"), patch(
        "app.services.gemini_service.genai.Client", return_value=mock_client
    ):
        res = await client.post(
            "/api/ai/dictionary",
            json={"query": "Hello", "direction": "en_to_vi"},
            headers=learner_headers,
        )
    assert res.status_code == 200
    data = res.json()
    assert data["word"] == "Hello"
    assert data["translation"] == "Xin chào"


@pytest.mark.asyncio
async def test_ai_writing_and_speaking_mocked(client, learner_headers):
    writing_payload = {
        "score": 85,
        "corrected_text": "Hello, my name is Minh.",
        "errors": [{"category": "Grammar", "original": "are", "correction": "is", "explanation_vi": "Chủ ngữ số ít dùng is."}],
        "explanation_vi": "Câu rõ ràng, chỉ cần sửa động từ to be.",
        "suggestions": ["Thêm câu hỏi thăm cuối câu."],
    }
    speaking_payload = {
        "match_percentage": 90.0,
        "missing_words": [],
        "extra_words": [],
        "grammar_notes": [],
        "natural_suggestions": ["Hello everyone!"],
        "clarity_note": None,
        "feedback_vi": "Phát âm rõ ràng và khớp câu mẫu.",
        "score": 88.0,
    }
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = [
        SimpleNamespace(text=json.dumps(writing_payload)),
        SimpleNamespace(text=json.dumps(speaking_payload)),
    ]

    settings = get_settings()
    with patch.object(settings, "GEMINI_API_KEY", "fake-test-key"), patch(
        "app.services.gemini_service.genai.Client", return_value=mock_client
    ):
        wr = await client.post(
            "/api/ai/writing/evaluate",
            json={"prompt": "Introduce yourself", "user_text": "Hello, my name are Minh."},
            headers=learner_headers,
        )
        assert wr.status_code == 200
        assert wr.json()["score"] == 85

        sp = await client.post(
            "/api/ai/speaking/evaluate",
            json={"expected_text": "Hello everyone", "recognized_text": "Hello everyone"},
            headers=learner_headers,
        )
        assert sp.status_code == 200
        assert sp.json()["score"] == 88.0


@pytest.mark.asyncio
async def test_ai_error_cases(client, learner_headers):
    settings = get_settings()

    # 1. Missing API key -> 503
    with patch.object(settings, "GEMINI_API_KEY", ""):
        res_no_key = await client.post(
            "/api/ai/dictionary",
            json={"query": "Hello"},
            headers=learner_headers,
        )
        assert res_no_key.status_code == 503

    # 2. Invalid JSON from Gemini -> 502
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = SimpleNamespace(text="not-json-at-all")
    with patch.object(settings, "GEMINI_API_KEY", "fake-test-key"), patch(
        "app.services.gemini_service.genai.Client", return_value=mock_client
    ):
        res_bad_json = await client.post(
            "/api/ai/dictionary",
            json={"query": "Hello"},
            headers=learner_headers,
        )
        assert res_bad_json.status_code == 502

    # 3. Quota exceeded -> 429
    mock_client.models.generate_content.side_effect = Exception("429 RESOURCE_EXHAUSTED quota exceeded")
    with patch.object(settings, "GEMINI_API_KEY", "fake-test-key"), patch(
        "app.services.gemini_service.genai.Client", return_value=mock_client
    ):
        res_quota = await client.post(
            "/api/ai/dictionary",
            json={"query": "Hello"},
            headers=learner_headers,
        )
        assert res_quota.status_code == 429


@pytest.mark.asyncio
@pytest.mark.skipif(
    not os.getenv("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY") == "your_gemini_api_key_here",
    reason="GEMINI_API_KEY not configured for live integration test",
)
async def test_ai_live_gemini_integration(client, learner_headers):
    res = await client.post(
        "/api/ai/dictionary",
        json={"query": "Welcome", "direction": "en_to_vi"},
        headers=learner_headers,
    )
    assert res.status_code == 200
    assert res.json()["word"]
