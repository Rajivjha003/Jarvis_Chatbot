'use client';
import { useState, useEffect, useRef } from 'react';
import { useRouter } from 'next/navigation';
import clsx from 'clsx';
import { Mic, Send } from 'lucide-react';

export default function MessageInput({
  onSend,
  disabled
}: {
  onSend: (t: string) => void;
  disabled?: boolean;
}) {
  const [val, set] = useState('');
  const ref = useRef<HTMLTextAreaElement | null>(null);
  const router = useRouter();

  /* auto-grow */
  useEffect(() => {
    if (!ref.current) return;
    ref.current.style.height = 'auto';
    ref.current.style.height = ref.current.scrollHeight + 'px';
  }, [val]);

  const submit = (e?: React.FormEvent) => {
    e?.preventDefault();
    const txt = val.trim();
    if (!txt || disabled) return;
    onSend(txt);
    set('');
  };

  return (
    <form
      onSubmit={submit}
      className="bg-rail/60 backdrop-blur border-t border-border px-4 pb-4 pt-3 flex justify-center"
    >
      <div className="flex w-full max-w-chat items-end gap-3">
        {/* mic button -> Voice page */}
        <button
          type="button"
          onClick={() => router.push('/voice')}
          className="grid h-11 w-11 place-items-center rounded-xl bg-slate-800/70 hover:bg-slate-700/70 border border-border text-gray-200 transition-colors focus:outline-none focus:ring-2 focus:ring-priTo/60"
          aria-label="Voice mode"
          title="Voice mode"
        >
          <Mic size={18} />
        </button>

        {/* prompt input */}
        <textarea
          ref={ref}
          rows={1}
          placeholder="Ask Jarvis anything…"
          className="flex-1 resize-none rounded-xl border border-border bg-surface/60 p-3 text-base
                     placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-priTo/60"
          value={val}
          onChange={(e) => set(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && submit()}
          disabled={disabled}
        />

        {/* send */}
        <button
          type="submit"
          disabled={!val.trim() || disabled}
          className={clsx(
            'grid h-11 w-11 place-items-center rounded-xl transition-shadow',
            !val.trim() || disabled
              ? 'bg-border cursor-not-allowed'
              : 'bg-pri shadow-card hover:shadow-lg active:shadow-none'
          )}
          aria-label="Send"
          title="Send"
        >
          <Send size={18} />
        </button>
      </div>
    </form>
  );
}
