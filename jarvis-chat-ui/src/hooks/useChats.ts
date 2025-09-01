import { useCallback, useEffect, useMemo, useState } from 'react';
import { nanoid } from 'nanoid';
import { ChatMessage } from '@/lib/types';

export interface Chat {
  id: string;
  title: string;
  createdAt: number;
  messages: ChatMessage[];
}

const LS_KEY = 'jarvis_chats_v2';

export function useChats() {
  const [chats, setChats] = useState<Chat[]>([]);
  const [activeId, setActiveId] = useState<string | null>(null);

  /* ─── persistence ──────────────────────────────────────────────────── */
  useEffect(() => {
    const raw = localStorage.getItem(LS_KEY);
    if (raw) setChats(JSON.parse(raw));
  }, []);

  useEffect(() => {
    localStorage.setItem(LS_KEY, JSON.stringify(chats));
  }, [chats]);

  /* ─── helpers ──────────────────────────────────────────────────────── */
  const activeChat = useMemo(
    () => chats.find(c => c.id === activeId) ?? null,
    [chats, activeId]
  );

  const newChat = useCallback((firstPrompt?: string) => {
    const chat: Chat = {
      id: nanoid(),
      title: firstPrompt
        ? firstPrompt.slice(0, 40) + (firstPrompt.length > 40 ? '…' : '')
        : 'New chat',
      createdAt: Date.now(),
      messages: []
    };
    setChats(prev => [chat, ...prev]);
    setActiveId(chat.id);
    return chat.id;
  }, []);

  const deleteChat = useCallback(
    (id: string) => {
      setChats(prev => prev.filter(c => c.id !== id));
      if (activeId === id) setActiveId(null);
    },
    [activeId]
  );

  const appendMessage = useCallback(
    (chatId: string, msg: ChatMessage) => {
      setChats(prev =>
        prev.map(c =>
          c.id === chatId ? { ...c, messages: [...c.messages, msg] } : c
        )
      );
    },
    []
  );

  /**
   * Update a single message.
   * Accepts either a partial patch OR a `(prev) => newMsg` fn so
   * streaming callbacks can do `prev.content + delta`.
   */
  const updateMessage = useCallback(
    (
      chatId: string,
      msgId: string,
      patch:
        | Partial<ChatMessage>
        | ((prev: ChatMessage) => ChatMessage)
    ) => {
      setChats(prev =>
        prev.map(c =>
          c.id === chatId
            ? {
                ...c,
                messages: c.messages.map(m =>
                  m.id === msgId
                    ? typeof patch === 'function'
                      ? patch(m)
                      : { ...m, ...patch }
                    : m
                )
              }
            : c
        )
      );
    },
    []
  );

  return {
    chats,
    activeChat,
    setActiveId,
    newChat,
    deleteChat,
    appendMessage,
    updateMessage
  };
}
