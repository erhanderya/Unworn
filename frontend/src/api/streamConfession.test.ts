import { describe, expect, it } from 'vitest';

import { parseSseMessage } from './streamConfession';

describe('parseSseMessage', () => {
  it('parses a lyric line event', () => {
    expect(
      parseSseMessage(
        'event: lyric_line\ndata: {"order":1,"section_index":0,"section_type":"verse","line":"Lay it down."}',
      ),
    ).toEqual({
      type: 'lyric_line',
      data: {
        order: 1,
        section_index: 0,
        section_type: 'verse',
        line: 'Lay it down.',
      },
    });
  });

  it('ignores incomplete messages', () => {
    expect(parseSseMessage('event: completed')).toBeNull();
  });
});
