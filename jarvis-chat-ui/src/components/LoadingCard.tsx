'use client';

import { motion } from 'framer-motion';

export default function LoadingCard({ hint = 'Generating image…' }: { hint?: string }) {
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

      {/* image skeleton */}
      <div className="rounded-lg overflow-hidden border border-border">
        <div className="h-[280px] sm:h-[320px] md:h-[360px] w-full
                        bg-gradient-to-r from-[#1f2430] via-[#262c3a] to-[#1f2430]
                        animate-shimmer" />
      </div>

      {/* text skeleton */}
      <div className="mt-3 space-y-2">
        <div className="h-3 w-5/6 rounded bg-gradient-to-r from-[#1f2430] via-[#2a3140] to-[#1f2430] animate-shimmer" />
        <div className="h-3 w-2/3 rounded bg-gradient-to-r from-[#1f2430] via-[#2a3140] to-[#1f2430] animate-shimmer" />
      </div>

      <div className="mt-3 text-[11px] text-muted-foreground">
        Large generations on CPU can take a few minutes. You can keep chatting meanwhile.
      </div>
    </motion.div>
  );
}
