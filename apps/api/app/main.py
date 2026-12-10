"""Local FastAPI entry point for the synthetic, read-only knowledge base."""

from collections.abc import Iterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from time import monotonic
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, Field

from app.application.delivery.sse import answer_delta_chunks
from app.application.knowledge_chat import PUBLIC_KB, answer_question, load_public_planner
from app.domain.evidence.citation_mapper import CitationProjection, canonical_citations_from_evidence
from app.schemas.events import AnswerDeltaEvent, CitationsEvent, DoneEvent, StartEvent, sse


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    message: str = Field(min_length=1, max_length=16_000)
    kb_id: str = Field(default=PUBLIC_KB, min_length=1, max_length=128)
    session_id: str = Field(default="default", min_length=1, max_length=128)
    stream: bool = True


class ChatResponse(BaseModel):
    request_id: str
    route: Literal["doc"] = "doc"
    answer: str
    citations: list[CitationProjection]


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.planner = load_public_planner()
    yield


app = FastAPI(title="知识库问答（合成演示）", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://trade-desk-rag-lab-261210.shuker001.chatgpt.site"],
    allow_methods=["POST"],
    allow_headers=["Content-Type"],
)


@app.post("/api/chat", response_model=ChatResponse, responses={
    200: {"content": {"text/event-stream": {"schema": {"type": "string"}}}},
})
def chat(body: ChatRequest, request: Request):
    if body.kb_id != PUBLIC_KB:
        raise HTTPException(status_code=403, detail="此演示仅开放合成知识库。")
    started = monotonic()
    request_id = uuid4().hex
    result = answer_question(request.app.state.planner, body.message)
    response = ChatResponse(
        request_id=request_id,
        answer=result.answer,
        citations=canonical_citations_from_evidence(result.evidence.items),
    )
    if not body.stream:
        return response

    def event_frames() -> Iterator[str]:
        yield sse(StartEvent(request_id=request_id, session_id=body.session_id,
                             timestamp=datetime.now(UTC).isoformat()))
        for chunk in answer_delta_chunks(response.answer):
            yield sse(AnswerDeltaEvent(content=chunk))
        yield sse(CitationsEvent(items=response.citations))
        yield sse(DoneEvent(request_id=request_id, latency_ms=int((monotonic() - started) * 1000)))

    return StreamingResponse(event_frames(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})
