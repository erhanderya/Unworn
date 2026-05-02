"""FastAPI web surface for the confession-to-song workflow."""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import suppress
from typing import Any

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from poem2song.application.orchestrator import ProgressReporter
from poem2song.config import Settings, get_settings
from poem2song.domain.exceptions import Poem2SongError
from poem2song.domain.models import (
    ArrangementOutput,
    BurdenConfessionInput,
    MusicGenerationResult,
)
from poem2song.infrastructure.minimax import MiniMaxLlmService, MiniMaxMusicService
from poem2song.presentation.cli import build_orchestrator

SsePayload = dict[str, Any]
SseItem = tuple[str, SsePayload] | None
WorkflowRunner = Callable[
    [BurdenConfessionInput, ProgressReporter],
    Awaitable[MusicGenerationResult],
]


def create_app() -> FastAPI:
    """Create the FastAPI application."""

    app = FastAPI(title="poem2song", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ],
        allow_credentials=False,
        allow_methods=["POST", "OPTIONS"],
        allow_headers=["*"],
    )

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/api/confessions/stream")
    async def stream_confession(
        confession: BurdenConfessionInput,
        runner: WorkflowRunner = Depends(get_workflow_runner),
    ) -> StreamingResponse:
        return StreamingResponse(
            _stream_workflow(confession, runner),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )

    return app


def get_workflow_runner() -> WorkflowRunner:
    """Return the production workflow runner dependency."""

    return _run_minimax_workflow


async def _run_minimax_workflow(
    confession: BurdenConfessionInput,
    progress_reporter: ProgressReporter,
) -> MusicGenerationResult:
    settings = get_settings()
    llm_service: MiniMaxLlmService | None = None
    music_service: MiniMaxMusicService | None = None

    try:
        llm_service = MiniMaxLlmService(settings)
        music_service = MiniMaxMusicService(settings)
        orchestrator = build_orchestrator(
            settings,
            llm_service=llm_service,
            music_service=music_service,
            progress_reporter=progress_reporter,
        )
        return await orchestrator.generate_song(confession)
    finally:
        if music_service is not None:
            await music_service.aclose()
        if llm_service is not None:
            await llm_service.aclose()


async def _stream_workflow(
    confession: BurdenConfessionInput,
    runner: WorkflowRunner,
) -> AsyncIterator[str]:
    queue: asyncio.Queue[SseItem] = asyncio.Queue()

    def enqueue(event_type: str, payload: SsePayload) -> None:
        queue.put_nowait((event_type, payload))

    def report_progress(stage: str, status: str, payload: BaseModel | None) -> None:
        payload_type = type(payload).__name__ if payload is not None else None
        event_type = f"stage_{status}"
        event_payload: SsePayload = {
            "stage": stage,
            "status": status,
            "payload_type": payload_type,
        }
        if payload is not None:
            event_payload["payload"] = payload.model_dump(mode="json")

        enqueue(event_type, event_payload)
        if stage == "music_generator" and status == "started":
            enqueue("music_started", {"stage": stage})
        if stage == "arranger" and status == "completed" and isinstance(
            payload,
            ArrangementOutput,
        ):
            _enqueue_lyric_lines(enqueue, payload)

    async def run_workflow() -> None:
        try:
            result = await runner(confession, report_progress)
            enqueue("completed", result.model_dump(mode="json"))
        except Poem2SongError as exc:
            enqueue("error", {"message": str(exc), "kind": type(exc).__name__})
        except Exception:
            enqueue(
                "error",
                {
                    "message": "The confession could not be transformed right now.",
                    "kind": "UnexpectedError",
                },
            )
        finally:
            queue.put_nowait(None)

    task = asyncio.create_task(run_workflow())
    try:
        while True:
            item = await queue.get()
            if item is None:
                break
            event_type, payload = item
            yield _format_sse(event_type, payload)
    finally:
        if not task.done():
            task.cancel()
            with suppress(asyncio.CancelledError):
                await task


def _enqueue_lyric_lines(
    enqueue: Callable[[str, SsePayload], None],
    arrangement: ArrangementOutput,
) -> None:
    order = 1
    for section_index, section in enumerate(arrangement.structured_lyrics):
        for raw_line in section.lyrics.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            enqueue(
                "lyric_line",
                {
                    "order": order,
                    "section_index": section_index,
                    "section_type": section.section_type.value,
                    "line": line,
                },
            )
            order += 1


def _format_sse(event_type: str, payload: SsePayload) -> str:
    data = json.dumps(payload, ensure_ascii=False)
    return f"event: {event_type}\ndata: {data}\n\n"


app = create_app()
