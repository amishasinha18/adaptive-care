import io
import json
from unittest.mock import patch, MagicMock

import pytest

import app as app_module


@pytest.fixture(autouse=True)
def reset_rate_limiter():
    """Prevent rate-limit state from one test bleeding into the next —
    the limiter's in-memory storage is process-wide, and the Flask test
    client always uses the same source IP."""
    app_module.limiter.reset()
    yield


@pytest.fixture
def client():
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client()


class FakeCompletion:
    def __init__(self, content):
        self.choices = [MagicMock(message=MagicMock(content=content))]


def test_chat_with_groq_happy_path(monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    fake_json = json.dumps({
        "emotion": "happy", "emotion_emoji": "😊",
        "reply": "Glad to hear it!", "health_tips": ["Stay hydrated"],
        "follow_up": None, "disclaimer": False
    })
    with patch.object(app_module.client.chat.completions, "create",
                       return_value=FakeCompletion(fake_json)):
        result = app_module.chat_with_groq("I feel great today", [])

    assert result["emotion"] == "happy"
    assert result["reply"] == "Glad to hear it!"
    assert isinstance(result["health_tips"], list)
    assert "error" not in result


def test_chat_with_groq_json_decode_error_fallback(monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    with patch.object(app_module.client.chat.completions, "create",
                       return_value=FakeCompletion("this is not valid json {{{")):
        result = app_module.chat_with_groq("I feel anxious", [])

    assert result["emotion"] == "anxious"
    assert result["emotion_emoji"] == "💬"
    assert "not valid json" in result["reply"]
    assert result["health_tips"] == []


def test_chat_with_groq_generic_exception_fallback(monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    with patch.object(app_module.client.chat.completions, "create",
                       side_effect=RuntimeError("network timeout")):
        result = app_module.chat_with_groq("hello", [])

    assert result["error"] is True
    assert "network timeout" in result["reply"]


def test_chat_with_groq_no_api_key(monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "")
    result = app_module.chat_with_groq("hello", [])

    assert result["error"] is True
    assert "GROQ_API_KEY" in result["reply"]


def test_chat_with_groq_health_tips_type_coercion(monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    fake_json = json.dumps({
        "emotion": "neutral", "emotion_emoji": "😊",
        "reply": "ok", "health_tips": "not a list",
        "follow_up": None, "disclaimer": False
    })
    with patch.object(app_module.client.chat.completions, "create",
                       return_value=FakeCompletion(fake_json)):
        result = app_module.chat_with_groq("hi", [])

    assert result["health_tips"] == []


@pytest.mark.parametrize("message,expected", [
    ("I have chest pain and can't breathe", True),
    ("I want to kill myself", True),
    ("i want to end my life", True),
    ("severe bleeding from my arm", True),
    ("I overdosed on pills", True),
    ("I have a mild headache", False),
    ("I'm feeling a bit sad today", False),
    ("what a stroke of bad luck", True),  # documented known false-positive
    ("I love hiking and painting", False),  # "pain" inside "painting" must NOT match
])
def test_check_for_emergency(message, expected):
    assert app_module.check_for_emergency(message) is expected


def test_build_emergency_response_shape():
    response = app_module.build_emergency_response()

    assert response["disclaimer"] is True
    assert response["health_tips"] == []
    assert response["emergency"] is True
    assert "112" in response["reply"]
    assert len(response["emergency_steps"]) > 0
    assert any(h["number"] == "112" for h in response["emergency_helplines"])


# ── /analyze-document ─────────────────────────────────────────────────────────

def test_analyze_document_no_file(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    resp = client.post("/analyze-document", data={}, content_type="multipart/form-data")
    assert resp.status_code == 400
    assert "No file" in resp.get_json()["error"]


def test_analyze_document_bad_extension(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    data = {"file": (io.BytesIO(b"hello world"), "notes.txt")}
    resp = client.post("/analyze-document", data=data, content_type="multipart/form-data")
    assert resp.status_code == 400
    assert "Unsupported file type" in resp.get_json()["error"]


def test_analyze_document_too_large(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    big_bytes = b"x" * (app_module.MAX_DOCUMENT_SIZE + 1)
    data = {"file": (io.BytesIO(big_bytes), "scan.jpg")}
    resp = client.post("/analyze-document", data=data, content_type="multipart/form-data")
    assert resp.status_code == 400
    assert "too large" in resp.get_json()["error"].lower()


def test_analyze_document_no_api_key(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "")
    data = {"file": (io.BytesIO(b"fake image bytes"), "scan.jpg")}
    resp = client.post("/analyze-document", data=data, content_type="multipart/form-data")
    assert resp.status_code == 503
    assert "GROQ_API_KEY" in resp.get_json()["error"]


def test_analyze_document_image_success(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    with patch.object(app_module.client.chat.completions, "create",
                       return_value=FakeCompletion("This shows Paracetamol 500mg, twice daily.")):
        data = {"file": (io.BytesIO(b"fake jpg bytes"), "prescription.jpg")}
        resp = client.post("/analyze-document", data=data, content_type="multipart/form-data")

    assert resp.status_code == 200
    body = resp.get_json()
    assert body["document_type"] == "image"
    assert body["disclaimer"] is True
    assert "Paracetamol" in body["analysis"]


def test_analyze_document_pdf_no_extractable_text(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    monkeypatch.setattr(app_module, "extract_pdf_text", lambda file_bytes: "")
    data = {"file": (io.BytesIO(b"%PDF-fake"), "report.pdf")}
    resp = client.post("/analyze-document", data=data, content_type="multipart/form-data")
    assert resp.status_code == 422
    assert "scanned" in resp.get_json()["error"].lower()


def test_analyze_document_pdf_success(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    monkeypatch.setattr(app_module, "extract_pdf_text",
                         lambda file_bytes: "Hemoglobin: 13.5 g/dL (Normal range: 13-17)")
    with patch.object(app_module.client.chat.completions, "create",
                       return_value=FakeCompletion("Your hemoglobin level is within the normal range.")):
        data = {"file": (io.BytesIO(b"%PDF-fake"), "labreport.pdf")}
        resp = client.post("/analyze-document", data=data, content_type="multipart/form-data")

    assert resp.status_code == 200
    body = resp.get_json()
    assert body["document_type"] == "pdf"
    assert "hemoglobin" in body["analysis"].lower()


def test_analyze_document_api_error(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    with patch.object(app_module.client.chat.completions, "create",
                       side_effect=RuntimeError("vision model unavailable")):
        data = {"file": (io.BytesIO(b"fake jpg bytes"), "scan.jpg")}
        resp = client.post("/analyze-document", data=data, content_type="multipart/form-data")

    assert resp.status_code == 500
    assert "vision model unavailable" in resp.get_json()["error"]


# ── /check-interactions ───────────────────────────────────────────────────────

def test_check_interactions_missing_field(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    resp = client.post("/check-interactions", json={})
    assert resp.status_code == 400
    assert "No medications" in resp.get_json()["error"]


def test_check_interactions_too_few(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    resp = client.post("/check-interactions", json={"medications": ["Aspirin"]})
    assert resp.status_code == 400
    assert "at least 2" in resp.get_json()["error"]


def test_check_interactions_too_many(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    meds = [f"Drug{i}" for i in range(app_module.MAX_INTERACTION_MEDS + 1)]
    resp = client.post("/check-interactions", json={"medications": meds})
    assert resp.status_code == 400
    assert "fewer" in resp.get_json()["error"]


def test_check_interactions_name_too_long(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    resp = client.post("/check-interactions", json={"medications": ["A" * 81, "Aspirin"]})
    assert resp.status_code == 400
    assert "too long" in resp.get_json()["error"]


def test_check_interactions_known_severe_no_api_key(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "")
    resp = client.post("/check-interactions", json={"medications": ["Warfarin", "Aspirin"]})

    assert resp.status_code == 200
    body = resp.get_json()
    assert body["overall_risk"] == "severe"
    assert body["disclaimer"] is True
    assert any(i["source"] == "known" for i in body["interactions"])


def test_check_interactions_known_match_is_substring_tolerant(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "")
    resp = client.post("/check-interactions", json={"medications": ["Aspirin 75mg", "Coumadin"]})

    body = resp.get_json()
    assert body["overall_risk"] == "severe"


def test_check_interactions_no_known_pair_no_api_key(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "")
    resp = client.post("/check-interactions", json={"medications": ["Vitamin C", "Vitamin D"]})

    body = resp.get_json()
    assert body["overall_risk"] == "none"
    assert body["interactions"] == []


def test_check_interactions_ai_merge_with_known(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    ai_json = json.dumps({
        "interactions": [
            {"drug_a": "Warfarin", "drug_b": "Aspirin", "severity": "mild", "explanation": "AI thinks this is mild"},
            {"drug_a": "Ibuprofen", "drug_b": "Lisinopril", "severity": "moderate", "explanation": "Can reduce blood pressure control"}
        ],
        "summary": "Some interactions found."
    })
    with patch.object(app_module.client.chat.completions, "create",
                       return_value=FakeCompletion(ai_json)):
        resp = client.post("/check-interactions", json={"medications": ["Warfarin", "Aspirin", "Ibuprofen", "Lisinopril"]})

    assert resp.status_code == 200
    body = resp.get_json()
    # The known-interaction table's "severe" verdict for warfarin+aspirin must win
    # over the AI's conflicting "mild" verdict for the same pair.
    warfarin_pair = [i for i in body["interactions"] if {i["drug_a"].lower(), i["drug_b"].lower()} == {"warfarin", "aspirin"}]
    assert len(warfarin_pair) == 1
    assert warfarin_pair[0]["severity"] == "severe"
    assert warfarin_pair[0]["source"] == "known"

    ai_pair = [i for i in body["interactions"] if i["source"] == "ai"]
    assert len(ai_pair) == 1
    assert body["overall_risk"] == "severe"


def test_check_interactions_json_decode_error_falls_back_to_known(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    with patch.object(app_module.client.chat.completions, "create",
                       return_value=FakeCompletion("not valid json {{{")):
        resp = client.post("/check-interactions", json={"medications": ["Warfarin", "Aspirin"]})

    assert resp.status_code == 200
    body = resp.get_json()
    assert body["overall_risk"] == "severe"


def test_check_interactions_generic_exception(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "fake-key")
    with patch.object(app_module.client.chat.completions, "create",
                       side_effect=RuntimeError("groq timeout")):
        resp = client.post("/check-interactions", json={"medications": ["Metformin", "Lisinopril"]})

    assert resp.status_code == 500
    assert "groq timeout" in resp.get_json()["error"]


def test_check_interactions_dedupes_exact_duplicates(client, monkeypatch):
    monkeypatch.setattr(app_module, "GROQ_API_KEY", "")
    # Dedup is exact-string (case-sensitive): "Aspirin" collapses to one entry,
    # "aspirin" (different case) survives as a second, distinct entry — so this
    # still satisfies the >=2 minimum and returns a normal 200.
    resp = client.post("/check-interactions", json={"medications": ["Aspirin", "aspirin", "Aspirin"]})
    assert resp.status_code == 200
    assert resp.get_json()["overall_risk"] == "none"


@pytest.mark.parametrize("severities,expected", [
    ([], "none"),
    (["mild"], "mild"),
    (["mild", "moderate"], "moderate"),
    (["moderate", "severe", "mild"], "severe"),
    (["none", "none"], "none"),
])
def test_compute_overall_risk(severities, expected):
    interactions = [{"severity": s} for s in severities]
    assert app_module.compute_overall_risk(interactions) == expected


def test_sanitize_interaction_invalid_severity_defaults_to_moderate():
    result = app_module.sanitize_interaction({"drug_a": "X", "drug_b": "Y", "severity": "catastrophic", "explanation": "?"})
    assert result["severity"] == "moderate"


def test_check_known_interactions_finds_reverse_order_pair():
    # Order shouldn't matter — b-drug listed first, a-drug listed second
    found = app_module.check_known_interactions(["Aspirin", "Warfarin"])
    assert len(found) == 1
    assert found[0]["severity"] == "severe"


# ── System prompt contract (regression guard for the paracetamol/anxious bug) ──
# chat_with_groq delegates emotion + intent classification entirely to the LLM
# via this prompt (JSON mode), so it can't be unit-tested through a mock the
# way the parsing logic can. This test just locks in the specific guidance
# that fixed the bug, so a future prompt edit can't silently drop it.

def test_system_prompt_instructs_neutral_default_for_emotion():
    prompt = app_module.build_system_prompt()
    assert 'Default to "neutral"' in prompt
    assert "NOT inherently anxious" in prompt


def test_system_prompt_has_medication_questions_capability():
    prompt = app_module.build_system_prompt()
    assert "MEDICATION QUESTIONS" in prompt
    assert "Do NOT pivot to unrelated emotional check-ins" in prompt


def test_system_prompt_restricts_symptom_collection_to_actual_symptoms():
    prompt = app_module.build_system_prompt()
    assert "not just a medication name" in prompt
