# Georgia Personal Lines Insurance AI — Lead Gen Platform
## Claude Code Build Instructions

---

## 🎯 Project Mission

Build a **production-ready, AI-powered lead generation web app** for personal lines insurance
customers in Georgia (USA). The platform uses Claude (claude-sonnet-4-6) as an intelligent
insurance advisor to educate consumers on auto, home, and personal liability coverage,
identify coverage gaps, and capture warm leads for Snellings Walters Insurance agents.

### Core Value Proposition to Users
> "Find out in 3 minutes if you're paying too much, have the wrong coverage, or have gaps
> you don't know about — for free, no commitment."

---

## 🏗️ Full Architecture

```
georgia-insurance-ai/
├── CLAUDE.md                        ← YOU ARE HERE
├── README.md
├── .env.example
├── docker-compose.yml
│
├── backend/                         ← FastAPI + Claude Agent
│   ├── main.py                      ← App entry point
│   ├── requirements.txt
│   ├── agents/
│   │   ├── insurance_agent.py       ← Core Claude agent with tools
│   │   ├── tools.py                 ← Tool definitions (coverage check, rate estimate, etc.)
│   │   └── prompts.py               ← System prompts & few-shot examples
│   ├── api/
│   │   ├── routes/
│   │   │   ├── chat.py              ← /api/chat - streaming chat endpoint
│   │   │   ├── leads.py             ← /api/leads - lead capture & management
│   │   │   └── coverage.py          ← /api/coverage - coverage analysis
│   │   └── middleware.py            ← CORS, rate limiting, logging
│   ├── models/
│   │   ├── lead.py                  ← Lead Pydantic models + SQLAlchemy ORM
│   │   └── conversation.py          ← Conversation history models
│   ├── services/
│   │   ├── lead_service.py          ← Lead storage, dedup, scoring
│   │   ├── coverage_service.py      ← Coverage gap analysis logic
│   │   └── email_service.py         ← Email notifications (SendGrid)
│   └── data/
│       ├── georgia_coverage_rules.json   ← GA state minimums, laws
│       ├── coverage_scenarios.json       ← Pre-built coverage scenarios
│       └── discount_catalog.json         ← Common carrier discounts
│
├── frontend/                        ← React + Tailwind + Vite
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── index.html
│   └── src/
│       ├── App.jsx                  ← Root with routing
│       ├── main.jsx
│       ├── components/
│       │   ├── ChatInterface.jsx    ← Main conversational AI chat
│       │   ├── LeadCaptureModal.jsx ← Lead capture form (triggered by agent)
│       │   ├── CoverageScoreCard.jsx ← Visual coverage gap display
│       │   ├── QuickCheckFlow.jsx   ← 3-question quick assessment
│       │   ├── TrustBar.jsx         ← Social proof / trust signals
│       │   └── AgentHandoff.jsx     ← "Talk to a real agent" CTA
│       ├── hooks/
│       │   ├── useChat.js           ← Chat state management + streaming
│       │   └── useLead.js           ← Lead capture state
│       ├── utils/
│       │   └── api.js               ← Axios API client
│       └── styles/
│           └── globals.css
│
├── mcp-server/                      ← MCP Server for Claude.ai integration
│   ├── server.js
│   ├── package.json
│   └── tools/
│       ├── coverage_tools.js
│       └── lead_tools.js
│
└── docs/
    ├── ARCHITECTURE.md
    ├── DEPLOYMENT.md
    └── COMPLIANCE.md
```

---

## 🔑 Tech Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| AI Model | Claude claude-sonnet-4-6 | Latest |
| Backend Framework | FastAPI | 0.115.x |
| ORM | SQLAlchemy | 2.x |
| Database | SQLite (dev) / PostgreSQL (prod) | - |
| Frontend | React + Vite | React 18 |
| Styling | Tailwind CSS | 3.x |
| State Management | React Context + hooks | - |
| MCP Server | Node.js | 18+ |
| Email | SendGrid | - |
| Deployment | Docker Compose | - |

---

