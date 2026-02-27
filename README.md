# 🧠 BrainyWorks – Smart AI CRM Platform

> **Agentic AI-Powered Sales Automation** · Convert manual sales workflows into a fully automated AI-driven sales machine.

---

## 🚀 Quick Start (Development)

### Prerequisites
- Python 3.11+
- Node.js 20+
- MongoDB (local or Atlas) 

### 1. Clone & Configure
```powershell
# Copy and fill in your API keys
cp backend/.env.example backend/.env
# Edit backend/.env with MongoDB URL, Groq API key, Twilio, etc.
```

### 2. Start Backend (Terminal 1)
```powershell
.\start-backend.ps1
# API runs at http://localhost:8000
# Swagger docs: http://localhost:8000/docs
```

### 3. Start Frontend (Terminal 2)
```powershell
.\start-frontend.ps1
# App runs at http://localhost:5173
```

---

## 🐳 Docker (Production)
```bash
docker compose up -d
# Frontend: http://localhost
# Backend: http://localhost:8000
```

---

## 🏗 Architecture

```
brainyworks1/
├── backend/                # FastAPI Python backend
│   ├── main.py             # Entry point, all routers
│   ├── app/core/           # Config, DB, Security, Dependencies
│   ├── app/models/         # Pydantic schemas (all collections)
│   ├── app/routers/        # 9 REST API router modules
│   └── app/ai/
│       ├── groq_client.py   # LLM integration (Groq)
│       ├── embeddings.py    # Sentence Transformers
│       ├── rag_service.py   # RAG pipeline
│       └── agents/          # 6 AI Agents + Orchestrator
├── frontend/               # React 18 + Vite + Tailwind
│   └── src/
│       ├── pages/           # 10 pages
│       ├── components/      # Layout (Sidebar, Navbar)
│       ├── api/             # Axios service layer
│       └── context/         # AuthContext (JWT)
├── docker-compose.yml      # Full stack Docker setup
├── start-backend.ps1       # Windows dev start script
└── start-frontend.ps1      # Windows dev start script
```

---

## 🤖 AI Agents

| Agent | Trigger | Action |
|-------|---------|--------|
| Qualification Agent | New lead | Scores 0-100 via Groq LLM |
| Chatbot Agent | User message | RAG-powered reply |
| Follow-up Agent | No reply 48h | AI follow-up message |
| Calling Agent | Score ≥ 70 | Twilio AI call |
| Reporting Agent | Weekly trigger | Analytics report |
| Insight Agent | Report request | Groq business insights |

---

## 📡 API Endpoints

| Module | Base URL |
|--------|----------|
| Auth | `/api/auth` |
| Leads | `/api/leads` |
| Conversations | `/api/conversations` |
| Campaigns | `/api/campaigns` |
| Knowledge Base | `/api/kb` |
| Analytics | `/api/analytics` |
| Calling | `/api/calls` |
| Subscriptions | `/api/subscriptions` |
| Webhooks | `/api/webhooks` |

Full interactive docs: `http://localhost:8000/docs`

---

## 💰 SaaS Plans

| Plan | Price/mo | Leads | AI Calls |
|------|----------|-------|----------|
| Starter | ₹4,999 | 500 | 50 |
| Growth | ₹12,999 | 2,000 | 200 |
| Pro | ₹29,999 | Unlimited | Unlimited |

---

## 🔐 Security
- JWT access + refresh tokens
- bcrypt password hashing
- Role-based access control (owner/manager/agent)
- Full audit logging
- Nginx security headers in production

---

## 📋 Required API Keys (backend/.env)
- `GROQ_API_KEY` – [console.groq.com](https://console.groq.com)
- `MONGODB_URL` – MongoDB Atlas or local
- `TWILIO_ACCOUNT_SID` + `TWILIO_AUTH_TOKEN` – Twilio console
- `WHATSAPP_API_TOKEN` – Meta for Developers
- `SMTP_USER` + `SMTP_PASS` – Gmail or SMTP provider

