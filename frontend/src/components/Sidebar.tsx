import { Database, Activity, ShieldCheck, Rocket, HardDrive } from 'lucide-react';

interface Props {
  onSelectTool: (prompt: string) => void;
}

const TOOLS = [
  { name: 'list_clients', label: 'Kunden auflisten', icon: Database, prompt: 'Liste alle verwalteten Kunden auf.' },
  { name: 'get_system_health', label: 'System-Health', icon: Activity, prompt: 'Wie ist der Health-Status von Müller AG?' },
  { name: 'run_compliance_check', label: 'Compliance-Check', icon: ShieldCheck, prompt: 'Führe einen CIS-Compliance-Check für Schmidt GmbH durch.' },
  { name: 'deploy_security_baseline', label: 'Baseline ausrollen', icon: Rocket, prompt: 'Rolle die Win11-Security-Baseline auf Weber Logistik aus.' },
  { name: 'get_disk_alerts', label: 'Disk-Alerts', icon: HardDrive, prompt: 'Zeig mir die Disk-Alerts für Becker Industries.' },
];

export function Sidebar({ onSelectTool }: Props) {
  return (
    <aside className="w-64 shrink-0 border-r border-slate-200 bg-slate-50 p-4">
      <h2 className="mb-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
        MCP Tools
      </h2>
      <ul className="space-y-1">
        {TOOLS.map((t) => {
          const Icon = t.icon;
          return (
            <li key={t.name}>
              <button
                onClick={() => onSelectTool(t.prompt)}
                className="flex w-full items-center gap-2 rounded px-2 py-2 text-left text-sm hover:bg-slate-200"
              >
                <Icon size={16} className="text-slate-600" />
                <span>{t.label}</span>
              </button>
            </li>
          );
        })}
      </ul>
    </aside>
  );
}
