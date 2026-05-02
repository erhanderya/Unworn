import type { ConfessionInput, StreamEvent } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? '';

export async function streamConfession(
  input: ConfessionInput,
  onEvent: (event: StreamEvent) => void,
): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/api/confessions/stream`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(input),
  });

  if (!response.ok) {
    throw new Error('The confession could not reach the desk.');
  }
  if (!response.body) {
    throw new Error('The desk stayed silent.');
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';

  while (true) {
    const { value, done } = await reader.read();
    if (done) {
      break;
    }

    buffer += decoder.decode(value, { stream: true });
    const messages = buffer.split(/\r?\n\r?\n/);
    buffer = messages.pop() ?? '';
    for (const message of messages) {
      const event = parseSseMessage(message);
      if (event) {
        onEvent(event);
      }
    }
  }

  buffer += decoder.decode();
  const tail = parseSseMessage(buffer);
  if (tail) {
    onEvent(tail);
  }
}

export function parseSseMessage(message: string): StreamEvent | null {
  const lines = message.split(/\r?\n/);
  let eventType = '';
  const dataLines: string[] = [];

  for (const line of lines) {
    if (line.startsWith('event: ')) {
      eventType = line.slice('event: '.length).trim();
    }
    if (line.startsWith('data: ')) {
      dataLines.push(line.slice('data: '.length));
    }
  }

  if (!eventType || dataLines.length === 0) {
    return null;
  }

  return {
    type: eventType,
    data: JSON.parse(dataLines.join('\n')),
  } as StreamEvent;
}
