"""Document-only projection from the original evidence citation mapper."""

from collections.abc import Sequence
from typing import Literal

from pydantic import BaseModel, ConfigDict, model_serializer

from app.domain.retrieval.evidence import EvidenceItem

_PREVIEW_LIMIT = 160


class CitationProjection(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    citation_id: str
    source_type: Literal["table_fact", "chunk", "db_row"]
    file_id: str | None = None
    file_name: str | None = None
    page: int | None = None
    table_id: str | None = None
    score: float | None = None
    source_span: str | None = None
    preview_text: str | None = None
    shipment_number: str | None = None

    @model_serializer(mode="wrap")
    def _compatible_dump(self, handler):
        data = handler(self)
        if self.shipment_number is None:
            data.pop("shipment_number", None)
        return data


def canonical_citations_from_evidence(
    items: Sequence[EvidenceItem],
) -> list[CitationProjection]:
    """Legacy RAG projection routed through the canonical document mapper."""

    return _canonical_document_citations(items)


def _canonical_document_citations(
    items: Sequence[EvidenceItem],
) -> list[CitationProjection]:
    return [
        CitationProjection(
            citation_id=f"c{index}",
            source_type=item.source_type,
            file_id=item.file_id or None,
            file_name=item.file_name,
            page=item.page,
            table_id=item.table_id,
            source_span=item.source_span,
            score=(round(item.score, 4)),
            preview_text=_preview(item.text),
        )
        for index, item in enumerate(items, start=1)
    ]


def _preview(text: str) -> str:
    return " ".join(str(text or "").split())[:_PREVIEW_LIMIT]
