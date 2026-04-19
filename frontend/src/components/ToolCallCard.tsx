import { CheckCircle2 } from 'lucide-react';
import type { ToolCall } from '../types';

interface Props {
  call: ToolCall;
}

export function ToolCallCard({ call }: Props) {
  return (
    <div className="my-2 overflow-hidden rounded-lg border border-slate-200 bg-slate-50">
      <div className="flex items-center justify-between border-b border-slate-200 bg-white px-3 py-2">
        <div className="flex items-center gap-2 text-xs">
          <span className="font-mono font-semibold text-slate-700">{call.tool}</span>
          <span className="text-slate-400">·</span>
          <span className="font-mono text-slate-500">{JSON.stringify(call.input)}</span>
        </div>
        <span className="flex items-center gap-1 text-xs text-emerald-600">
          <CheckCircle2 size={14} /> executed
        </span>
      </div>
      <pre className="overflow-x-auto bg-slate-900 px-3 py-2 font-mono text-xs leading-relaxed text-emerald-300">
        {JSON.stringify(call.result, null, 2)}
      </pre>
    </div>
  );
}
