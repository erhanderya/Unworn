import { AnimatePresence, motion, useReducedMotion } from 'framer-motion';
import { Download, Pause, Play, RotateCcw } from 'lucide-react';
import {
  FormEvent,
  MutableRefObject,
  useEffect,
  useMemo,
  useRef,
  useState,
} from 'react';

import riverbankImage from '../assets/Gemini_Generated_Image_i1dmzxi1dmzxi1dm.png';
import { streamConfession } from './api/streamConfession';
import type { MusicGenerationResult, Scene, StreamEvent } from './types';

const QUESTION = 'What badge are you ready to lay down tonight?';
const MIN_CONFESSION_LENGTH = 10;
const INTRO_BEAT_DURATION_MS = 5000;

const INTRO_BEATS = [
  {
    id: 'lyric',
    label: 'The riverbank',
    text: '"Mama, take this badge off of me..."',
  },
  {
    id: 'fall',
    label: 'The badge',
    text: 'A tired hand opens over the water. A small tin star falls through the dark.',
  },
  {
    id: 'bridge',
    label: 'The historical bridge',
    text: '1973. Sheriff Baker left the tin badge at the riverbank: the last sign of his authority, and the first sign of his exhaustion.',
  },
  {
    id: 'turn',
    label: 'Your turn',
    text: "What about you? At your own heaven's door, which title, burden, or badge are you ready to leave behind?",
  },
];

type LyricLine = {
  id: string;
  line: string;
  sectionType: string;
};

