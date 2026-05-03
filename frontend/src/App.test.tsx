import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';

import App from './App';

const streamMock = vi.fn();

vi.mock('./api/streamConfession', () => ({
  streamConfession: (...args: unknown[]) => streamMock(...args),
}));

describe('App', () => {
  beforeEach(() => {
    streamMock.mockReset();
    HTMLMediaElement.prototype.play = vi.fn().mockResolvedValue(undefined);
    HTMLMediaElement.prototype.pause = vi.fn();
  });

  it('validates a short confession before streaming', async () => {
    render(<App />);

    await userEvent.click(
      screen.getByRole('button', { name: /begin the confession/i }),
    );
    await userEvent.type(screen.getByRole('textbox', { name: /^confession$/i }), 'thin');
    await userEvent.click(screen.getByRole('button', { name: /drop the badge/i }));

    expect(await screen.findByText(/at least ten characters/i)).toBeInTheDocument();
    expect(streamMock).not.toHaveBeenCalled();
  });

  it('moves from altar to absolution when the stream completes', async () => {
    streamMock.mockImplementation(async (_input, onEvent) => {
      onEvent({
        type: 'lyric_line',
        data: {
          order: 1,
          section_index: 0,
          section_type: 'verse',
          line: 'Lay the badge by the door.',
        },
      });
      onEvent({
        type: 'completed',
        data: {
          audio_url: null,
          task_id: 'task-1',
          provider_response: {},
        },
      });
    });

    render(<App />);
    await userEvent.click(
      screen.getByRole('button', { name: /begin the confession/i }),
    );
    await userEvent.type(
      screen.getByRole('textbox', { name: /^confession$/i }),
      'I want to leave the heavy badge on the table and walk home lighter.',
    );
    await userEvent.click(screen.getByRole('button', { name: /drop the badge/i }));

    expect(await screen.findByText(/Lay the badge by the door/i)).toBeInTheDocument();
    expect(await screen.findByText(/task-1/i)).toBeInTheDocument();
  });

  it('shows a download action when completed audio is available', async () => {
    streamMock.mockImplementation(async (_input, onEvent) => {
      onEvent({
        type: 'lyric_line',
        data: {
          order: 1,
          section_index: 0,
          section_type: 'verse',
          line: 'Leave the title in the water.',
        },
      });
      onEvent({
        type: 'completed',
        data: {
          audio_url: 'https://example.com/song.mp3',
          task_id: 'task-2',
          provider_response: {},
        },
      });
    });

    render(<App />);
    await userEvent.click(
      screen.getByRole('button', { name: /begin the confession/i }),
    );
    await userEvent.type(
      screen.getByPlaceholderText(/leave the weight here/i),
      'I want to stop carrying the title that made me smaller.',
    );
    await userEvent.click(screen.getByRole('button', { name: /drop the badge/i }));

    const download = await screen.findByRole('link', { name: /download song/i });
    expect(download).toHaveAttribute('href', 'https://example.com/song.mp3');
    expect(download).toHaveAttribute('download');
  });
});
