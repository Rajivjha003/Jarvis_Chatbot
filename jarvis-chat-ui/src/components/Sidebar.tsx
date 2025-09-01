'use client';

import { useState, useEffect } from 'react';
import clsx from 'clsx';
import Image from 'next/image';
import Logo from '/public/jarvis-logo.png';
import { useChats } from '@/hooks/useChats';
import { Trash2, MessageSquarePlus, Menu } from 'lucide-react';

export default function Sidebar() {
  const {
    chats,
    activeChat,
    setActiveId,
    newChat,
    deleteChat
  } = useChats();

  const [open, setOpen] = useState(true);

  /* mobile toggle event from ChatWindow burger */
  useEffect(() => {
    const fn = () => setOpen(prev => !prev);
    window.addEventListener('jarvis:toggleSidebar', fn);
    return () => window.removeEventListener('jarvis:toggleSidebar', fn);
  }, []);

  return (
    <aside
      className={clsx(
        'bg-rail/60 backdrop-blur-lg text-gray-200 border-r border-cyan-500/10 flex flex-col transition-all duration-300',
        open ? 'w-72' : 'w-14'
      )}
    >
      {/* burger */}
      <button
        onClick={() => setOpen(!open)}
        className="p-3 hover:bg-gray-700"
        aria-label="Toggle sidebar"
      >
        <Menu size={20} />
      </button>

      {/* logo + brand */}
      {open ? (
        <div className="px-4 pt-4 pb-2 flex items-center gap-3">
          <Image
            src={Logo}
            alt="Jarvis Logo"
            width={32}
            height={32}
            priority
            className="rounded-xl"
          />
          <span className="text-lg font-bold tracking-wide">Jarvis</span>
        </div>
      ) : (
        <div className="px-3 pt-4 flex justify-center">
          <Image
            src={Logo}
            alt="Logo"
            width={32}
            height={32}
            priority
            className="rounded-xl"
          />
        </div>
      )}

      {/* new chat */}
      {open && (
        <button
          onClick={() => newChat()}
          className="m-3 py-3 px-4 rounded-lg border border-cyan-400/30 bg-cyan-400/10 text-cyan-300 text-sm font-semibold flex items-center gap-2 justify-center hover:bg-cyan-400/20 hover:border-cyan-400/50"
        >
          <MessageSquarePlus size={16} /> New Conversation
        </button>
      )}

      {/* chat list */}
      <div className="flex-1 overflow-y-auto scrollbar-thin scrollbar-thumb-gray-600 scrollbar-track-transparent px-2">
        {open &&
          chats
            .sort((a, b) => b.createdAt - a.createdAt)
            .map(c => (
              <div
                key={c.id}
                className={clsx(
                  'group flex items-center gap-2 rounded-md px-3 py-2 text-sm hover:bg-gray-700 cursor-pointer truncate',
                  activeChat?.id === c.id && 'bg-gray-700'
                )}
                onClick={() => setActiveId(c.id)}
              >
                <span className="flex-1 truncate">{c.title}</span>
                <button
                  onClick={e => {
                    e.stopPropagation();
                    deleteChat(c.id);
                  }}
                  className="opacity-0 group-hover:opacity-100 text-gray-400 hover:text-red-400"
                >
                  <Trash2 size={14} />
                </button>
              </div>
            ))}
      </div>
    </aside>
  );
}
