import { useState, type KeyboardEvent } from 'react';
import { Send } from 'lucide-react';
import type { QuickPrompt } from '../types';

interface Props {
  onSend: (text: string) => void;
  isLoading: boolean;
  preset?: string | null;
  onPresetConsumed?: () => void;
}

const QUICK: QuickPrompt[] = [
  { label: 'Kunden', prompt: 'Liste alle verwalteten Kunden auf.' },
  { label: 'Health', prompt: 'Wie ist der Health-Status von Müller AG?' },
  { label: 'Compliance', prompt: 'Führe einen CIS-Compliance-Check für Schmidt GmbH durch.' },
  { label: 'Alerts', prompt: 'Zeig mir die Disk-Alerts für Becker Industries.' },
];

export function InputBar({ onSend, isLoading, preset, onPresetConsumed }: Props) {
  const [text, setText] = useState('');

  if (preset && preset !== text) {
    setText(preset);
    onPresetConsumed?.();
  }

  const submit = () => {
    if (!text.trim() || isLoading) return;
    onSend(text);
    setText('');
  };

  const onKey = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      submit();
    }
  };

  return (
    <div className="border-t border-slate-200 bg-white px-6 py-3">
      <div className="mb-2 flex flex-wrap gap-2">
        {QUICK.map((q) => (
          <button
            key={q.label}
            onClick={() => onSend(q.prompt)}
            disabled={isLoading}
            className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs text-slate-600 hover:bg-slate-100 disabled:opacity-50"
          >
            {q.label}
          </button>
        ))}
      </div>
      <div className="flex items-center gap-2">
        <input
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={onKey}
          placeholder="Frag den Copilot…"
          disabled={isLoading}
          className="flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-blue-500 disabled:bg-slate-50"
        />
        <button
          onClick={submit}
          disabled={isLoading || !text.trim()}
          className="flex items-center gap-1 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
        >
          <Send size={14} /> Senden
        </button>
      </div>
    </div>
  );
}
