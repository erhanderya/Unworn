# poem2song

`poem2song` is a Python MVP that turns a user's burden, badge, pressure, title,
or regret into a 1970s acoustic folk elegy through a sequential multi-agent workflow.

## Current scope

The repository currently includes:

- typed application settings backed by environment variables
- domain models for burden confessions, two-verse lyric poems, music direction, and arrangements
- ABC-based agents for confession, production direction, and arrangement
- MiniMax-backed structured LLM and music generation adapters
- a CLI entrypoint wired to the sequential workflow
- unit tests for validation, agents, adapters, CLI, and orchestration

## Concept

The user writes something they want to lay down: a burden, badge, pressure, title,
or regret. The agents transform that confession into two original English folk
verses, choose a 1970s folk/blues/acoustic-rock production direction, then arrange
the song with an original safe-homage chorus that evokes knocking, mercy, threshold,
and release without copying copyrighted lyrics.

## Agent workflow

1. `ConfessorAgent`: turns the confession into exactly two English folk verses.
2. `MusicDirectorAgent`: chooses BPM, instrumentation, mood, and vocal direction.
3. `ArrangerAgent`: inserts the safe-homage chorus and prepares MiniMax prompt + lyrics.

## Getting started

1. Create a virtual environment.
2. Install the package with development dependencies:

```bash
pip install -e .[dev]
```

3. Copy `.env.example` to `.env` and fill in provider credentials when available.
4. Run the test suite:

```bash
pytest
```

5. Try the CLI:

```bash
py -3 -m poem2song "I want to lay down the badge of always being the strong one." --pretty
```

## Roadmap status

The CLI-first MVP slices are in place:

1. MiniMax-backed provider adapters
2. the three confession-to-song agents and orchestration workflow
3. typed settings, validation, and unit tests
