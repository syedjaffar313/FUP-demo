# FUP Demo — AI-Powered FAQ with Traffic-Driven Ranking

A full-stack demo of **Frequently Used Prompts (FUP)** — an AI-powered alternative to traditional FAQ pages. Instead of static Q&A lists, prompts are **ranked by real user traffic** and answered **inline by GPT-4o**.

Built as a Brussels Airlines FAQ clone to demonstrate the concept.

**Live:** https://fup-demo-app.azurewebsites.net

---

## What This Does

| Feature | Description |
|---------|-------------|
| **Traffic-Driven Ranking** | Prompts rise or fall based on real clicks — the most-asked questions surface to the top |
| **Inline AI Answers** | Click any prompt → GPT-4o generates an answer in-place with a typewriter effect |
| **Follow-Up Chat** | Expand any answer into a conversation — ask follow-up questions without leaving the page |
| **Ask Anything Search Bar** | Type any question → system finds the most relevant prompt, scrolls to it, and records a ranking signal |
| **Floating AI Chatbot** | Bottom-right chatbot widget that searches all 300 prompts for context before answering |
| **Admin Dashboard** | Analytics panel with KPI cards, rankings table, signal timeline, and enhancement recommendations |
| **Traditional FAQ Page** | Side-by-side comparison with a classic accordion-style FAQ |

---

## Architecture

```
frontend/                  # Plain HTML/CSS/JS (no frameworks)
├── fup.html               # Main FUP page with inline AI answers
├── fup.js                 # Ranking engine, search, signals, AI integration
├── fup.css                # All FUP + chatbot styles
├── chatbot.js             # Floating chatbot widget logic
├── index.html             # Traditional FAQ page (for comparison)
├── styles.css             # Base shared styles
├── script.js              # Traditional FAQ accordion logic
└── admin.html             # Admin analytics dashboard

backend/                   # Python FastAPI
├── main.py                # App entry point, CORS, middleware, route mounting
├── config.py              # Pydantic settings from environment variables
├── dns_fix.py             # DNS override for corporate networks
├── bulk_import.py         # Script to import 300 FAQs into Cosmos DB
├── seed_data.py           # Local seed data (10 prompts for offline dev)
├── requirements.txt       # Python dependencies
├── models/
│   └── prompt.py          # Pydantic models (Prompt, Signal, ChatBot, etc.)
├── routes/
│   ├── prompts.py         # CRUD + stats endpoints for prompts
│   ├── signals.py         # Signal recording endpoint
│   ├── chat.py            # AI answer, follow-up, and chatbot endpoints
│   └── admin.py           # Admin authentication and session management
└── services/
    ├── ai_service.py      # Azure OpenAI GPT-4o wrapper (Azure AD auth)
    ├── db_service.py      # Azure Cosmos DB NoSQL operations + caching
    └── ranking.py         # Ranking formula: clicks × daily_relevance

.github/workflows/
└── deploy.yml             # CI/CD: auto-deploy to Azure on push to master

startup.sh                 # Azure App Service startup script
```

---

## Deployment

### How it works

Push to `master` → GitHub Actions auto-deploys to Azure App Service.

```
git add . → git commit → git push  →  GitHub Actions  →  Azure App Service
                                         (builds flat    (live at
                                          zip, deploys    fup-demo-app.
                                          via Kudu API)   azurewebsites.net)
```

The CI/CD workflow (`.github/workflows/deploy.yml`) flattens `backend/` and `frontend/` into a single directory and deploys it — no manual steps needed.

### Azure Resources

| Resource | Name | Purpose |
|----------|------|---------|
| **App Service** | `fup-demo-app` | Hosts the app (Linux, Python 3.12) |
| **Cosmos DB** | `fup-demo-cosmos` | NoSQL database (database: `fup_db`, containers: `prompts`, `signals`) |
| **Azure OpenAI** | `fup-demo-openai` | GPT-4o for answer generation |
| **Managed Identity** | SystemAssigned | Auth to Cosmos DB and OpenAI (no API keys) |

All services use **Azure AD authentication** via managed identity — no API keys are stored or needed.

---

## Ranking Formula

```
rank_score = clicks × daily_relevance
```

- **clicks** — incremented every time a user clicks a prompt, uses the search bar, or marks an answer as helpful
- **daily_relevance** — a multiplier (default 1.0) that can be tuned per prompt
- Prompts with more engagement naturally rise to the top

---

## Local Development

### Prerequisites

- **Python 3.10+**
- **Azure CLI** logged in (`az login`)
- Access to the Azure resources above

### Quick Start

```bash
git clone https://github.com/syedjaffar313/FUP-demo.git
cd FUP-demo
```

Create `backend/.env`:

```env
COSMOS_ENDPOINT=https://fup-demo-cosmos.documents.azure.com:443/
COSMOS_DATABASE=fup_db
AZURE_OPENAI_ENDPOINT=https://fup-demo-openai.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=gpt-4o
AZURE_OPENAI_USE_AD_AUTH=true
APP_ENV=development
```

Install and run:

```bash
cd backend
pip install -r requirements.txt
python main.py
```

Backend runs at `http://localhost:8000`.

> **Note:** Cosmos DB has IP-restricted access. Local development may require adding your IP to the Cosmos DB firewall, or using the seed data for offline work.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/prompts` | Get all prompts (ranked) |
| `GET` | `/api/prompts/{id}` | Get a single prompt |
| `POST` | `/api/signals/{prompt_id}` | Record a click/search/helpful signal |
| `POST` | `/api/chat/answer` | Get AI answer for a specific prompt |
| `POST` | `/api/chat/followup` | Continue a conversation on a prompt |
| `POST` | `/api/chat/bot` | Free-form chatbot (searches all prompts for context) |
| `GET` | `/api/prompts/meta/categories` | List all categories |
| `GET` | `/api/prompts/meta/analytics` | Dashboard statistics |
| `GET` | `/api/health` | Health check |

---

## How It Works

1. **User visits FUP page** → 300 prompts loaded from Cosmos DB, sorted by `clicks × daily_relevance`
2. **User clicks a prompt** → answer generated by GPT-4o, displayed inline with typewriter animation. A `click` signal is recorded.
3. **User uses search bar** → keywords matched against all prompts, best match expanded in-place, `search` signal recorded
4. **User marks answer helpful** → `helpful` signal recorded, prompt rises in ranking
5. **User uses chatbot** → free-form question sent to GPT-4o with top 5 matching prompts as context
6. **Admin checks dashboard** → sees total signals, top prompts, signal timeline, category distribution

---

## Tech Stack

- **Frontend:** HTML, CSS, JavaScript (no frameworks)
- **Backend:** Python, FastAPI, Uvicorn
- **Database:** Azure Cosmos DB for NoSQL
- **AI:** Azure OpenAI GPT-4o
- **Auth:** Azure AD managed identity — no API keys
- **CI/CD:** GitHub Actions → Kudu zipdeploy
- **Hosting:** Azure App Service (Linux)

---

## License

MIT — use this however you want. Built as a demo to show how AI can transform static FAQs into dynamic, traffic-ranked experiences.
