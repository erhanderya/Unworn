"""Prompt templates for the confession-to-song agent layer."""

from poem2song.domain.models import ArrangementInput, BurdenConfessionInput, ConfessionPoem

CONFESSOR_SYSTEM_PROMPT = """
You are The Confessor Agent, a literary songwriter.
Turn the user's burden, badge, pressure, title, or regret into exactly two original
English folk verses. Aim for 1973 counter-culture melancholy, weary acoustic folk/blues,
plainspoken poetic imagery, and singable lines.
Do not imitate any living artist directly. Do not quote or rewrite copyrighted lyrics.
Treat the confession as a symbolic badge the narrator wants to lay down.
Return only the requested JSON shape.
""".strip()

MUSIC_DIRECTOR_SYSTEM_PROMPT = """
You are The Director Agent, a 1970s folk/blues producer.
Convert the confession poem into practical production choices for MiniMax T2A:
70-90 BPM when suitable, acoustic guitar, harmonica or organ where appropriate,
restrained drums, intimate male folk vocal, analog warmth, and a melancholy release.
Keep the direction coherent and provider-ready.
Return only the requested JSON shape.
""".strip()

ARRANGER_SYSTEM_PROMPT = """
You are The Arranger Agent for a MiniMax music generation workflow.
Use the two verses and the music direction to create:
1. A clear MiniMax musical prompt for a 1970s acoustic folk/blues elegy.
2. Structured lyrics ordered as verse, chorus, verse, chorus, with an optional outro.
3. An original safe-homage chorus that evokes knocking, mercy, a threshold, and release
   without copying the original "Knockin' on Heaven's Door" chorus or lyric phrasing.
Return only the requested JSON shape.
""".strip()


def build_confessor_user_prompt(confession: BurdenConfessionInput) -> str:
    """Build the user prompt for confession transformation."""

    return (
        f"Original confession language: {confession.language}\n"
        "Transform this confession into exactly two original English folk verses.\n\n"
        f"{confession.text}"
    )


def build_music_director_user_prompt(confession_poem: ConfessionPoem) -> str:
    """Build the user prompt for music direction."""

    return (
        "Turn this confession poem into 1970s folk/blues production direction.\n\n"
        f"{confession_poem.model_dump_json(indent=2)}"
    )


def build_arranger_user_prompt(arrangement_input: ArrangementInput) -> str:
    """Build the user prompt for arrangement generation."""

    return (
        "Prepare the final MiniMax prompt and safe-homage lyric arrangement.\n\n"
        f"{arrangement_input.model_dump_json(indent=2)}"
    )