function App() {
  const prefersReducedMotion = useReducedMotion();
  const [scene, setScene] = useState<Scene>('intro');
  const [introBeat, setIntroBeat] = useState(0);
  const [confession, setConfession] = useState('');
  const [typedQuestion, setTypedQuestion] = useState(
    prefersReducedMotion ? QUESTION : '',
  );
  const [paperBurning, setPaperBurning] = useState(false);
  const [lyricLines, setLyricLines] = useState<LyricLine[]>([]);
  const [status, setStatus] = useState('The lamp is warming the paper.');
  const [error, setError] = useState('');
  const [result, setResult] = useState<MusicGenerationResult | null>(null);

  useIntroAmbience(scene === 'intro' && !prefersReducedMotion);

  useEffect(() => {
    if (scene !== 'intro') {
      return;
    }

    if (prefersReducedMotion) {
      setIntroBeat(INTRO_BEATS.length - 1);
      return;
    }

    const beatHandle = window.setTimeout(() => {
      navigateIntro(1);
    }, INTRO_BEAT_DURATION_MS);

    return () => {
      window.clearTimeout(beatHandle);
    };
  }, [introBeat, prefersReducedMotion, scene]);

  useEffect(() => {
    if (scene !== 'intro') {
      return;
    }

    const handleKeyDown = (event: KeyboardEvent) => {
      if (['ArrowRight', 'ArrowDown', 'PageDown', ' '].includes(event.key)) {
        event.preventDefault();
        navigateIntro(1);
      }
      if (['ArrowLeft', 'ArrowUp', 'PageUp'].includes(event.key)) {
        event.preventDefault();
        navigateIntro(-1);
      }
    };

    window.addEventListener('keydown', handleKeyDown);

    return () => {
      window.removeEventListener('keydown', handleKeyDown);
    };
  }, [scene]);

  useEffect(() => {
    if (scene !== 'altar') {
      return;
    }
    if (prefersReducedMotion) {
      setTypedQuestion(QUESTION);
      return;
    }

    setTypedQuestion('');
    let index = 0;
    const handle = window.setInterval(() => {
      index += 1;
      setTypedQuestion(QUESTION.slice(0, index));
      if (index >= QUESTION.length) {
        window.clearInterval(handle);
      }
    }, 46);

    return () => window.clearInterval(handle);
  }, [prefersReducedMotion, scene]);

  const canSubmit = confession.trim().length >= MIN_CONFESSION_LENGTH;

  function navigateIntro(direction: 1 | -1) {
    setIntroBeat((current) => {
      if (direction > 0 && current >= INTRO_BEATS.length - 1) {
        setScene('altar');
        return current;
      }

      return Math.min(
        INTRO_BEATS.length - 1,
        Math.max(0, current + direction),
      );
    });
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const text = confession.trim();
    if (text.length < MIN_CONFESSION_LENGTH) {
      setError('Leave at least ten characters on the page.');
      return;
    }

    setError('');
    setResult(null);
    setLyricLines([]);
    setPaperBurning(true);
    setStatus('The paper is taking the weight.');

    window.setTimeout(() => {
      setScene('purgatory');
      setPaperBurning(false);
      void runStream(text);
    }, prefersReducedMotion ? 80 : 860);
  }

  async function runStream(text: string) {
    try {
      await streamConfession({ text, language: 'en' }, handleStreamEvent);
    } catch (streamError) {
      setError(
        streamError instanceof Error
          ? streamError.message
          : 'The line went quiet.',
      );
      setStatus('The tape stopped before it found the song.');
    }
  }

  function handleStreamEvent(event: StreamEvent) {
    if (event.type === 'stage_started') {
      setStatus(stageMessage(event.data.stage, 'started'));
      return;
    }
    if (event.type === 'stage_completed') {
      setStatus(stageMessage(event.data.stage, 'completed'));
      return;
    }
    if (event.type === 'music_started') {
      setStatus('The reels are turning. The room is waiting for playback.');
      return;
    }
    if (event.type === 'lyric_line') {
      setLyricLines((current) => [
        ...current,
        {
          id: `${event.data.section_index}-${event.data.order}`,
          line: event.data.line,
          sectionType: event.data.section_type,
        },
      ]);
      return;
    }
    if (event.type === 'completed') {
      setResult(event.data);
      setStatus('The room lets go.');
      setScene('absolution');
      return;
    }
    if (event.type === 'error') {
      setError(event.data.message);
      setStatus('The tape stopped before it found the song.');
    }
  }

  return (
    <main className={`app-shell scene-${scene}`}>
      <div className="lamp-light" />
      <div className="grain" />
      <div className="vignette" />
      <AnimatePresence mode="wait">
        {scene === 'intro' ? (
          <Intro
            activeBeat={introBeat}
            onNavigate={navigateIntro}
            onBegin={() => {
              setIntroBeat(INTRO_BEATS.length - 1);
              setScene('altar');
            }}
          />
        ) : null}
        {scene === 'altar' ? (
          <Altar
            canSubmit={canSubmit}
            confession={confession}
            error={error}
            paperBurning={paperBurning}
            typedQuestion={typedQuestion}
            onConfessionChange={setConfession}
            onSubmit={handleSubmit}
          />
        ) : null}
        {scene === 'purgatory' ? (
          <Purgatory
            error={error}
            lyricLines={lyricLines}
            status={status}
            onReset={() => reset(setScene, setError, setResult, setLyricLines)}
          />
        ) : null}
        {scene === 'absolution' && result ? (
          <Absolution
            lyricLines={lyricLines}
            result={result}
            onReset={() => reset(setScene, setError, setResult, setLyricLines)}
          />
        ) : null}
      </AnimatePresence>
    </main>
  );
}

