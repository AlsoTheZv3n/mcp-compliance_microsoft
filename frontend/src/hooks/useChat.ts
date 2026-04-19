import { useCallback, useState } from 'react';
import { sendChat } from '../api/client';
import type { Message } from '../types';

const uid = () => `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;

export function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const send = useCallback(
    async (text: string) => {
      const trimmed = text.trim();
      if (!trimmed || isLoading) return;

      const userMsg: Message = {
        id: uid(),
        role: 'user',
        content: trimmed,
        timestamp: new Date().toISOString(),
      };

      setError(null);
      setIsLoading(true);
      const historySnapshot = messages;
      setMessages((prev) => [...prev, userMsg]);

      try {
        const res = await sendChat(trimmed, [...historySnapshot, userMsg]);
        const botMsg: Message = {
          id: uid(),
          role: 'assistant',
          content: res.reply,
          toolCalls: res.tool_calls,
          durationMs: res.duration_ms,
          timestamp: new Date().toISOString(),
        };
        setMessages((prev) => [...prev, botMsg]);
      } catch (err) {
        setError(err instanceof Error ? err.message : String(err));
      } finally {
        setIsLoading(false);
      }
    },
    [isLoading, messages],
  );

  const clear = useCallback(() => {
    setMessages([]);
    setError(null);
  }, []);

  return { messages, isLoading, error, send, clear };
}
