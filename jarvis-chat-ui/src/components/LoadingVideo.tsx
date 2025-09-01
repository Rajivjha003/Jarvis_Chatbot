'use client';

import { motion } from 'framer-motion';
import { useEffect, useRef, useState } from 'react';
import LoadingCard from './LoadingCard'; // fallback if video can’t play

type Props = {
  /** Public path to the mp4, defaults to /assets/loader.mp4 */
  src?: string;
  /** Small caption above the video */
  hint?: string;
};

export default function LoadingVideo({ src = '/assets/loader.mp4', hint = 'Generating image…' }: Props) {
  const ref = useRef<HTMLVideoElement | null>(null);
  const [fallback, setFallback] = useState(false);
  const [reducedMotion, setReducedMotion] = useState(false);

  useEffect(() => {
    // Respect reduced motion
    try {
      const mq = window.matchMedia?.('(prefers-reduced-motion: reduce)');
      if (mq?.matches) setReducedMotion(true);
    } catch {}
  }, []);

  useEffect(() => {
    const v = ref.current;
    if (!v) return;
    const onError = () => setFallback(true);
    v.addEventListener('error', onError);
    v.addEventListener('stalled', onError);
    return () => {
      v.removeEventListener('error', onError);
      v.removeEventListener('stalled', onError);
    };
  }, []);

  // Fallback to skeleton if video can’t play or user prefers reduced motion
  if (fallback || reducedMotion) {
    return <LoadingCard hint={hint} />;
  }

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.98 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.15 }}
      className="rounded-xl border border-border bg-surface p-4 shadow-card w-full max-w-[560px]"
    >
      {/* header */}
      <div className="flex items-center gap-2 text-sm text-muted-foreground mb-3">
        <span className="inline-block h-4 w-4 rounded-full border-2 border-white/30 border-t-white animate-spin" />
        <span>{hint}</span>
      </div>

      {/* video card */}
      <div className="rounded-lg overflow-hidden border border-border">
        <video
          ref={ref}
          src={src}
          playsInline
          muted
          loop
          autoPlay
          preload="auto"
          className="block w-full h-[280px] sm:h-[320px] md:h-[360px] object-cover bg-black/30"
        />
      </div>

      <div className="mt-3 text-[11px] text-muted-foreground">
        Large generations on CPU can take a few minutes. You can keep chatting meanwhile.
      </div>
    </motion.div>
  );
}
