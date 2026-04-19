import { Trash2 } from 'lucide-react';

interface Props {
  onClear: () => void;
}

export function Topbar({ onClear }: Props) {
  return (
    <header className="flex items-center justify-between border-b border-slate-200 bg-white px-6 py-3">
      <div>
        <h1 className="text-base font-semibold text-slate-800">MSP Automation Copilot</h1>
        <p className="text-xs text-slate-500">UPGREAT AG · powered by Claude + MCP</p>
      </div>
      <button
        onClick={onClear}
        className="flex items-center gap-1 rounded border border-slate-300 px-2 py-1 text-xs text-slate-600 hover:bg-slate-50"
      >
        <Trash2 size={14} /> Verlauf löschen
      </button>
    </header>
  );
}