function useIntroAmbience(enabled: boolean) {
  useEffect(() => {
    if (!enabled) {
      return;
    }

    type WindowWithWebkitAudio = Window &
      typeof globalThis & {
        webkitAudioContext?: typeof AudioContext;
      };

    let context: AudioContext | null = null;
    let masterGain: GainNode | null = null;
    const sources: AudioScheduledSourceNode[] = [];

    const start = () => {
      if (context) {
        void context.resume();
        return;
      }

      const AudioContextConstructor =
        window.AudioContext ??
        (window as WindowWithWebkitAudio).webkitAudioContext;

      if (!AudioContextConstructor) {
        return;
      }

      context = new AudioContextConstructor();
      const filter = context.createBiquadFilter();
      filter.type = 'lowpass';
      filter.frequency.value = 520;
      filter.Q.value = 0.75;

      masterGain = context.createGain();
      masterGain.gain.setValueAtTime(0.0001, context.currentTime);
      masterGain.gain.exponentialRampToValueAtTime(
        0.035,
        context.currentTime + 1.8,
      );

      filter.connect(masterGain);
      masterGain.connect(context.destination);

      [110, 146.83, 220].forEach((frequency, index) => {
        if (!context) {
          return;
        }

        const oscillator = context.createOscillator();
        const voiceGain = context.createGain();
        oscillator.type = index === 2 ? 'sine' : 'triangle';
        oscillator.frequency.value = frequency;
        voiceGain.gain.value = index === 2 ? 0.08 : 0.035;
        oscillator.connect(voiceGain);
        voiceGain.connect(filter);
        oscillator.start();
        sources.push(oscillator);
      });
    };

    start();
    window.addEventListener('pointerdown', start, { once: true });
    window.addEventListener('keydown', start, { once: true });

    return () => {
      window.removeEventListener('pointerdown', start);
      window.removeEventListener('keydown', start);

      if (context && masterGain) {
        masterGain.gain.cancelScheduledValues(context.currentTime);
        masterGain.gain.setTargetAtTime(0.0001, context.currentTime, 0.08);
      }

      sources.forEach((source) => {
        try {
          source.stop();
        } catch {
          // The node may already be stopped when React tears down the intro.
        }
      });

      void context?.close();
    };
  }, [enabled]);
}

type IntroProps = {
  activeBeat: number;
  onNavigate: (direction: 1 | -1) => void;
  onBegin: () => void;
};

function Intro({ activeBeat, onBegin, onNavigate }: IntroProps) {
  const beat = INTRO_BEATS[activeBeat];
  const badgeHasDropped = activeBeat >= 1;
  const lastWheelAtRef = useRef(0);

  return (
    <motion.section
      key="intro"
      className="intro full-stage"
      onWheel={(event) => {
        const now = Date.now();
        if (now - lastWheelAtRef.current < 650 || Math.abs(event.deltaY) < 12) {
          return;
        }

        lastWheelAtRef.current = now;
        onNavigate(event.deltaY > 0 ? 1 : -1);
      }}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0, filter: 'blur(10px)' }}
      transition={{ duration: 1.4, ease: 'easeOut' }}
    >
      <div className="river-scene" aria-hidden="true">
        <motion.div
          className="river-pan river-photo"
          style={{ backgroundImage: `url(${riverbankImage})` }}
          animate={{ scale: 1.035, x: ['0%', '-1.4%', '0.6%'] }}
          transition={{ duration: 18, ease: 'easeInOut', repeat: Infinity }}
        >
          <motion.span
            className="falling-badge"
            animate={
              badgeHasDropped
                ? {
                    opacity: [0, 0.92, 0.74, 0],
                    rotate: [-28, 72, 148, 210],
                    y: [-18, 34, 104, 132],
                  }
                : { opacity: 0, rotate: -28, y: -18 }
            }
            transition={{ duration: 2.45, ease: 'easeInOut' }}
          />
          <span
            className={badgeHasDropped ? 'river-ripple is-active' : 'river-ripple'}
          />
        </motion.div>
        <div className="intro-sound-haze">
          <span />
          <span />
          <span />
          <span />
        </div>
      </div>

      <div className="intro-caption-wrap" aria-live="polite">
        <AnimatePresence mode="wait">
          <motion.div
            className={`intro-caption intro-caption-${beat.id}`}
            key={beat.id}
            initial={{ opacity: 0, y: 16, filter: 'blur(10px)' }}
            animate={{ opacity: 1, y: 0, filter: 'blur(0px)' }}
            exit={{ opacity: 0, y: -16, filter: 'blur(12px)' }}
            transition={{ duration: 1.05, ease: 'easeOut' }}
          >
            <p className="kicker">{beat.label}</p>
            <p>{beat.text}</p>
          </motion.div>
        </AnimatePresence>
      </div>

      <div className="intro-progress" aria-hidden="true">
        {INTRO_BEATS.map((introBeat, index) => (
          <span
            className={index === activeBeat ? 'is-active' : ''}
            key={introBeat.id}
          />
        ))}
      </div>

      <button className="intro-skip" type="button" onClick={onBegin}>
        Begin the confession
      </button>
    </motion.section>
  );
}

