# MSP Automation Copilot

Ein KI-gestützter Chat-Copilot für **Managed Service Provider**, der via [Anthropic Claude](https://www.anthropic.com/claude) und dem [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) Microsoft-365- und Windows-Server-Umgebungen verschiedener Kunden überwacht, prüft und konfiguriert.

> **UPGREAT AG Demo** · Sven Weidenmann

---

## Was kann der Copilot?

Ein MSP-Techniker stellt im Chat Fragen wie *„Wie ist der Health-Status von Müller AG?"* — Claude entscheidet autonom, welches MCP-Tool benötigt wird, das Backend führt es aus, und Claude formuliert auf Deutsch eine Antwort. Im UI werden zusätzlich die ausgeführten Tool-Calls als ausklappbare Terminal-Karten angezeigt.

| Tool | Zweck |
| ---- | ----- |
| `list_clients` | Verwaltete Kunden auflisten |
| `get_system_health` | CPU/RAM/Disk/Uptime eines Kunden abfragen |
| `run_compliance_check` | CIS-/ISO-27001-Audit ausführen |
| `deploy_security_baseline` | Microsoft Win11 Security Baseline ausrollen |
| `get_disk_alerts` | Hosts mit kritischer Plattenbelegung listen |

Zusätzlich bietet das Backend einen vollständigen **MCP JSON-RPC 2.0 Server** unter `/mcp` — andere MCP-Clients (z.B. Claude Desktop) können die Tools direkt nutzen.

---

## Architektur

```
 ┌──────────┐    ┌────────────────┐    ┌─────────────┐    ┌────────────────────┐
 │ Browser  │───▶│ FastAPI Backend│───▶│  Claude API │───▶│   MCP Tools (5x)   │
 │  React   │◀───│  /api/chat     │◀───│  sonnet-4   │◀───│ list_clients, …    │
 └──────────┘    │  /mcp (JSON-RPC│    └─────────────┘    │ system_health, …   │
                 │  /health        │                      │ compliance, …      │
                 └────────┬────────┘                      └─────────┬──────────┘
                          │                                         │
                          ▼                                         ▼
                  ┌────────────┐                       ┌──────────────────────┐
                  │ Postgres   │                       │  PowerShell / Graph  │
                  │ audit_log  │                       │  API (Produktion)    │
                  └────────────┘                       └──────────────────────┘
```

**Two-Round Tool-Use Pattern** in [`backend/chat/router.py`](backend/chat/router.py):
1. Round 1: User-Message + Tool-Definitionen → Claude
2. Falls `stop_reason == "tool_use"`: Tools ausführen → `tool_result`-Blöcke an Claude
3. Round 2: Claude formuliert finale Antwort aus den Tool-Ergebnissen

---

## Tech Stack

| Schicht   | Technologien                                                       |
| --------- | ------------------------------------------------------------------ |
| Backend   | FastAPI · Python 3.12 · SQLAlchemy 2 · asyncpg · httpx · pydantic-settings |
| Frontend  | React 18 · TypeScript · Vite · Tailwind CSS · lucide-react         |
| AI        | Anthropic Claude (`claude-sonnet-4-20250514`) Messages API         |
| Protokoll | MCP (Model Context Protocol) JSON-RPC 2.0                          |
| Daten     | PostgreSQL 16                                                      |
| Infra     | Docker · Docker Compose · Railway · GitHub Actions                 |

---

## Schnellstart

### Voraussetzungen

- Docker + Docker Compose
- Anthropic API Key ([Console](https://console.anthropic.com/settings/keys))

### Setup

```bash
# 1. Repository klonen
git clone https://github.com/<owner>/<repo>.git
cd <repo>

# 2. .env erzeugen und ausfüllen
cp .env.example .env

# 3. Sichere Secrets generieren
#    POSTGRES_PASSWORD:
openssl rand -base64 24
#    JWT_SECRET:
python -c "import secrets; print(secrets.token_urlsafe(48))"

# 4. Werte in .env eintragen — mindestens:
#    ANTHROPIC_API_KEY, POSTGRES_USER, POSTGRES_PASSWORD, JWT_SECRET

# 5. Stack starten
docker compose -f infra/docker-compose.yml --env-file .env up --build
```

Anschließend:
- Frontend → <http://localhost:3000>
- Backend Health → <http://localhost:8088/health>
- MCP Info → <http://localhost:8088/mcp>

### Lokale Entwicklung ohne Docker

```bash
# Backend (benötigt eine erreichbare Postgres-Instanz; DATABASE_URL in .env)
cd backend
pip install -r requirements.txt
uvicorn server:app --reload --port 8088

# Frontend
cd frontend
npm install
npm run dev
```

---

## Tests

```bash
cd backend
pip install pytest pytest-cov pytest-asyncio
pytest tests/ --cov=. --cov-fail-under=70
```

Die Anthropic-API wird in den Tests via `unittest.mock.patch` gemockt — kein echter API-Call und kein Token-Verbrauch.

---

## CI/CD

```
push main
   │
   ▼
┌──────┐   ┌──────┐   ┌──────────────┐   ┌──────────────┐
│ lint │──▶│ test │──▶│ docker build │──▶│ railway up   │
│ ruff │   │pytest│   │ buildx multi │   │ + healthcheck│
│ black│   │ ≥70% │   │ → ghcr.io    │   │  /health     │
└──────┘   └──────┘   └──────────────┘   └──────────────┘
```

Konfiguriert in [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml).

**Erforderliche GitHub Secrets** (`Settings → Secrets and variables → Actions`):

| Secret | Zweck |
| ------ | ----- |
| `ANTHROPIC_API_KEY` | Claude API Key |
| `DATABASE_URL` | Postgres-Connection-String für Test-Job |
| `JWT_SECRET` | JWT-Signing-Key für Test-Job |
| `RAILWAY_TOKEN` | [Railway CLI Token](https://docs.railway.app/guides/cli) |
| `BACKEND_URL` | Public URL für den Post-Deploy Healthcheck |

---

## Security & Konfiguration

- **Keine hartcodierten Credentials** im Repo — `config.py` liest ausschließlich aus Env, `docker-compose.yml` nutzt `${VAR:?error}`-Interpolation und schlägt ohne Werte fail-fast.
- `.env` ist in [`.gitignore`](.gitignore) — nur [`.env.example`](.env.example) wird versioniert.
- `JWT_SECRET` und `POSTGRES_PASSWORD` müssen für jede Umgebung neu generiert werden (siehe Setup-Schritt 3).
- Container läuft als **non-root user** ([`backend/Dockerfile`](backend/Dockerfile)).

Bei einem versehentlich committeten Secret: sofort rotieren (Anthropic Console / DB / `JWT_SECRET`) und mit [`git filter-repo`](https://github.com/newren/git-filter-repo) aus der Historie entfernen.

---

## Hinweis zur Demo

Dieses Repository **simuliert** PowerShell-Execution und Microsoft-Graph-Calls, um den Anthropic Tool-Use-Loop und die MCP-Integration ohne echte Kundenumgebung demonstrieren zu können. Alle 5 Tools in [`backend/tools/`](backend/tools/) liefern Random-Daten.

Für den Produktionseinsatz müssen sie durch echte Implementierungen ersetzt werden:

| Demo-Tool | Produktions-Implementation |
| --------- | -------------------------- |
| `list_clients` | PSA / Halo / N-able / HaloPSA REST API |
| `get_system_health` | WinRM via [`pypsrp`](https://github.com/jborean93/pypsrp) → `Get-Counter` |
| `run_compliance_check` | Microsoft Defender for Endpoint Graph API + DSC |
| `deploy_security_baseline` | Intune Graph API (`/deviceManagement/configurationPolicies`) via [`msal`](https://github.com/AzureAD/microsoft-authentication-library-for-python) |
| `get_disk_alerts` | Prometheus / Zabbix / Datadog API |

Persistenter Audit-Log ist bereits in [`backend/db/models.py`](backend/db/models.py) als `audit_log`-Tabelle modelliert — aktuell schreibt die Demo aber noch nichts hinein.

---

## Lizenz

MIT — siehe [LICENSE](LICENSE) (sofern vorhanden).
