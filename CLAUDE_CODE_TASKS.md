# MSP Automation Copilot – Claude Code Tasks
**UPGREAT AG Demo · Sven Weidenmann**

---

## Projektstruktur aufbauen

```
mcp-upgreat/
├── backend/
├── frontend/
├── infra/
└── .github/workflows/
```

---

## TASK 1 – Backend Setup

**Prompt für Claude Code:**

```
Erstelle ein FastAPI-Backend in `backend/` mit folgender Struktur:

backend/
├── Dockerfile          (multi-stage: builder + runtime, non-root user, healthcheck)
├── requirements.txt    (fastapi, uvicorn[standard], pydantic-settings, httpx, sqlalchemy, asyncpg, alembic, python-jose, passlib, python-dotenv)
├── server.py           (Haupt-App)
├── config.py           (pydantic-settings: ANTHROPIC_API_KEY, DATABASE_URL, JWT_SECRET, ENVIRONMENT, ALLOWED_ORIGINS)
├── tools/
│   ├── __init__.py
│   ├── registry.py     (Tool-Registry: Liste aller MCP Tool Definitions als Dict)
│   ├── clients.py      (list_clients)
│   ├── system_health.py (get_system_health)
│   ├── compliance.py   (run_compliance_check)
│   ├── baseline.py     (deploy_security_baseline)
│   └── disk_alerts.py  (get_disk_alerts)
├── mcp/
│   ├── __init__.py
│   └── handler.py      (MCP JSON-RPC 2.0 Handler: initialize, tools/list, tools/call)
├── chat/
│   ├── __init__.py
│   └── router.py       (POST /api/chat – orchestriert Claude API + Tool execution)
└── db/
    ├── __init__.py
    └── models.py       (SQLAlchemy: AuditLog Tabelle – timestamp, tool_name, client_name, result_summary)

Anforderungen:
- CORS Middleware mit settings.allowed_origins
- GET /health → { status, env, timestamp }
- GET /mcp → Server-Info
- POST /mcp → JSON-RPC Handler
- POST /api/chat → ChatRequest(message: str, history: list) → ChatResponse(reply: str, tool_calls: list, duration_ms: int)
- Logging mit Python logging Modul (format: timestamp [LEVEL] name: message)
- Alle Tools simuliert (random Daten) – kein echter WinRM oder Graph API Call
- Tool execution in chat/router.py via tools/registry.py dispatch
- Claude API: claude-sonnet-4-20250514, max_tokens 1024, system prompt auf Deutsch, tools aus registry
- Zweistufiger Claude Call: Round 1 mit tools, Round 2 mit tool_results
- httpx.AsyncClient für Claude API Calls
```

---

## TASK 2 – Frontend Setup

**Prompt für Claude Code:**

```
Erstelle ein React + TypeScript + Vite + Tailwind CSS Frontend in `frontend/` mit folgender Struktur:

frontend/
├── package.json        (react 18, typescript, vite, tailwindcss, lucide-react, autoprefixer, postcss)
├── vite.config.ts      (proxy: /api → http://localhost:8088)
├── tailwind.config.js
├── postcss.config.js
├── tsconfig.json
├── index.html
└── src/
    ├── main.tsx
    ├── App.tsx
    ├── index.css       (tailwind directives, custom scrollbar, @keyframes fadeUp + pulseDot)
    ├── types/
    │   └── index.ts    (Message, ToolCall, ChatResponse, QuickPrompt interfaces)
    ├── api/
    │   └── client.ts   (sendChat(message, history) → fetch POST /api/chat)
    ├── hooks/
    │   └── useChat.ts  (messages state, isLoading, error, send(), clear())
    └── components/
        ├── Sidebar.tsx
        ├── Topbar.tsx
        ├── MessageBubble.tsx
        ├── ToolCallCard.tsx
        ├── WelcomeScreen.tsx
        └── InputBar.tsx

Anforderungen:
- VITE_API_URL aus .env, fallback http://localhost:8088
- useChat Hook: messages als Message[], send() fügt UserMsg ein, ruft API, fügt BotMsg ein
- Message Interface: { id, role, content, toolCalls?, durationMs?, timestamp }
- ToolCall Interface: { tool, input, result }
- Sidebar: Liste der 5 MCP Tools (list_clients, get_system_health, run_compliance_check, deploy_security_baseline, get_disk_alerts) – Klick setzt Prompt
- ToolCallCard: Header mit Tool-Name + Input + "✓ executed" Badge, Body mit pre-formatiertem Terminal-Output
- WelcomeScreen: 4 Suggestion Cards
- InputBar: text input + 4 Quick-Prompt Buttons + Send Button
- Auto-scroll zu letzter Nachricht via useRef
- Kein Design – nur Struktur und Logik, Styling kommt separat
```

