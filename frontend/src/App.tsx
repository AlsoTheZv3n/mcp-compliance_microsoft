import { useEffect, useRef, useState } from 'react';
import { Sidebar } from './components/Sidebar';
import { Topbar } from './components/Topbar';
import { MessageBubble } from './components/MessageBubble';
import { WelcomeScreen } from './components/WelcomeScreen';
import { InputBar } from './components/InputBar';
import { useChat } from './hooks/useChat';

export default function App() {
  const { messages, isLoading, error, send, clear } = useChat();
  const [preset, setPreset] = useState<string | null>(null);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  return (
    <div className="flex h-screen bg-slate-100 text-slate-800">
      <Sidebar onSelectTool={setPreset} />
      <div className="flex flex-1 flex-col">
        <Topbar onClear={clear} />
        <main className="flex-1 overflow-y-auto px-6 py-4">
          {messages.length === 0 ? (
            <WelcomeScreen onPick={(p) => send(p)} />
          ) : (
            <div className="mx-auto flex max-w-3xl flex-col gap-3">
              {messages.map((m) => (
                <MessageBubble key={m.id} message={m} />
              ))}
              {isLoading && (
                <div className="flex items-center gap-1 text-xs text-slate-500">
                  <span className="animate-pulse-dot inline-block h-2 w-2 rounded-full bg-blue-500" />
                  <span className="animate-pulse-dot inline-block h-2 w-2 rounded-full bg-blue-500" style={{ animationDelay: '120ms' }} />
                  <span className="animate-pulse-dot inline-block h-2 w-2 rounded-full bg-blue-500" style={{ animationDelay: '240ms' }} />
                  <span className="ml-2">Copilot denkt nach…</span>
                </div>
              )}
              {error && (
                <div className="rounded border border-red-200 bg-red-50 p-2 text-xs text-red-700">
                  Fehler: {error}
                </div>
              )}
              <div ref={endRef} />
            </div>
          )}
        </main>
        <InputBar
          onSend={send}
          isLoading={isLoading}
          preset={preset}
          onPresetConsumed={() => setPreset(null)}
        />
      </div>
    </div>
  );
}
