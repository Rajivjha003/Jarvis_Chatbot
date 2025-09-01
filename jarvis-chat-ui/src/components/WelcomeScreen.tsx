'use client';

import { motion } from 'framer-motion';
import Image from 'next/image';
import Logo from '/public/jarvis-logo.png';

const EXAMPLES = [
  {
    t: 'Explain a concept',
    p: 'Explain quantum computing in simple terms'
  },
  {
    t: 'Brainstorm ideas',
    p: "Got any creative ideas for a 10-year-old’s birthday?"
  },
  {
    t: 'Help me code',
    p: 'Write a Python script to scrape a website and save to CSV'
  },
  {
    t: 'Analyse data',
    p: 'What are the key take-aways from 1,000 customer reviews?'
  }
];

export default function Welcome({
  onExample
}: {
  onExample: (prompt: string) => void;
}) {
  return (
    <div className="flex h-full flex-col items-center justify-center text-gray-100 px-4">
      {/* hero */}
      <motion.div
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.6 }}
        className="mb-10 flex flex-col items-center"
      >
        <Image
          src={Logo}
          alt="Jarvis Logo"
          width={96}
          height={96}
          priority
          className="rounded-2xl shadow-xl shadow-cyan-500/20"
        />
        <h1 className="text-7xl font-extrabold mt-6 tracking-tight">Jarvis</h1>
        <p className="text-gray-400 mt-2 text-lg">
          Your personal AI engineer
        </p>
      </motion.div>

      {/* example cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 max-w-chat w-full">
        {EXAMPLES.map((x, i) => (
          <motion.button
            key={x.t}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.25 + i * 0.1 }}
            onClick={() => onExample(x.p)}
            className="text-left p-4 border border-cyan-500/20 rounded-lg bg-gray-800/30 hover:bg-gray-800/60 transition-colors text-sm"
          >
            <p className="font-semibold text-gray-200">{x.t}</p>
            <p className="text-gray-400">{x.p}</p>
          </motion.button>
        ))}
      </div>
    </div>
  );
}