---

## TASK 3 – Infra & CI/CD

**Prompt für Claude Code:**

```
Erstelle folgende Infrastruktur-Files:

infra/docker-compose.yml:
- Service "backend": build ./backend, port 8088:8088, env aus .env, depends_on db (healthy)
- Service "frontend": build ./frontend, port 3000:3000, env VITE_API_URL=http://backend:8088
- Service "db": postgres:16-alpine, port 5432, volume postgres_data, healthcheck pg_isready
- Alle Services mit restart: unless-stopped

infra/railway.toml:
- builder DOCKERFILE
- dockerfilePath backend/Dockerfile
- healthcheckPath /health
- healthcheckTimeout 30
- restartPolicyType ON_FAILURE

.github/workflows/deploy.yml mit 4 Jobs:
1. lint: ruff check + black --check auf backend/
2. test: pytest backend/tests/ --cov --cov-fail-under=70, env aus GitHub Secrets
3. build: docker/build-push-action → ghcr.io, multi-platform linux/amd64+arm64, cache via gha
4. deploy: railway up --service backend + railway up --service frontend, dann curl /health check

.env.example:
ANTHROPIC_API_KEY=sk-ant-...
DATABASE_URL=postgresql://postgres:postgres@db:5432/msp_copilot
JWT_SECRET=change-me-in-production
ENVIRONMENT=development
VITE_API_URL=http://localhost:8088
```

---

## TASK 4 – Tests

**Prompt für Claude Code:**

```
Erstelle pytest Tests in `backend/tests/`:

backend/tests/
├── __init__.py
├── conftest.py         (FastAPI TestClient fixture, override settings für Tests)
├── test_health.py      (GET /health → 200, status="ok")
├── test_mcp.py         (POST /mcp initialize, tools/list, tools/call für alle 5 Tools)
└── test_chat.py        (POST /api/chat mit gemockter Anthropic API via httpx mock)

Anforderungen:
- httpx.AsyncClient als Test-Client
- Anthropic API in Tests mocken (kein echter API Call)
- Test für jeden Tool-Namen in tools/call
- Test dass chat endpoint ChatResponse zurückgibt mit reply, tool_calls, duration_ms
- Coverage mindestens 70%
```

---

## TASK 5 – README

**Prompt für Claude Code:**

```
Erstelle README.md im Root mit:

1. Kurzbeschreibung (1 Satz): Was ist dieses Projekt?
2. Architektur ASCII-Diagramm: Browser → FastAPI → Claude API → MCP Tools → PowerShell/Graph API
3. Tech Stack Tabelle: Backend (FastAPI, Python 3.12), Frontend (React, TypeScript, Tailwind, Vite), AI (Claude claude-sonnet-4), Infra (Docker, Railway, GitHub Actions)
4. Setup in 3 Schritten: cp .env.example .env → docker compose up → Browser öffnen
5. MCP Tools Tabelle: Name | Beschreibung | Echte Implementation (Produktion)
6. CI/CD Ablauf: push main → lint → test → docker build → railway deploy
7. Hinweis: Demo simuliert PowerShell-Execution. In Produktion: WinRM via pypsrp oder Graph API via MSAL.
```

---

## Reihenfolge

```
TASK 1 → TASK 2 → TASK 3 → TASK 4 → TASK 5
```

Nach TASK 1: `cd backend && uvicorn server:app --reload` testen
Nach TASK 2: `cd frontend && npm run dev` testen
Nach TASK 3: `docker compose up` testen
