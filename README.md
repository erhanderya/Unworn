# Unworn

**Unworn** is an interactive AI artwork for the CSE 358 "KNOCK - Design Your Door"
creative project. The repository/package is named `poem2song`, but the artwork's
public title is Unworn. The user writes a burden, badge, title, pressure, or regret
they are ready to lay down. A sequential multi-agent pipeline transforms that
confession into original 1970s-inspired folk lyrics, a production direction, a
structured song arrangement, and finally a generated audio track.

The project is inspired by the historical and emotional world around Bob Dylan's
1973 "Knockin' on Heaven's Door": the dying sheriff in *Pat Garrett & Billy the
Kid*, the exhaustion of authority, the Vietnam-era counterculture, and the image of
a person standing at a threshold between duty and release. The artwork does not
copy the song. It uses the song as a door: a way for each user to ask what role,
badge, or burden they are ready to leave unworn.

![Generated riverbank intro artwork](frontend/assets/Gemini_Generated_Image_i1dmzxi1dmzxi1dm.png)

## Assignment Fit

This repository addresses the three mandatory constraints:

- **At least two AI techniques:** structured LLM generation and text-to-music
  generation are connected in one pipeline. The frontend also uses an AI-generated
  visual asset for the riverbank intro scene.
- **Original code:** the backend, frontend, orchestration, domain models, provider
  ports, streaming API, and tests are custom code in Python and TypeScript.
- **Historical context:** the experience is built around 1973 folk melancholy,
  badge imagery, the Western deathbed context of *Pat Garrett & Billy the Kid*,
  threshold symbolism, and counterculture-era distrust of worn-out authority.

## AI Techniques

1. **Structured LLM generation**
   - Provider/model: MiniMax text model, configured as `MiniMax-M2.7` by default.
   - Role: transforms the user confession into two original English folk verses,
     derives emotional metadata, chooses musical direction, and prepares a safe
     homage arrangement.

2. **Generative music**
   - Provider/model: MiniMax music model, configured as `music-2.6` by default.
   - Role: receives the final prompt and lyrics, then returns a generated audio URL
     or task id.

3. **AI-generated visual asset**
   - Asset: `frontend/assets/Gemini_Generated_Image_i1dmzxi1dmzxi1dm.png`.
   - Role: establishes the riverbank, badge, dusk, and farewell atmosphere before
     the user begins the confession.

The LLM pipeline is not a separate collection of prompts. Each stage produces a
typed output that becomes the next stage's input. The music generator receives the
final arranged prompt and lyrics, so the second technique depends directly on the
semantic work of the first.

## Technical Architecture

```mermaid
flowchart LR
    User["User confession"] --> Frontend["React web experience"]
    Frontend --> SSE["FastAPI SSE endpoint"]
    SSE --> Orchestrator["ConfessionToSongOrchestrator"]
    Orchestrator --> Confessor["ConfessorAgent: verses + emotion"]
    Confessor --> Director["MusicDirectorAgent: tempo + sound"]
    Director --> Arranger["ArrangerAgent: structure + prompt"]
    Arranger --> Music["MiniMaxMusicService"]
    Music --> Result["Audio URL / task id"]
    Result --> Frontend
```

The code follows a Clean Architecture shape:

- `src/poem2song/domain`: Pydantic domain models and validation rules.
- `src/poem2song/ports`: interfaces for LLM and music generation services.
- `src/poem2song/agents`: confessor, music director, and arranger agents.
- `src/poem2song/application`: the sequential orchestration workflow.
- `src/poem2song/infrastructure/minimax`: MiniMax API adapters.
- `src/poem2song/presentation`: CLI and FastAPI web surfaces.
- `frontend/src`: React/Vite interface with streamed progress and playback UI.
- `tests/unit`: backend unit tests for models, agents, adapters, web, CLI, and orchestration.

## User Experience

The web artwork has four scenes:

1. **Intro:** a generated riverbank image, falling badge motif, and short historical
   bridge into the 1973 context.
