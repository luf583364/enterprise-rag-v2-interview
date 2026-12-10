"""Offline wiring of the original document retrieval and extractive answer path."""

import json
from pathlib import Path

from pydantic import BaseModel

from app.domain.generation.generator import ExtractiveGenerator
from app.domain.generation.grounded_prompt import build_grounded_prompt
from app.domain.retrieval.evidence import EvidencePack
from app.domain.retrieval.planner import RetrievalPlanner
from app.domain.retrieval.vector_store_port import VectorRecord
from app.domain.table_facts.repository import InMemoryTableFactRepository
from app.infrastructure.vector.memory_store import InMemoryVectorStore

PUBLIC_KB = "demo-trade"
_SAMPLE = Path(__file__).resolve().parents[3] / "web/showcase/trade-sample.json"
_ANSWER_ITEMS = 3


def load_public_planner() -> RetrievalPlanner:
    documents = json.loads(_SAMPLE.read_text(encoding="utf-8"))["documents"]
    readable = frozenset((PUBLIC_KB, doc["id"]) for doc in documents)
    records = [
        VectorRecord(
            id=f"{doc['id']}-{number}",
            text=paragraph,
            metadata={
                "kb_id": PUBLIC_KB,
                "file_id": doc["id"],
                "file_name": doc["title"],
                "source_span": f"第 {number} 段",
                "enabled": True,
            },
        )
        for doc in documents
        for number, paragraph in enumerate(doc["paragraphs"], start=1)
    ]
    store = InMemoryVectorStore()
    store.upsert(PUBLIC_KB, records)
    return RetrievalPlanner(
        InMemoryTableFactRepository(),
        store,
        collection=PUBLIC_KB,
        is_file_enabled=lambda kb_id, file_id: (kb_id, file_id) in readable,
    )


class DocumentAnswer(BaseModel):
    answer: str
    evidence: EvidencePack


def answer_question(planner: RetrievalPlanner, message: str) -> DocumentAnswer:
    pack = planner.plan(message, PUBLIC_KB, top_k=_ANSWER_ITEMS)
    generator = ExtractiveGenerator(max_items=_ANSWER_ITEMS)
    prompt = build_grounded_prompt(message, pack) if pack.items else ""
    return DocumentAnswer(answer=generator.generate(prompt, pack), evidence=pack)
