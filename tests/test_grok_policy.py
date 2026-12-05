import json
from pathlib import Path

import pytest
import requests

from twstock_bot.grok_policy import GrokPolicyError, analyze, prepare_event, validate_analysis
from twstock_bot.grok_demo import main

FIXTURES = Path(__file__).resolve().parents[1] / "evaluations" / "policy_cases.json"
CASES = json.loads(FIXTURES.read_text(encoding="utf-8"))
EVENT = CASES[0]["event"]
REFERENCE = CASES[0]["reference_output"]
ENV = {"XAI_API_KEY": "fake-test-key", "XAI_MODEL": "fake-test-model"}


@pytest.mark.parametrize("case", CASES)
def test_reference_evidence(case):
    result = validate_analysis(case["reference_output"], prepare_event(case["event"]))
    assert result["stage"] == case["expected_stage"]


def test_media_not_official():
    assert validate_analysis(REFERENCE, prepare_event(EVENT))["source_kind"] == "media"


@pytest.mark.parametrize("patch", [{"evidence_quote": "不存在的引文"}, {"stage": "invented"},
                                    {"summary_zh_tw": ""}, {"extra": "field"}])
def test_invalid_output(patch):
    with pytest.raises(GrokPolicyError):
        validate_analysis({**REFERENCE, **patch}, prepare_event(EVENT))


def test_requires_explicit_provenance():
    with pytest.raises(GrokPolicyError):
        prepare_event({"title": "test"})


def test_no_credentials_no_network():
    def forbidden(*args, **kwargs):
        pytest.fail("Unexpected network call")
    with pytest.raises(GrokPolicyError):
        analyze(EVENT, post=forbidden, environ={})


def test_request_and_response():
    class Response:
        status_code = 200
        def json(self):
            return {"status": "completed", "model": "fake-test-model",
                    "output": [{"type": "message", "content": [
                        {"type": "output_text", "text": json.dumps(REFERENCE)}]}],
                    "usage": {"input_tokens": 12, "output_tokens": 34}}

    def fake_post(url, **kwargs):
        assert url == "https://api.x.ai/v1/responses"
        assert kwargs["headers"]["Authorization"] == "Bearer fake-test-key"
        assert kwargs["json"]["store"] is False
        assert kwargs["json"]["text"]["format"]["strict"] is True
        assert kwargs["allow_redirects"] is False
        assert "fake-test-key" not in json.dumps(kwargs["json"])
        return Response()

    result = analyze({**EVENT, "private_field": "not sent"}, post=fake_post, environ=ENV)
    assert result["analysis"]["stage"] == "discussion"
    assert result["usage"]["input_tokens"] == 12


def test_timeout_is_sanitized():
    def failed(*args, **kwargs):
        raise requests.Timeout("fake-test-key")
    with pytest.raises(GrokPolicyError) as caught:
        analyze(EVENT, post=failed, environ=ENV)
    assert "fake-test-key" not in str(caught.value)


def test_offline_cli(capsys):
    assert main([str(FIXTURES), "--limit", "4"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["mode"] == "offline_input_preview"
    assert report["scored"] == 0
    assert report["attempted"] == 4


def test_existing_policy_record_uses_text():
    raw = {"title": "消息", "text": "尚未實施", "is_media": False}
    assert prepare_event(raw)["summary"] == "尚未實施"


def test_does_not_send_unlisted_fields():
    result = prepare_event({**EVENT, "url": "private", "chat_id": "private"})
    assert "url" not in result and "chat_id" not in result


def test_invalid_source_type():
    with pytest.raises(GrokPolicyError):
        prepare_event({**EVENT, "summary": 0})


def test_all_fixtures_cover_stages():
    from twstock_bot.grok_policy import STAGES
    assert len(CASES) == 20
    assert {c["expected_stage"] for c in CASES} == set(STAGES)


def test_evaluation_counts_failed_calls(monkeypatch, capsys):
    def fail(event):
        raise GrokPolicyError("simulated failure")
    monkeypatch.setattr("twstock_bot.grok_demo.analyze", fail)
    assert main([str(FIXTURES), "--live", "--limit", "2"]) == 1
    result = json.loads(capsys.readouterr().out)
    assert result["labeled_attempted"] == 2
    assert result["end_to_end_accuracy"] == 0
    assert result["valid_output_rate"] == 0
    assert result["median_latency_ms"] is None
