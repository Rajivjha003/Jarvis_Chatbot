import type { Config } from 'tailwindcss';

const config: Config = {
  content: [
    './src/app/**/*.{ts,tsx}',
    './src/components/**/*.{ts,tsx}',
    './src/hooks/**/*.{ts,tsx}',
    './src/lib/**/*.{ts,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        // brand/system tokens used across the UI
        page:    '#0b1220',   // app background
        surface: '#111827',   // cards/bubbles
        rail:    '#0e1624',   // sidebar/rails
        text:    '#e5e7eb',   // primary text
        border:  '#22324a',   // subtle borders

        // primary gradient endpoints + focus ring
        priFrom: '#5AA2FF',
        priTo:   '#5B7CFF',
        priRing: '#60a5fa',
      },
      maxWidth: {
        chat: '1100px',
      },
      boxShadow: {
        card: '0 8px 24px rgba(0,0,0,0.25)',
      },
    },
  },
  plugins: [],
};
export default config;