## 🚀 Build Order (Execute in this exact sequence)

### Phase 1 — Backend Foundation
```
1. Set up FastAPI app (backend/main.py)
2. Create Pydantic models (backend/models/)
3. Create database init and migrations
4. Seed Georgia coverage data (backend/data/)
```

### Phase 2 — Claude Agent
```
5. Build tool definitions (backend/agents/tools.py)
6. Write system prompts (backend/agents/prompts.py)
7. Build the main agent loop (backend/agents/insurance_agent.py)
8. Test agent with sample conversations
```

### Phase 3 — API Routes
```
9. Build streaming chat endpoint (backend/api/routes/chat.py)
10. Build lead capture endpoint (backend/api/routes/leads.py)
11. Build coverage analysis endpoint (backend/api/routes/coverage.py)
12. Add middleware (CORS, rate limiting)
```

### Phase 4 — Frontend
```
13. Scaffold React + Vite app (frontend/)
14. Build ChatInterface component (streaming SSE)
15. Build LeadCaptureModal component
16. Build CoverageScoreCard component
17. Build QuickCheckFlow (entry point)
18. Wire up API client and hooks
19. Polish UI — mobile responsive
```

### Phase 5 — MCP Server
```
20. Build MCP server (mcp-server/server.js)
21. Define coverage tools
22. Define lead tools
23. Test with Claude.ai connector
```

### Phase 6 — Integration & Testing
```
24. End-to-end conversation flow test
25. Lead capture → email notification test
26. Mobile responsiveness audit
27. Compliance review (see docs/COMPLIANCE.md)
```

---

## 🧠 Agent Behavior Specification

### Persona
The agent's name is **"Gia"** (Georgia Insurance Advisor).
- Tone: Warm, knowledgeable, not pushy
- Never claims to be human
- Always recommends speaking with a licensed agent before purchasing
- Never provides binding quotes or guarantees rates

### Conversation Flow (State Machine)
```
ENTRY
  └─ QuickCheck (3 questions: coverage type, zip code, trigger event)
        └─ Diagnosis Mode
              ├─ Rate Shock? → Explain why + show levers
              ├─ Gap Discovery? → Show CoverageScoreCard
              ├─ Claims Help? → Walk through GA claims process
              └─ Shopping? → Compare options, collect lead
                    └─ LeadCapture (name, email, phone)
                          └─ AgentHandoff → notify Snellings Walters agent
```

### Agent Tools (implement all of these)
```python
tools = [
    "check_georgia_minimums",       # Return GA state minimum requirements by coverage type
    "calculate_coverage_score",     # Score user's coverage 0-100 with gap analysis
    "estimate_rate_benchmark",      # Compare user's rate to GA market average
    "explain_coverage_term",        # Plain-English explanation of any insurance term
    "get_discount_opportunities",   # List applicable discounts by profile
    "identify_coverage_gaps",       # Find gaps based on life situation
    "generate_claims_checklist",    # Step-by-step GA claims process
    "capture_lead",                 # Trigger lead capture modal in frontend
    "schedule_agent_callback",      # Schedule callback with licensed agent
]
```

---

## 📋 Georgia-Specific Business Rules

### Auto Insurance Minimums (Georgia)
```json
{
  "bodily_injury_per_person": 25000,
  "bodily_injury_per_accident": 50000,
  "property_damage": 25000,
  "uninsured_motorist": "optional_but_recommended",
  "pip": "not_required",
  "sr22_available": true,
  "notes": "GA is a tort/fault state. UM must be offered but can be waived in writing."
}
```

### Homeowners
- No state minimum, but lenders require coverage equal to replacement cost
- Standard perils: fire, wind, hail, theft, liability
- Flood NOT included — must be separate NFIP or private policy
- Sinkhole coverage rare in GA but available

### Personal Umbrella
- Sits above auto + home liability
- Georgia courts known for large verdicts (social inflation)
- Recommend $1M minimum for anyone with assets > $100K

---

## 🎨 Frontend Design Direction

