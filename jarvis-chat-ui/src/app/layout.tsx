import '@/app/globals.css';
import { ReactNode } from 'react';
import Sidebar from '@/components/Sidebar';

export const metadata = { title: 'Jarvis Chat' };

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="bg-background text-white h-dvh flex">
        <Sidebar />
        {children}
      </body>
    </html>
  );
}
