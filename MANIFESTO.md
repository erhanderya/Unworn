# Unworn: Artist's Manifesto

## What It Means To Be Unworn

We named the application **Unworn** because the project is about the strange weight
of things that are not physically heavy. A badge, a title, a role, a duty, a mask, a
reputation, a promise, a version of yourself that other people recognize before they
recognize you: these can all be worn. Sometimes they protect us. Sometimes they give
us direction. Sometimes they help us survive. But there are moments when what once
gave us shape begins to press too tightly against the body.

Unworn does not mean "never worn." That would be too clean and too innocent. For us,
Unworn means something that has been worn long enough to leave a mark, and is now
being removed. It is the jacket on the back of a chair after a long night. It is the
badge placed on a table because the hand can no longer hold it. It is the role that
still knows your shape, but no longer owns you.

The project begins with a confession. The user writes something they are ready to lay
down: a burden, pressure, regret, badge, title, or identity. The system then carries
that confession through a sequence of generative AI agents. First it becomes a short
folk poem. Then it becomes a musical direction. Then it becomes an arrangement and a
song prompt. Finally, it becomes generated music. The artwork is not only the final
audio. The artwork is the process of removal.

## Why This Medium?

We chose an interactive web experience because the idea of a door needs participation.
A painting could show a door. A film could tell a story about a door. But an
interactive experience can ask the visitor to stand in front of one. That was
important to us. The assignment, "KNOCK - Design Your Door," did not feel like a
request for a technical demo. It felt like an invitation to create a threshold.

Unworn asks the user to enter the work through their own sentence. This makes the
experience personal without requiring a long autobiography. The user does not need to
write beautifully. They only need to write honestly enough for the system to begin.
That decision shaped the entire project. We did not want a tool that simply says,
"type a prompt and receive a song." We wanted something closer to a small digital
ritual: arrive, confess, wait, listen, and leave a little lighter.

The web medium also lets us combine image, motion, text, audio, and time. The user
first enters a dark riverbank atmosphere, then writes on an altar-like screen, then
watches the lyric lines arrive gradually while the backend agents work, and finally
reaches the playback scene. Each stage is part of the meaning. The waiting screen is
not just a loading state; it is a place between the old role and the new silence after
release.

This is why we designed the interface as a sequence of scenes rather than a normal
dashboard. A dashboard would make the project feel like a productivity app. Unworn is
not about productivity. It is about transition. The interface uses analog warmth,
dim light, paper, tape, river imagery, and the falling badge motif because the user
should feel that they are entering a symbolic room, not filling out a form for a
machine.

## What Caught Us

The line that caught us was "Mama, take this badge off of me." In the original
historical context, Bob Dylan wrote "Knockin' on Heaven's Door" for Sam Peckinpah's
1973 film *Pat Garrett & Billy the Kid*. The song belongs to a scene of death, but
what interested us most was not death alone. It was exhaustion. The badge is a small
object, but it carries authority, duty, violence, masculinity, public identity, and
the expectation to keep going. When the dying sheriff wants the badge removed, he is
not only losing a job. He is leaving a version of himself.

That image felt surprisingly modern. Most people are not sheriffs in a Western, but
many people carry invisible badges. A student can wear the badge of achievement. A
friend can wear the badge of always being available. A child can wear the badge of
never disappointing the family. A person can wear the badge of being strong, calm,
funny, successful, unhurt, useful, ambitious, or impossible to break. These badges
can look honorable from the outside while becoming unbearable from the inside.

This is where the name Unworn became central. The project asks what happens when a
person stops performing the role that has become their costume. It does not say that
responsibility is meaningless or that identity is false. It says that every worn thing
needs to be questioned eventually. What began as protection can become armor. What
began as armor can become a cage.

The song's 1973 context deepened this idea. The early 1970s carried the shadow of the
Vietnam War, distrust of official authority, the fading of certain heroic myths, and
the counterculture's search for more honest forms of life. Dylan's work often lives
in that unstable territory between mask and truth, myth and confession, old stories
and new disillusionment. We wanted Unworn to carry that atmosphere structurally, not
only as a reference in a paragraph. The work is not decorated with history; it is
organized around the feeling that old roles can become impossible to keep wearing.

## AI As A Mirror And A Studio

In this project, AI is not a replacement for the artist. It is also not just a button
that produces content. We used AI as both a mirror and a studio. It is a mirror
because it receives the user's confession and reflects it back in another form. It is
a studio because it does not reflect passively; it stages, arranges, scores, and
records.

The pipeline uses multiple generative AI techniques. The first is structured LLM
generation. The confession is passed through agents that each have a specific
creative role. The ConfessorAgent turns the confession into two original English folk
verses. The MusicDirectorAgent interprets those verses as sound: tempo, mood,
instrumentation, vocal direction, and production style. The ArrangerAgent builds the
song structure and prepares a safe homage that evokes threshold, mercy, knocking,
release, and weariness without copying Dylan's lyrics. The second major technique is
text-to-music generation through MiniMax, which turns the final prompt and lyrics into
audio.

