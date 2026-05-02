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
  });

  it('validates a short confession before streaming', async () => {
    render(<App />);

    await userEvent.type(screen.getByLabelText(/itiraf/i), 'kisa');
    await userEvent.click(screen.getByRole('button', { name: /rozeti birak/i }));

    expect(await screen.findByText(/en az 10 karakter/i)).toBeInTheDocument();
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
    await userEvent.type(
      screen.getByLabelText(/itiraf/i),
      'Bu agir rozeti artik masanin ustune birakmak istiyorum.',
    );
    await userEvent.click(screen.getByRole('button', { name: /rozeti birak/i }));

    expect(await screen.findByText(/Lay the badge by the door/i)).toBeInTheDocument();
    expect(await screen.findByText(/task-1/i)).toBeInTheDocument();
  });
});