type AltarProps = {
  canSubmit: boolean;
  confession: string;
  error: string;
  paperBurning: boolean;
  typedQuestion: string;
  onConfessionChange: (value: string) => void;
  onSubmit: (event: FormEvent<HTMLFormElement>) => void;
};

function Altar({
  canSubmit,
  confession,
  error,
  paperBurning,
  typedQuestion,
  onConfessionChange,
  onSubmit,
}: AltarProps) {
  return (
    <motion.section
      key="altar"
      className={`altar full-stage ${paperBurning ? 'paper-burning' : ''}`}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0, filter: 'blur(14px)' }}
      transition={{ duration: 1.8, ease: 'easeOut' }}
    >
      <div className="altar-ripple" aria-hidden="true" />
      <div className="altar-grid">
        <div className="altar-copy">
          <p className="kicker">the river answers / input</p>
          <h1>Leave the badge here.</h1>
          <p className="typewriter-line" aria-live="polite">
            {typedQuestion}
            <span className="caret" />
          </p>
          <p className="scene-note">
            Write the burden plainly. The room will turn it into an original
            folk confession without repeating the old song.
          </p>
        </div>

        <form className="confession-form" onSubmit={onSubmit}>
          <label htmlFor="confession">Confession</label>
          <textarea
            id="confession"
            value={confession}
            onChange={(event) => onConfessionChange(event.target.value)}
            placeholder="Leave the weight here..."
            rows={6}
          />
          <div className="form-line">
            <p className="form-error" role="alert">
              {error || readinessMessage(canSubmit)}
            </p>
            <button
              className="badge-button"
              type="submit"
              data-ready={canSubmit}
            >
              Drop the badge
            </button>
          </div>
        </form>
      </div>
    </motion.section>
  );
}

type PurgatoryProps = {
  error: string;
  lyricLines: LyricLine[];
  status: string;
  onReset: () => void;
};

function Purgatory({ error, lyricLines, status, onReset }: PurgatoryProps) {
  return (
    <motion.section
      key="purgatory"
      className="purgatory full-stage"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.9 }}
    >
      <div className="purgatory-grid">
        <div>
          <p className="kicker">the purgatory / machines behind the wall</p>
          <h1>The song is being cut in the dark.</h1>
          <p className="scene-note">
            No spinner, no sterile progress bar. The confession passes through
            lyric, direction, arrangement, and tape. When a line is ready, it
            drifts into the room like smoke from the lamp.
          </p>
          <p className="status-line">{status}</p>
        </div>

        <div className="record-wrap" aria-hidden="true">
          <div className="record">
            <span />
          </div>
          <div className="candle">
            <span />
          </div>
        </div>
      </div>

      <div className="lyric-smoke" aria-live="polite">
        {lyricLines.length === 0 ? (
          <p className="waiting-line">The first lyric has not crossed over yet.</p>
        ) : null}
        {lyricLines.map((line) => (
          <motion.p
            key={line.id}
            initial={{ opacity: 0, y: 18, filter: 'blur(10px)' }}
            animate={{ opacity: 1, y: 0, filter: 'blur(0px)' }}
            transition={{ duration: 1.2 }}
          >
            {line.line}
          </motion.p>
        ))}
      </div>
      {error ? (
        <div className="error-panel">
          <p>{error}</p>
          <button
            className="icon-button"
            type="button"
            aria-label="Return to the altar"
            title="Return to the altar"
            onClick={onReset}
          >
            <RotateCcw size={20} />
          </button>
        </div>
      ) : null}
    </motion.section>
  );
}

type AbsolutionProps = {
  lyricLines: LyricLine[];
  result: MusicGenerationResult;
  onReset: () => void;
};

