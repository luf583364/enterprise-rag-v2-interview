"""Wire events used by the public document-answer path."""

import json
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field

from app.domain.evidence.citation_mapper import CitationProjection


class EventType(str, Enum):
    start = "start"
    answer_delta = "answer_delta"
    citations = "citations"
    done = "done"


class StartEvent(BaseModel):
    type: Literal[EventType.start] = EventType.start
    request_id: str
    session_id: str
    timestamp: str


class AnswerDeltaEvent(BaseModel):
    type: Literal[EventType.answer_delta] = EventType.answer_delta
    content: str


class CitationsEvent(BaseModel):
    type: Literal[EventType.citations] = EventType.citations
    items: list[CitationProjection] = Field(default_factory=list)


class DoneEvent(BaseModel):
    type: Literal[EventType.done] = EventType.done
    request_id: str
    latency_ms: int
    message_id: str | None = None


def sse(event: BaseModel) -> str:
    """Serialize a pydantic event model into an SSE block (`event:`/`data:` + blank line)."""
    etype = getattr(event, "type")
    etype = etype.value if isinstance(etype, EventType) else str(etype)
    data = json.dumps(event.model_dump(mode="json", exclude_none=isinstance(event, DoneEvent)), ensure_ascii=False)
    return f"event: {etype}\ndata: {data}\n\n"
