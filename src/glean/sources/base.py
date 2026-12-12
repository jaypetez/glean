from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING, Any, ClassVar, Protocol, runtime_checkable

if TYPE_CHECKING:
    import httpx

    from glean.state.store import StateStore


@dataclass(frozen=True, slots=True)
class Item:
    """One piece of content surfaced by a Source."""

    # AGENT: Item is FROZEN. Use dataclasses.replace() to "modify" — never mutate fields.
    canonical_url: str
    title: str
    body: str = ""
    summary: str | None = None
    source_type: str = ""
    source_name: str = ""
    published_at: datetime | None = None
    score: float | None = None
    raw: dict[str, Any] = field(default_factory=dict)

    llm_summary: str | None = None
    relevance: float | None = None
    # Per-source LLM routing key set by Runner._fetch_all when source has llm: override.
    # Format: "provider:model:base_url" matching Runner._llm_cache keys.
    llm_key: str | None = None
    embedding: bytes | None = None  # FP16-packed semantic embedding for the item text
    # Structured-extraction output from apply_skill stage.
    # Maps a skill's output_schema field names to their extracted values.
    structured: dict[str, Any] = field(default_factory=dict)
    # Stable identity supplied by a source whose links can change between fetches.
    source_id: str | None = None


@dataclass(slots=True)
class FetchContext:
    feed_name: str
    http: httpx.AsyncClient
    state: StateStore
    since: datetime | None = None


@runtime_checkable
class Source(Protocol):
    type: ClassVar[str]

    async def fetch(self, ctx: FetchContext) -> list[Item]:
        pass
