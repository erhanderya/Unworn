"""Minimal CLI surface for the confession-to-song MVP."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from collections.abc import Sequence
from typing import Any

from pydantic import BaseModel, ValidationError

from poem2song.agents import ArrangerAgent, ConfessorAgent, MusicDirectorAgent
from poem2song.application import ConfessionToSongOrchestrator
from poem2song.config import Settings, get_settings
from poem2song.domain.exceptions import Poem2SongError
from poem2song.domain.models import BurdenConfessionInput
from poem2song.infrastructure.minimax import MiniMaxLlmService, MiniMaxMusicService
from poem2song.ports.llm_service import LlmService
from poem2song.ports.music_generator_service import MusicGeneratorService


def build_parser() -> argparse.ArgumentParser:
    """Build the root CLI parser."""

    parser = argparse.ArgumentParser(
        prog="poem2song",
        description=(
            "Turn a burden, badge, or confession into a 1970s folk elegy through "
            "the MVP workflow."
        ),
    )
    parser.add_argument(
        "confession",
        help="The burden, badge, pressure, title, or regret to transform into a song.",
    )
    parser.add_argument(
        "--language",
        default="tr",
        help="Language code for the submitted confession. Defaults to 'tr'.",
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print the resulting JSON payload.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI."""

    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        payload = BurdenConfessionInput(text=args.confession, language=args.language)
    except ValidationError as exc:
        parser.exit(status=2, message=f"{exc}\n")

    try:
        return asyncio.run(run_cli(payload, pretty=args.pretty))
    except Poem2SongError as exc:
        parser.exit(status=1, message=f"{exc}\n")


async def run_cli(payload: BurdenConfessionInput, *, pretty: bool = False) -> int:
    """Run the orchestrator-backed CLI workflow."""

    settings = get_settings()
    llm_service = MiniMaxLlmService(settings)
    music_service = MiniMaxMusicService(settings)

    try:
        orchestrator = build_orchestrator(
            settings,
            llm_service=llm_service,
            music_service=music_service,
            progress_reporter=_print_progress,
        )
        result = await orchestrator.generate_song(payload)
    finally:
        await _close_if_possible(music_service)
        await _close_if_possible(llm_service)

    indent = 2 if pretty else None
    print(json.dumps(result.model_dump(), ensure_ascii=False, indent=indent))
    return 0


def build_orchestrator(
    settings: Settings,
    *,
    llm_service: LlmService,
    music_service: MusicGeneratorService,
    progress_reporter: Any | None = None,
) -> ConfessionToSongOrchestrator:
    """Build the concrete application workflow."""

    return ConfessionToSongOrchestrator(
        confessor=ConfessorAgent(
            llm_service,
            model=settings.confessor_model,
        ),
        music_director=MusicDirectorAgent(
            llm_service,
            model=settings.music_director_model,
        ),
        arranger=ArrangerAgent(
            llm_service,
            model=settings.arranger_model,
        ),
        music_generator=music_service,
        progress_reporter=progress_reporter,
    )


async def _close_if_possible(resource: Any) -> None:
    """Close adapter resources when they expose an async close method."""

    close_method = getattr(resource, "aclose", None)
    if callable(close_method):
        await close_method()


def _print_progress(stage: str, status: str, payload: BaseModel | None) -> None:
    """Print step-by-step workflow updates to the terminal."""

    stage_titles = {
        "confessor": "ConfessorAgent",
        "director": "MusicDirectorAgent",
        "arranger": "ArrangerAgent",
        "music_generator": "MiniMaxMusicService",
    }
    status_titles = {
        "started": "started",
        "completed": "completed",
    }

    title = stage_titles.get(stage, stage)
    state = status_titles.get(status, status)
    print(f"[{title}] {state}", file=sys.stderr)
    if payload is not None:
        print(payload.model_dump_json(indent=2), file=sys.stderr)
