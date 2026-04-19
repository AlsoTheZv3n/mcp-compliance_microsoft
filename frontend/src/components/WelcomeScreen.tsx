import { Sparkles } from 'lucide-react';

interface Props {
  onPick: (prompt: string) => void;
}

const SUGGESTIONS = [
  { title: 'Kunden-Inventar', desc: 'Welche Kunden verwalten wir aktuell?', prompt: 'Liste alle verwalteten Kunden auf.' },
  { title: 'System-Health', desc: 'Aktuelle Telemetrie für einen Kunden', prompt: 'Wie ist der Health-Status von Müller AG?' },
  { title: 'Compliance-Audit', desc: 'CIS-Level1-Check ausführen', prompt: 'Führe einen CIS-Compliance-Check für Schmidt GmbH durch.' },
  { title: 'Disk-Alerts', desc: 'Hosts mit kritischer Plattenbelegung', prompt: 'Zeig mir die Disk-Alerts für Becker Industries.' },
];

export function WelcomeScreen({ onPick }: Props) {
  return (
    <div className="flex h-full flex-col items-center justify-center px-6">
      <div className="mb-3 flex items-center gap-2 text-blue-600">
        <Sparkles size={24} />
        <h2 className="text-xl font-semibold">Willkommen, Sven</h2>
      </div>
      <p className="mb-8 max-w-md text-center text-sm text-slate-500">
        Frag mich etwas über deine Kunden, oder wähle einen der folgenden Vorschläge.
      </p>
      <div className="grid w-full max-w-2xl grid-cols-1 gap-3 sm:grid-cols-2">
        {SUGGESTIONS.map((s) => (
          <button
            key={s.title}
            onClick={() => onPick(s.prompt)}
            className="rounded-xl border border-slate-200 bg-white p-4 text-left transition hover:border-blue-400 hover:shadow-sm"
          >
            <div className="text-sm font-semibold text-slate-800">{s.title}</div>
            <div className="mt-1 text-xs text-slate-500">{s.desc}</div>
          </button>
        ))}
      </div>
    </div>
  );
}
