import type { Message } from '../types';
import { ToolCallCard } from './ToolCallCard';

interface Props {
  message: Message;
}

export function MessageBubble({ message }: Props) {
  const isUser = message.role === 'user';
  return (
    <div className={`animate-fade-up flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div className={`max-w-[80%] ${isUser ? 'order-2' : ''}`}>
        <div
          className={`rounded-2xl px-4 py-2 text-sm leading-relaxed ${
            isUser
              ? 'bg-blue-600 text-white'
              : 'bg-white text-slate-800 ring-1 ring-slate-200'
          }`}
        >
          <div className="whitespace-pre-wrap">{message.content}</div>
        </div>
        {message.toolCalls && message.toolCalls.length > 0 && (
          <div className="mt-1">
            {message.toolCalls.map((c, i) => (
              <ToolCallCard key={i} call={c} />
            ))}
          </div>
        )}
        {message.durationMs !== undefined && (
          <div className="mt-1 text-[10px] text-slate-400">
            {message.durationMs} ms
          </div>
        )}
      </div>
    </div>
  );
}
