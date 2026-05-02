# Heaven's Door Confession Refactor Plan

## Summary

The project has been refactored from a poem-to-song MVP into a confession-to-song
MVP. The architecture stays Clean Architecture shaped: domain models and ports stay
independent, agents remain ABC-based, orchestration is sequential, and MiniMax text
and music integrations remain isolated in infrastructure adapters.

The user submits a burden, badge, pressure, title, or regret they want to lay down.
The workflow turns that confession into two original English folk verses, directs it
toward a 1970s acoustic folk/blues production, arranges an original safe-homage
chorus, and sends prompt + lyrics to MiniMax T2A.

## Architecture

```text
poem2song/
├── pyproject.toml
├── README.md
├── .env.example
├── src/
│   └── poem2song/
│       ├── config/
│       ├── domain/
│       ├── ports/
│       ├── agents/
│       │   ├── base.py
│       │   ├── confessor.py
│       │   ├── music_director.py
│       │   ├── arranger.py
│       │   └── prompts.py
│       ├── application/
│       │   └── orchestrator.py
│       ├── infrastructure/
│       │   └── minimax/
│       └── presentation/
│           └── cli.py
└── tests/
    └── unit/
```

## Core Contracts

- `BurdenConfessionInput`: user-submitted confession text and original language.
- `ConfessionPoem`: confessor output with emotion metadata, burden metaphor, and exactly two `ConfessionVerse` items.
- `MusicDirection`: 1970s folk/blues/acoustic-rock production choices including BPM, mood tags, instrumentation, vocal style, and rationale.
- `ArrangementOutput`: MiniMax prompt plus structured lyric sections; validation requires at least two verses and one chorus.
- `MusicGenerationRequest`: provider-facing prompt + lyrics request, unchanged from the original adapter boundary.

## Agent Workflow

1. `ConfessorAgent` turns the user's confession into two original English verses with 1973 counter-culture melancholy and plainspoken folk imagery.
2. `MusicDirectorAgent` maps the confession poem to a practical MiniMax music direction, favoring 70-90 BPM, acoustic guitar, harmonica or organ, restrained drums, intimate male folk vocal, and analog warmth.
3. `ArrangerAgent` orders the lyrics as verse, chorus, verse, chorus, optionally outro, and writes a safe-homage chorus that evokes knocking, mercy, threshold, and release without copying copyrighted lyrics.
4. `ConfessionToSongOrchestrator` renders the arrangement into tagged lyrics and calls the MiniMax music generator.

## Test Coverage

- Domain validation rejects too-short confessions, invalid verse counts, invalid BPM, and incomplete arrangements.
- Agent tests verify each agent calls the LLM port with the expected response model, prompt payload, and temperature.
- Orchestrator tests verify the sequential flow, progress stage names, and rendered MiniMax lyrics.
- MiniMax adapter tests keep transport, retry, structured JSON, and response normalization coverage.
- CLI tests verify payload construction, JSON output, and adapter cleanup.

## Assumptions

- The refactor intentionally removes old poem-facing public names.
- The product remains CLI-first for this iteration.
- The concept is inspired by 1970s folk/counter-culture aesthetics, not an exact artist imitation.
- The chorus is an original safe homage and does not reproduce the original song's chorus.