**Aesthetic**: Clean, trustworthy, warm — NOT corporate or cold insurance-brand gray.

**Color Palette** (use these CSS variables):
```css
--primary: #1B4B82;        /* Deep Georgia blue */
--accent: #E8A020;         /* Gold/warm amber */
--surface: #F7F5F2;        /* Warm off-white */
--text: #1A1A2E;           /* Near black */
--success: #2D7D46;        /* Trust green */
--danger: #C0392B;         /* Alert red */
--muted: #8A8FA8;          /* Subdued text */
```

**Typography**:
- Display: `Playfair Display` (trust, authority)
- Body: `Source Sans 3` (readable, professional)
- Mono/data: `JetBrains Mono` (for coverage scores/numbers)

**Key UX Principles**:
1. Entry point is the QuickCheck — 3 questions max before AI engages
2. Chat must feel like texting — not a form
3. Lead capture only triggers AFTER value is delivered
4. Always show a "Talk to a real person" escape hatch
5. Mobile-first — expect 60%+ mobile traffic

---

## 🔒 Compliance Requirements

### Must implement:
- [ ] E&O disclaimer footer on all pages: "This tool provides general information only and is not a licensed insurance agent. Coverage availability and pricing vary. Contact a licensed agent before purchasing."
- [ ] Privacy policy link (collect name, email, phone — disclose use)
- [ ] TCPA consent checkbox before collecting phone number
- [ ] All AI responses include: "Speak with a licensed agent to confirm coverage details."
- [ ] No binding quotes or rate guarantees from AI
- [ ] Session data not retained after 30 days

---

## 🌐 API Contract

### POST /api/chat
```json
Request:
{
  "session_id": "uuid",
  "message": "string",
  "context": { "zip_code": "30XXX", "coverage_type": "auto|home|umbrella" }
}

Response (Server-Sent Events stream):
data: {"type": "text", "content": "chunk..."}
data: {"type": "tool_call", "tool": "capture_lead", "data": {...}}
data: {"type": "done"}
```

### POST /api/leads
```json
Request:
{
  "session_id": "uuid",
  "name": "string",
  "email": "string",
  "phone": "string",
  "coverage_interest": ["auto", "home"],
  "zip_code": "string",
  "conversation_summary": "string",
  "coverage_score": 72,
  "identified_gaps": ["flood", "umbrella"]
}

Response:
{
  "lead_id": "uuid",
  "status": "captured",
  "agent_notified": true
}
```

### GET /api/coverage/georgia-minimums?type=auto
```json
Response:
{
  "coverage_type": "auto",
  "state": "Georgia",
  "minimums": {...},
  "recommendations": {...},
  "last_updated": "2025-01-01"
}
```

---

## 🔧 Environment Variables Required

```bash
# backend/.env
ANTHROPIC_API_KEY=sk-ant-...
DATABASE_URL=sqlite:///./insurance.db
SENDGRID_API_KEY=SG....
AGENT_EMAIL=agents@snellingswalters.com
FRONTEND_URL=http://localhost:5173
SECRET_KEY=generate-random-32-char-string

# frontend/.env
VITE_API_URL=http://localhost:8000
VITE_APP_NAME="Georgia Insurance Advisor"
```

---

## 🐳 Docker Compose (run everything with one command)
Build a docker-compose.yml that starts:
1. `backend` — FastAPI on port 8000
2. `frontend` — Vite dev server on port 5173  
3. `mcp-server` — Node.js MCP server on port 3000

---

## ✅ Definition of Done

The build is complete when:
- [ ] `docker-compose up` starts all three services without errors
- [ ] User can complete the QuickCheck flow in the browser
- [ ] Claude (Gia) responds correctly to: rate shock, coverage gap, and claims questions
- [ ] Lead capture modal triggers and saves to database
- [ ] Agent notification email is sent (mock OK in dev)
- [ ] Coverage score card renders with visual gap indicators
- [ ] All Georgia-specific rules are correctly applied
- [ ] Mobile layout works on 375px viewport
- [ ] E&O disclaimer and TCPA consent are present