The important part is that these techniques are connected. The music generator does
not receive a random prompt. It receives the result of an interpretive chain. Each AI
stage narrows and transforms the previous one. The user's original sentence remains
the seed, but it passes through emotional reading, poetic shaping, musical direction,
and sonic generation. The final output is therefore not the product of one prompt. It
is the product of a designed passage.

We also used an AI-generated visual asset for the riverbank intro. This image is not
the center of the project, but it helps establish the world before any text is typed.
It gives the user a place to arrive. The riverbank matters because water suggests
crossing, memory, and departure. The badge falling near that river becomes the first
visual statement of the project: something worn is being released.

We tried to avoid treating AI as an all-knowing emotional authority. Unworn does not
diagnose the user. It does not claim to heal them. It does not pretend that a song can
solve a life. Instead, it creates a symbolic return. The user's sentence comes back as
lyrics and sound. That return may make the burden easier to see. Sometimes seeing the
shape of a burden is the first way to stop wearing it unconsciously.

## Our Door

For us, "knocking on heaven's door" is not only about the final boundary between life
and death. It is also about smaller thresholds: the end of a role, the end of a season,
the end of pretending that something does not hurt. A person can knock on a door when
they are about to become different. Sometimes that difference is dramatic. Sometimes
it is quiet. Sometimes it is simply the decision to stop calling exhaustion a virtue.

As students, we recognized this personally. Academic life often gives people badges.
You become the person who delivers, the person who figures it out, the person who
keeps up, the person who has to prove that they deserve to be here. These roles can
motivate you, but they can also make you forget that you are allowed to be unfinished.
While building this project, we were also negotiating our own badges: technical
competence, creativity, deadlines, presentation, and the desire to make something that
felt meaningful rather than merely functional.

Unworn became our way of answering the assignment honestly. We did not want to make a
project that only demonstrated API usage. We wanted the technical architecture to
serve a human question. The backend agents, streaming interface, frontend scenes, and
generated music all point toward the same movement: a burden is named, transformed,
heard, and placed outside the self for a moment.

The door in our project is not a promise of paradise. It is a threshold of self
recognition. What is behind it depends on the person who writes the confession. The
application does not decide what the user should leave behind. It only asks the
question and creates a form in which the answer can be heard.

## Artistic And Technical Craft

We wanted the artwork to feel complete rather than assembled from separate technical
features. The frontend scenes are designed to match the backend pipeline. The user's
confession enters the system. The agents begin their work. Progress arrives through
server-sent events. Lyric lines appear before the final song is ready. At the end,
the audio player and lyric scroll create a listening space. This alignment between
interface and architecture is one of the central craft decisions of the project.

The visual language avoids a futuristic AI aesthetic because that would weaken the
historical connection. Instead, the interface leans into 1970s folk atmosphere:
analog tape, dim lamps, soft grain, paper, smoke-like lyric motion, and the emotional
color of acoustic music. These choices are not meant to imitate the past literally.
They are meant to carry the feeling of a worn era, an era suspicious of polished
authority and hungry for plainspoken truth.

The code is organized around separation of concerns. Domain models define the
contracts. Ports isolate the AI services. Agents define the creative steps. The
orchestrator controls the sequence. The FastAPI layer streams the process to the
frontend. The React interface turns that stream into an experience. This structure
matters because the artwork depends on the pipeline being understandable. If we are
using AI creatively, we also need to be transparent about where and how it enters the
work.

## Team Contributions

This project was created by two students:

- **Mehmet Erhan Derya - 20230808061:** UI design, frontend experience, scene flow,
  visual atmosphere, user interaction, and agent integration.
- **Kenan Akar - 20230808062:** backend support, research into the historical scope
  of the project, and the conceptual foundation of the manifesto.

The core idea was developed together. The concept of turning a confession into a
song, the badge-removal metaphor, and the overall identity of Unworn came from shared
discussion. Mehmet focused more on how the experience should feel and how the agents
connect to the interface. Kenan focused more on the backend support, historical
research, and the written conceptual framing. The final work is a joint project,
shaped by both technical and artistic decisions.

## Closing

Unworn is a generative AI artwork about removal. It asks what we carry, what we
perform, what we mistake for ourselves, and what we might finally be ready to take
off. The project uses AI to turn confession into song, but its real subject is not
automation. Its subject is the moment when a person realizes that a role has become
too heavy.

The door is not designed as an escape from life. It is designed as a pause before
continuing. A place to loosen the badge. A place to hear the burden outside the body.
A place where something once worn can become unworn.
