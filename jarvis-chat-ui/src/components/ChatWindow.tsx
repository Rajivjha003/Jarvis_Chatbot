'use client';

import { useEffect, useRef, useState } from 'react';
import { sendMessage } from '@/lib/api';
import ChatMessageView from './ChatMessage';
import MessageInput from './MessageInput';
import WelcomeScreen from './WelcomeScreen';
import ConfirmationModal from './ConfirmationModal';
import { useChats } from '@/hooks/useChats';
import type { ChatMessage } from '@/lib/types';

export default function ChatWindow() {
  const { activeChat, newChat, appendMessage, updateMessage } = useChats();

  const [isSending, setSending] = useState(false);
  const [modalOpen] = useState(false);
  const abortRef = useRef<AbortController | null>(null);

  const bottomRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [activeChat?.messages]);

  const runPrompt = async (text: string) => {
    // cancel any inflight request
    abortRef.current?.abort();
    abortRef.current = new AbortController();
    setSending(true);

    const chatId = activeChat?.id ?? newChat(text);

    // user bubble
    const userMsg: ChatMessage = { id: crypto.randomUUID(), role: 'user', content: text };
    appendMessage(chatId, userMsg);

    // assistant placeholder — EXPLICIT pending flag
    const botId = crypto.randomUUID();
    appendMessage(chatId, { id: botId, role: 'assistant', content: '…', pending: true });

    // when streaming is enabled later, we’ll clear pending on first token
    const onToken = (delta: string) => {
      updateMessage(chatId, botId, prev => ({
        ...prev,
        pending: false,
        content: (prev.content || '') + delta
      }));
    };

    try {
      const payload = await sendMessage(text, abortRef.current.signal, onToken);

      updateMessage(chatId, botId, {
        content: payload.content,
        image: payload.image,
        attachments: payload.attachments, // <-- include attachments (image URL)
        sources: payload.sources,
        pending: false                     // <-- clear pending
      });
    } catch (err: any) {
      if (err?.name !== 'AbortError') {
        updateMessage(chatId, botId, { content: `❌ ${err.message || 'Request failed'}`, pending: false });
      }
    } finally {
      setSending(false);
    }
  };

  return (
    <main className="relative flex h-full w-full flex-col overflow-hidden bg-page text-text">
      {/* message rail */}
      <div className="flex-1 overflow-y-auto px-2">
        <div className="mx-auto max-w-chat space-y-4 py-6">
          {activeChat?.messages?.length ? (
            activeChat.messages.map(m => <ChatMessageView key={m.id} msg={m} />)
          ) : (
            <WelcomeScreen onExample={runPrompt} />
          )}
          <div ref={bottomRef} />
        </div>
      </div>

      {/* input bar */}
      <MessageInput onSend={runPrompt} disabled={isSending} />

      {/* reserved modal slot */}
      <ConfirmationModal
        open={modalOpen}
        onCancel={() => {}}
        onConfirm={() => {}}
        title="Delete conversation"
        message="Are you sure you want to permanently delete this chat?"
      />
    </main>
  );
}
