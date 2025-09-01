/**
 * Chat + Voice client
 * - Reads the new "attachments" schema first; remains backward-compatible.
 * - Supports JSON today and SSE tomorrow (onToken receives streamed chunks).
 */

import type { ChatMessage, Attachment } from './types';

/* ----------------------------- Endpoints ----------------------------- */

export const BACKEND =
  process.env.NEXT_PUBLIC_BACKEND_URL?.replace(/\/$/, '') ||
  'http://127.0.0.1:8000';

const CHAT_URL = `${BACKEND}/chat/`;     // trailing slash avoids 307
const VOICE_TURN_URL = `${BACKEND}/voice/turn`;

/* ------------------------------- Types -------------------------------- */

export type Payload = {
  message?: {
    role?: 'assistant' | 'user';
    content?: string;
    attachments?: Attachment[];
  };
  sources?: string[];

  // legacy (keep supporting while UI migrates)
  response?: string;
  image?: string | null;
  image_url?: string | null;
};

/* ---------------------------- Small helpers --------------------------- */

function pickUrl(att?: Attachment | null): string {
  if (!att) return '';
  const u = (att.url || '').trim();
  if (u) return u;
  const d = (att.data_url || '').trim();
  if (d) return d;
  return '';
}

function devLog(...args: any[]) {
  if (process.env.NODE_ENV !== 'production') {
    // eslint-disable-next-line no-console
    console.info('[api]', ...args);
  }
}

/** Mirror backend router heuristics so we can set per-request timeouts */
function looksLikeImagePrompt(text: string): boolean {
  const q = text.trim().toLowerCase();
  if (q.startsWith('img:')) return true;
  return /\b(generate|create|draw|make)\b.*\b(image|picture|logo|art|photo|portrait)\b/i.test(q);
}

// Timeouts: text ~2 min, image up to 10 min (heavy local diffusion)
const TIMEOUT_TEXT_MS  = 2 * 60 * 1000;
const TIMEOUT_IMAGE_MS = 10 * 60 * 1000;

/* --------------------------- Public functions ------------------------- */

/**
 * Send a text message. If the server upgrades to SSE, onToken will start receiving chunks.
 */
export async function sendMessage(
  text: string,
  abort?: AbortSignal,
  onToken?: (chunk: string) => void
): Promise<Omit<ChatMessage, 'id' | 'role'>> {
  // Choose timeout based on intent
  const timeout = looksLikeImagePrompt(text) ? TIMEOUT_IMAGE_MS : TIMEOUT_TEXT_MS;

  // Create our own controller so we can enforce timeout but still respect caller abort
  const localCtrl = new AbortController();
  const signal = mergeSignals(abort, localCtrl.signal);

  // Fire the timer only once per call
  const timer = setTimeout(() => localCtrl.abort(new DOMException('Request timed out', 'AbortError')), timeout);

  try {
    const res = await fetch(CHAT_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      // no-store avoids any dev caching oddities on long responses
      cache: 'no-store',
      body: JSON.stringify({ query: text }),
      signal
    });

    if (!res.ok) throw new Error(await res.text());

    const ctype = (res.headers.get('content-type') || '').toLowerCase();

    // --- JSON mode (current backend) ---
    if (ctype.includes('application/json')) {
      const payload = (await res.json()) as Payload;

      const content =
        payload.message?.content ??
        payload.response ?? // legacy
        '';

      // Prefer attachments
      const firstImg = payload.message?.attachments?.find(a => a?.type === 'image');
      const imageFromAttachment = pickUrl(firstImg);

      // Legacy support
      const legacy = (payload.image_url || payload.image || '').trim();
      const image = imageFromAttachment || legacy || '';

      devLog('sendMessage(JSON)', {
        contentLen: content.length,
        imagePrefix: image ? image.slice(0, 32) : null,
        timeoutUsedMs: timeout
      });

      return {
        content,
        image,
        sources: payload.sources ?? [],
        attachments: payload.message?.attachments ?? []
      };
    }

    // --- SSE mode (future) ---
    if (ctype.includes('text/event-stream') && res.body) {
      const reader = res.body.getReader();
      const decoder = new TextDecoder('utf-8');
      let finalText = '';
      let done = false;

      while (!done) {
        const { value, done: d } = await reader.read();
        done = d;
        if (value) {
          const chunk = decoder.decode(value, { stream: true });
          for (const line of chunk.split('\n')) {
            const s = line.trimStart();
            if (s.startsWith('data:')) {
              const data = s.slice(5).trim();
              if (data === '[DONE]') {
                done = true;
                break;
              }
              finalText += data;
              onToken?.(data);
            }
          }
        }
      }

      devLog('sendMessage(SSE)', { contentLen: finalText.length, timeoutUsedMs: timeout });

      return {
        content: finalText,
        image: '',
        sources: [],
        attachments: []
      };
    }

    // Fallback to text
    const textBody = await res.text();
    devLog('sendMessage(TEXT fallback)', { textBody: textBody.slice(0, 80), timeoutUsedMs: timeout });
    return { content: textBody, image: '', sources: [], attachments: [] };
  } finally {
    clearTimeout(timer);
  }
}

/**
 * Voice turn: send a single WAV/PCM16 utterance and get back transcript, reply, and a TTS URL.
 */
export async function sendVoiceTurn(wav: Blob): Promise<{
  text: string;
  reply: string;
  tts_url: string | null;
}> {
  // Voice can also run long (ASR + LLM + TTS). Give it headroom.
  const timeout = 5 * 60 * 1000;

  const localCtrl = new AbortController();
  const timer = setTimeout(() => localCtrl.abort(new DOMException('Request timed out', 'AbortError')), timeout);

  try {
    const fd = new FormData();
    fd.append('audio', wav, 'speech.wav');

    const r = await fetch(VOICE_TURN_URL, { method: 'POST', body: fd, signal: localCtrl.signal });
    if (!r.ok) throw new Error(await r.text());

    const json = (await r.json()) as { text: string; reply: string; tts_url: string | null };

    devLog('sendVoiceTurn', {
      textLen: json?.text?.length ?? 0,
      replyLen: json?.reply?.length ?? 0,
      tts: json?.tts_url,
      timeoutUsedMs: timeout
    });

    return json;
  } finally {
    clearTimeout(timer);
  }
}

/* ------------------------------ Utilities ----------------------------- */

/** Merge an optional external AbortSignal with our local one. */
function mergeSignals(external: AbortSignal | undefined, local: AbortSignal): AbortSignal {
  if (!external) return local;
  if (external === local) return local;

  const ctrl = new AbortController();
  const onAbortExternal = () => ctrl.abort(external.reason);
  const onAbortLocal = () => ctrl.abort(local.reason);

  external.addEventListener('abort', onAbortExternal);
  local.addEventListener('abort', onAbortLocal);

  // When merged signal aborts, clean listeners
  ctrl.signal.addEventListener('abort', () => {
    external.removeEventListener('abort', onAbortExternal);
    local.removeEventListener('abort', onAbortLocal);
  });

  return ctrl.signal;
}