2. **Altar:** the user writes the burden they want to leave behind.
3. **Purgatory:** the backend streams agent progress and lyric lines as server-sent
   events.
4. **Absolution:** the final audio can be played or downloaded, with the lyric sheet
   scrolling beside it.

## Screenshots

Intro sequence:

![Unworn intro lyric scene](readme-asset/intro-1.png)

![Unworn falling badge scene](readme-asset/intro-2.png)

![Unworn historical bridge scene](readme-asset/intro-3.png)

![Unworn threshold question scene](readme-asset/intro-4.png)

Confession input:

![Unworn confession typing screen](readme-asset/typing.png)

Generation waiting state:

![Unworn waiting and lyric streaming screen](readme-asset/waiting.png)

Final result:

![Unworn generated song result screen](readme-asset/result.png)

## Installation

Requirements:

- Python 3.10+
- Node.js 18+
- MiniMax API credentials

Create and activate a Python virtual environment, then install the backend:

```bash
pip install -e .[dev]
```

Install the frontend dependencies:

```bash
cd frontend
npm install
```

Copy the environment template:

```bash
copy .env.example .env
```

Fill in the required provider values:

```env
MINIMAX_API_KEY=your_minimax_api_key
MINIMAX_GROUP_ID=your_minimax_group_id
MINIMAX_BASE_URL=https://api.minimax.io
```

Optional frontend API configuration:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

If `VITE_API_BASE_URL` is not set, the frontend sends requests to the same origin.

## Running The Project

Start the backend API:

```bash
uvicorn poem2song.presentation.web:app --reload --host 127.0.0.1 --port 8000
```

Start the frontend in another terminal:

```bash
cd frontend
npm run dev
```

Open the Vite URL shown in the terminal, usually:

```text
http://127.0.0.1:5173
```

You can also run the CLI version:

```bash
poem2song "I want to lay down the badge of always being the strong one." --language en --pretty
```

or:

```bash
py -3 -m poem2song "I want to lay down the badge of always being the strong one." --language en --pretty
```

## API Overview

Health check:

```http
GET /health
```

Streaming confession workflow:

```http
POST /api/confessions/stream
Content-Type: application/json

{
  "text": "I want to lay down the badge of always being the strong one.",
  "language": "en"
}
```

The endpoint returns server-sent events such as:

- `stage_started`
- `stage_completed`
- `lyric_line`
- `music_started`
- `completed`
- `error`

## Example Output

A successful result is normalized into this shape:

```json
{
  "audio_url": "https://provider.example/generated-song.mp3",
  "task_id": "optional-provider-task-id",
  "provider_response": {}
}
```

During streaming, individual lyric lines appear before the final song is ready, so
the user can watch the confession become a lyric sheet step by step.

## Testing And Quality

Run backend tests:

```bash
pytest
```

Run frontend tests:

```bash
cd frontend
npm test
```

Run frontend build checks:

```bash
cd frontend
npm run build
```

The current test suite covers:

- domain validation for confession, lyric, direction, and arrangement models
- agent calls and structured output contracts
- orchestration order and progress reporting
- MiniMax adapter error handling and response normalization
- CLI behavior
- FastAPI streaming behavior
- React rendering and streaming client parsing

## Academic Integrity And Attribution

Generative AI is used intentionally and transparently:

- MiniMax text generation for structured lyric, direction, and arrangement stages.
- MiniMax music generation for final audio creation.
- Gemini-generated visual artwork for the riverbank intro asset.

The creative concept, architecture, orchestration code, frontend experience, tests,
and project framing are authored in this repository. Any future external datasets,
assets, samples, or copied code should be listed here with source links and license
notes before submission.

## Artist's Manifesto Note

The required 1,500-3,000 word manifesto should accompany this repository as a
separate document. It should explain why this project became an interactive
confession-to-song experience, how AI functions as both tool and mirror, which
historical elements of the 1973 song context shaped the work, and what "knocking on
heaven's door" means personally for the author or team.
