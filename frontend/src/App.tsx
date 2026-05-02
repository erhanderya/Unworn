import { AnimatePresence, motion, useReducedMotion } from 'framer-motion';
import { Pause, Play, RotateCcw } from 'lucide-react';
import { FormEvent, useEffect, useMemo, useRef, useState } from 'react';

import { streamConfession } from './api/streamConfession';
import type { MusicGenerationResult, Scene, StreamEvent } from './types';

const QUESTION = 'Mama, take this badge off of me... Ne tasiyorsun?';
const MIN_CONFESSION_LENGTH = 10;

type LyricLine = {
  id: string;
  line: string;
  sectionType: string;
};

function App() {
  const prefersReducedMotion = useReducedMotion();
  const [scene, setScene] = useState<Scene>('altar');
  const [confession, setConfession] = useState('');
  const [typedQuestion, setTypedQuestion] = useState(
    prefersReducedMotion ? QUESTION : '',
  );
  const [paperBurning, setPaperBurning] = useState(false);
  const [lyricLines, setLyricLines] = useState<LyricLine[]>([]);
  const [status, setStatus] = useState('The lamp is warming.');
  const [error, setError] = useState('');
  const [result, setResult] = useState<MusicGenerationResult | null>(null);

  useEffect(() => {
    if (prefersReducedMotion) {
      setTypedQuestion(QUESTION);
      return;
    }

    let index = 0;
    const handle = window.setInterval(() => {
      index += 1;
      setTypedQuestion(QUESTION.slice(0, index));
      if (index >= QUESTION.length) {
        window.clearInterval(handle);
      }
    }, 46);

    return () => window.clearInterval(handle);
  }, [prefersReducedMotion]);

  const canSubmit = confession.trim().length >= MIN_CONFESSION_LENGTH;

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const text = confession.trim();
    if (text.length < MIN_CONFESSION_LENGTH) {
      setError('En az 10 karakterlik bir itiraf birak.');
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
      await streamConfession({ text, language: 'tr' }, handleStreamEvent);
    } catch (streamError) {
      setError(
        streamError instanceof Error
          ? streamError.message
          : 'The line went quiet.',
      );
      setStatus('The tape stopped.');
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
      setStatus('The reels are turning.');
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
      setStatus('The tape stopped.');
    }
  }

  return (
    <main className={`app-shell scene-${scene}`}>
      <div className="lamp-light" />
      <div className="grain" />
      <div className="vignette" />
      <AnimatePresence mode="wait">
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
      className={`altar paper-plane ${paperBurning ? 'paper-burning' : ''}`}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0, filter: 'blur(14px)' }}
      transition={{ duration: 1.8, ease: 'easeOut' }}
    >
      <p className="kicker">1973 / confession tape</p>
      <h1>Heaven's Door Confession</h1>
      <p className="typewriter-line" aria-live="polite">
        {typedQuestion}
        <span className="caret" />
      </p>
      <form className="confession-form" onSubmit={onSubmit}>
        <label htmlFor="confession">Itiraf</label>
        <textarea
          id="confession"
          value={confession}
          onChange={(event) => onConfessionChange(event.target.value)}
          placeholder="Omzundaki agirligi buraya birak..."
          rows={5}
        />
        <div className="form-line">
          <p className="form-error" role="alert">
            {error}
          </p>
          <button
            className="badge-button"
            type="submit"
            data-ready={canSubmit}
          >
            Rozeti Birak
          </button>
        </div>
      </form>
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
      className="purgatory"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.9 }}
    >
      <div className="record-wrap" aria-hidden="true">
        <div className="record">
          <span />
        </div>
        <div className="candle">
          <span />
        </div>
      </div>
      <p className="status-line">{status}</p>
      <div className="lyric-smoke" aria-live="polite">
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
            aria-label="Basa don"
            title="Basa don"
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

  return (
    <motion.section
      key="absolution"
      className="absolution"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.8 }}
    >
      <div className="player-and-lyrics">
        <CassettePlayer result={result} onReset={onReset} />
        <div className="lyrics-scroll">
          {groupedLyrics.map((line) => (
            <p key={line.id} data-section={line.sectionType}>
              {line.line}
            </p>
          ))}
        </div>
      </div>
    </motion.section>
  );
}

type CassettePlayerProps = {
  result: MusicGenerationResult;
  onReset: () => void;
};

function CassettePlayer({ result, onReset }: CassettePlayerProps) {
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [playBlocked, setPlayBlocked] = useState(false);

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
    <div className="cassette-stage">
      <div className="cassette" aria-label="Kaset calar">
        <div className="cassette-label">absolution / side a</div>
        <div className="cassette-window">
          <span className={isPlaying ? 'spool spinning' : 'spool'} />
          <span className="tape-line" />
          <span className={isPlaying ? 'spool spinning' : 'spool'} />
        </div>
        <div className="cassette-controls">
          {result.audio_url ? (
            <>
              <button
                className="icon-button primary"
                type="button"
                aria-label={isPlaying ? 'Duraklat' : 'Cal'}
                title={isPlaying ? 'Duraklat' : 'Cal'}
                onClick={togglePlayback}
              >
                {isPlaying ? <Pause size={22} /> : <Play size={22} />}
              </button>
              <audio
                ref={audioRef}
                src={result.audio_url}
                onEnded={() => setIsPlaying(false)}
              />
            </>
          ) : (
            <p className="task-note">Task: {result.task_id ?? 'pending'}</p>
          )}
          <button
            className="icon-button"
            type="button"
            aria-label="Basa don"
            title="Basa don"
            onClick={onReset}
          >
            <RotateCcw size={20} />
          </button>
        </div>
      </div>
      {playBlocked ? <p className="play-note">Press play.</p> : null}
    </div>
  );
}

function stageMessage(stage: string, status: 'started' | 'completed') {
  const messages: Record<string, Record<'started' | 'completed', string>> = {
    confessor: {
      started: 'The confession is finding its shape.',
      completed: 'The first lines are on the page.',
    },
    director: {
      started: 'A tempo is being chosen in the dark.',
      completed: 'The room has a key and a pulse.',
    },
    arranger: {
      started: 'The chorus is looking for a door.',
      completed: 'The lyrics have crossed the threshold.',
    },
    music_generator: {
      started: 'The tape is catching.',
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
  setScene('altar');
}

export default App;
