export type Scene = 'intro' | 'altar' | 'purgatory' | 'absolution';

export type ConfessionInput = {
  text: string;
  language: string;
};

export type MusicGenerationResult = {
  audio_url: string | null;
  task_id: string | null;
  provider_response: Record<string, unknown>;
};

export type StreamEvent =
  | {
      type: 'stage_started' | 'stage_completed';
      data: {
        stage: string;
        status: string;
        payload_type: string | null;
        payload?: unknown;
      };
    }
  | {
      type: 'lyric_line';
      data: {
        order: number;
        section_index: number;
        section_type: string;
        line: string;
      };
    }
  | {
      type: 'music_started';
      data: {
        stage: string;
      };
    }
  | {
      type: 'completed';
      data: MusicGenerationResult;
    }
  | {
      type: 'error';
      data: {
        message: string;
        kind: string;
      };
    };
