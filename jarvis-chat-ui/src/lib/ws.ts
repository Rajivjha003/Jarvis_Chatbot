export function toWS(httpUrl: string) {
  if (!httpUrl) return '';
  return httpUrl.replace(/^http/, 'ws').replace(/\/$/, '');
}

export const WS_BASE =
  process.env.NEXT_PUBLIC_BACKEND_WS?.replace(/\/$/, '') ||
  toWS(process.env.NEXT_PUBLIC_BACKEND_URL || 'http://127.0.0.1:8000');