function Absolution({ lyricLines, result, onReset }: AbsolutionProps) {
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [playBlocked, setPlayBlocked] = useState(false);
  const [audioDuration, setAudioDuration] = useState<number | null>(null);
  const groupedLyrics = useMemo(
    () =>
      lyricLines.length > 0
        ? lyricLines
        : [
            {
              id: 'empty',
              line: 'The words are still inside the tape.',
              sectionType: 'outro',
            },
          ],
    [lyricLines],
  );

  useEffect(() => {
    if (!result.audio_url || !audioRef.current) {
      return;
    }

    audioRef.current
      .play()
      .then(() => {
        setIsPlaying(true);
        setPlayBlocked(false);
      })
      .catch(() => {
        setPlayBlocked(true);
      });
  }, [result.audio_url]);

  async function togglePlayback() {
    if (!audioRef.current) {
      return;
    }

    if (audioRef.current.paused) {
      await audioRef.current.play();
      setIsPlaying(true);
      setPlayBlocked(false);
      return;
    }

    audioRef.current.pause();
    setIsPlaying(false);
  }

  return (
    <motion.section
      key="absolution"
      className="absolution full-stage"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.8 }}
    >
      <div className="absolution-copy">
        <p className="kicker">the absolution / side a</p>
        <h1>The tape comes back warm.</h1>
        <p className="scene-note">
          Play it when the room is quiet. The confession has been translated into
          an original threshold song: weary, analog, and ready to leave the page.
        </p>
      </div>
      <div className="playback-board">
        <CassettePlayer
          audioRef={audioRef}
          isPlaying={isPlaying}
          playBlocked={playBlocked}
          result={result}
          onDurationChange={setAudioDuration}
          onPlaybackEnd={() => setIsPlaying(false)}
          onReset={onReset}
          onTogglePlayback={togglePlayback}
        />
        <SyncedLyrics
          duration={audioDuration}
          isPlaying={isPlaying}
          lines={groupedLyrics}
        />
      </div>
    </motion.section>
  );
}

type CassettePlayerProps = {
  audioRef: MutableRefObject<HTMLAudioElement | null>;
  isPlaying: boolean;
  playBlocked: boolean;
  result: MusicGenerationResult;
  onDurationChange: (duration: number | null) => void;
  onPlaybackEnd: () => void;
  onReset: () => void;
  onTogglePlayback: () => void;
};

function CassettePlayer({
  audioRef,
  isPlaying,
  playBlocked,
  result,
  onDurationChange,
  onPlaybackEnd,
  onReset,
  onTogglePlayback,
}: CassettePlayerProps) {
  return (
    <div className="song-panel" aria-label="Song playback">
      <div className="song-panel-copy">
        <p className="kicker">playback / side a</p>
        <h2>{result.audio_url ? 'Ready to play' : 'Tape request received'}</h2>
        <p>
          {result.audio_url
            ? 'The lyric sheet will follow the song, and you can take control whenever you need to read.'
            : `Task ${result.task_id ?? 'pending'} is waiting for its audio file.`}
        </p>
      </div>

      <div className="song-controls">
        {result.audio_url ? (
          <>
            <button
              className="icon-button primary"
              type="button"
              aria-label={isPlaying ? 'Pause' : 'Play'}
              title={isPlaying ? 'Pause' : 'Play'}
              onClick={onTogglePlayback}
            >
              {isPlaying ? <Pause size={22} /> : <Play size={22} />}
            </button>
            <a
              className="icon-button"
              href={result.audio_url}
              download
              aria-label="Download song"
              title="Download song"
            >
              <Download size={20} />
            </a>
            <audio
              ref={audioRef}
              src={result.audio_url}
              onDurationChange={(event) => {
                const { duration } = event.currentTarget;
                onDurationChange(Number.isFinite(duration) ? duration : null);
              }}
              onEnded={onPlaybackEnd}
            />
          </>
        ) : null}
          <button
            className="icon-button"
            type="button"
            aria-label="Start over"
            title="Start over"
            onClick={onReset}
          >
            <RotateCcw size={20} />
          </button>
      </div>
      {playBlocked ? <p className="play-note">Press play to start the tape.</p> : null}
    </div>
  );
}

type SyncedLyricsProps = {
  duration: number | null;
  isPlaying: boolean;
  lines: LyricLine[];
};

