import json
from pathlib import Path
from socket import socket

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as http:
        yield http


def test_grounded_answers_point_back_to_the_public_paragraphs(client, monkeypatch):
    def offline(*args, **kwargs):
        pytest.fail("Document retrieval and answering must run offline")

    monkeypatch.setattr(socket, "connect", offline)
    sample = Path(__file__).resolve().parents[3] / "web/showcase/trade-sample.json"
    data = json.loads(sample.read_text(encoding="utf-8"))
    docs = {doc["id"]: doc for doc in data["documents"]}
    questions = [(q["question"], q["docId"], q["paragraph"] + 1) for q in data["questions"]]
    questions.append(("预计到港日期", "KB-02", 1))
    for message, expected_file, paragraph in questions:
        response = client.post("/api/chat", json={"message": message, "stream": False})
        assert response.status_code == 200
        result = response.json()
        citations = result["citations"]
        assert 1 <= len(citations) <= 3
        assert (citations[0]["file_id"], citations[0]["source_span"]) == (expected_file, f"第 {paragraph} 段")
        excerpts = []
        for index, citation in enumerate(citations, 1):
            doc = docs[citation["file_id"]]
            number = int(citation["source_span"].split()[1])
            excerpt = doc["paragraphs"][number - 1]
            assert citation["file_name"] == doc["title"]
            assert citation["citation_id"] == f"c{index}"
            assert citation["preview_text"] == excerpt
            excerpts.append(excerpt)
        assert result["answer"].splitlines()[1:] == ["- " + excerpt for excerpt in excerpts]


@pytest.mark.parametrize("message", ["运输延误怎么处理？", "quasarxylophone"])
def test_stream_and_json_share_the_answer_and_citations(client, message):
    expected = client.post("/api/chat", json={"message": message, "stream": False}).json()
    streamed = client.post("/api/chat", json={"message": message, "session_id": "sample-session"})
    assert streamed.status_code == 200
    assert streamed.headers["content-type"].startswith("text/event-stream")
    events = []
    for frame in streamed.text.strip().split("\n\n"):
        name, data = frame.splitlines()
        event = json.loads(data.removeprefix("data: "))
        assert name == "event: " + event["type"]
        events.append(event)
    assert events[0]["type"] == "start" and events[-1]["type"] == "done"
    assert events[0]["request_id"] == events[-1]["request_id"]
    assert events[0]["session_id"] == "sample-session"
    assert all(e["type"] == "answer_delta" for e in events[1:-2])
    assert "".join(e["content"] for e in events[1:-2]) == expected["answer"]
    assert events[-2] == {"type": "citations", "items": expected["citations"]}
    if message == "quasarxylophone":
        assert expected["answer"] == "未在知识库中找到相关信息。"
        assert expected["citations"] == []


@pytest.mark.parametrize(("payload", "status"), [
    ({"message": "   "}, 422),
    ({"message": "x" * 16_001}, 422),
    ({"message": "物流", "collection_name": "elsewhere"}, 422),
    ({"message": "物流", "kb_id": "unavailable"}, 403),
])
def test_only_valid_questions_for_the_public_kb_are_accepted(client, payload, status):
    assert client.post("/api/chat", json=payload).status_code == status


def test_browser_preflight_for_the_showcase_origin(client):
    origin = "https://trade-desk-rag-lab-261210.shuker001.chatgpt.site"
    headers = {"Origin": origin, "Access-Control-Request-Method": "POST",
               "Access-Control-Request-Headers": "content-type"}
    allowed = client.options("/api/chat", headers=headers)
    assert allowed.headers["access-control-allow-origin"] == origin
    assert "access-control-allow-credentials" not in allowed.headers
    other = client.options("/api/chat", headers={**headers, "Origin": "https://example.invalid"})
    assert "access-control-allow-origin" not in other.headers