function SyncedLyrics({ duration, isPlaying, lines }: SyncedLyricsProps) {
  const scrollRef = useRef<HTMLDivElement | null>(null);
  const animationRef = useRef<number | null>(null);
  const resumeTimerRef = useRef<number | null>(null);
  const lastTimestampRef = useRef<number | null>(null);
  const userPausedRef = useRef(false);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = 0;
    }
    lastTimestampRef.current = null;
  }, [duration, lines]);

  useEffect(() => {
    if (!isPlaying) {
      if (animationRef.current) {
        window.cancelAnimationFrame(animationRef.current);
        animationRef.current = null;
      }
      lastTimestampRef.current = null;
      return;
    }

    const step = (timestamp: number) => {
      const node = scrollRef.current;
      if (!node) {
        return;
      }

      const maxScroll = node.scrollHeight - node.clientHeight;
      if (maxScroll <= 0) {
        animationRef.current = window.requestAnimationFrame(step);
        return;
      }

      if (lastTimestampRef.current === null) {
        lastTimestampRef.current = timestamp;
      }

      const elapsedSeconds = (timestamp - lastTimestampRef.current) / 1000;
      lastTimestampRef.current = timestamp;

      if (!userPausedRef.current) {
        const songDuration = duration && duration > 0 ? duration : 48;
        const pixelsPerSecond = maxScroll / songDuration;
        node.scrollTop = Math.min(
          maxScroll,
          node.scrollTop + pixelsPerSecond * elapsedSeconds,
        );
      }

      animationRef.current = window.requestAnimationFrame(step);
    };

    animationRef.current = window.requestAnimationFrame(step);

    return () => {
      if (animationRef.current) {
        window.cancelAnimationFrame(animationRef.current);
        animationRef.current = null;
      }
    };
  }, [duration, isPlaying]);

  function pauseForUserScroll() {
    userPausedRef.current = true;
    lastTimestampRef.current = null;

    if (resumeTimerRef.current) {
      window.clearTimeout(resumeTimerRef.current);
    }

    resumeTimerRef.current = window.setTimeout(() => {
      userPausedRef.current = false;
      lastTimestampRef.current = null;
    }, 3000);
  }

  useEffect(
    () => () => {
      if (resumeTimerRef.current) {
        window.clearTimeout(resumeTimerRef.current);
      }
    },
    [],
  );

  return (
    <div
      className="lyrics-scroll"
      ref={scrollRef}
      tabIndex={0}
      aria-label="Lyrics"
      onKeyDown={pauseForUserScroll}
      onPointerDown={pauseForUserScroll}
      onTouchMove={pauseForUserScroll}
      onWheel={pauseForUserScroll}
    >
      <div className="lyrics-inner">
        {lines.map((line) => (
          <p key={line.id} data-section={line.sectionType}>
            {line.line}
          </p>
        ))}
      </div>
    </div>
  );
}

function readinessMessage(canSubmit: boolean) {
  if (canSubmit) {
    return 'The page has enough weight. The room is ready.';
  }
  return 'The page is listening. Give it a little more truth.';
}

function stageMessage(stage: string, status: 'started' | 'completed') {
  const messages: Record<string, Record<'started' | 'completed', string>> = {
    confessor: {
      started: 'The confessor is reading the weight between the lines.',
      completed: 'The confession has found its first weathered verses.',
    },
    director: {
      started: 'The director is choosing tempo, room tone, and worn tape color.',
      completed: 'The song has a pulse, a key, and a place to stand.',
    },
    arranger: {
      started: 'The arranger is setting the threshold: verse, chorus, release.',
      completed: 'The lyric sheet is ready. Lines are coming through the smoke.',
    },
    music_generator: {
      started: 'The final prompt has reached the reels.',
      completed: 'The tape is warm.',
    },
  };

  return messages[stage]?.[status] ?? 'The room is listening.';
}

function reset(
  setScene: (scene: Scene) => void,
  setError: (error: string) => void,
  setResult: (result: MusicGenerationResult | null) => void,
  setLyricLines: (lines: LyricLine[]) => void,
) {
  setError('');
  setResult(null);
  setLyricLines([]);
  setScene('intro');
}

export default App;
