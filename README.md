# FUP Demo — AI-Powered FAQ with Traffic-Driven Ranking

A full-stack demo of **Frequently Used Prompts (FUP)** — an AI-powered alternative to traditional FAQ pages. Instead of static Q&A lists, prompts are **ranked by real user traffic** and answered **inline by GPT-4o**.

Built as a Brussels Airlines FAQ clone to demonstrate the concept.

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
frontend/               # Plain HTML/CSS/JS (no frameworks)
├── fup.html            # Main FUP page with inline AI answers
├── fup.js              # Ranking engine, search, signals, AI integration
├── fup.css             # All FUP + chatbot styles
├── chatbot.js          # Floating chatbot widget logic
├── index.html          # Traditional FAQ page (for comparison)
├── styles.css          # Base shared styles
├── script.js           # Traditional FAQ accordion logic
└── admin.html          # Admin analytics dashboard

backend/                # Python FastAPI
├── main.py             # App entry point, CORS, route mounting
├── config.py           # Settings from environment variables
├── bulk_import.py      # Script to import 300 FAQs into Cosmos DB
├── seed_data.py        # Local seed data (10 prompts for offline dev)
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable template
├── models/
│   └── prompt.py       # Pydantic models (Prompt, Signal, ChatBot, etc.)
├── routes/
│   ├── prompts.py      # CRUD + stats endpoints for prompts
│   ├── signals.py      # Signal recording endpoint
│   └── chat.py         # AI answer, follow-up, and chatbot endpoints
└── services/
    ├── ai_service.py   # Azure OpenAI GPT-4o wrapper
    ├── db_service.py   # Azure Cosmos DB NoSQL operations
    └── ranking.py      # Ranking formula: clicks × daily_relevance
```

---

## Ranking Formula

```
rank_score = clicks × daily_relevance
```

- **clicks** — incremented every time a user clicks a prompt, uses the search bar, or marks an answer as helpful
- **daily_relevance** — a multiplier (default 1.0) that can be tuned per prompt
- Prompts with more engagement naturally rise to the top

---

## Prerequisites

- **Python 3.10+**
- **Azure Subscription** with:
  - [Azure Cosmos DB for NoSQL](https://learn.microsoft.com/azure/cosmos-db/)
  - [Azure OpenAI Service](https://learn.microsoft.com/azure/ai-services/openai/) with a `gpt-4o` deployment
- **Azure CLI** logged in (`az login`) — the app uses `DefaultAzureCredential` for authentication

---

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/syedjaffar313/FUP-demo.git
cd FUP-demo
```

### 2. Provision Azure Resources

Create a Resource Group, Cosmos DB account, and Azure OpenAI resource:

```bash
# Resource Group
az group create --name fup-demo-rg --location swedencentral

# Cosmos DB (NoSQL)
az cosmosdb create --name your-cosmos-account --resource-group fup-demo-rg --kind GlobalDocumentDB
az cosmosdb sql database create --account-name your-cosmos-account --resource-group fup-demo-rg --name fup_db
az cosmosdb sql container create --account-name your-cosmos-account --resource-group fup-demo-rg --database-name fup_db --name prompts --partition-key-path /category
az cosmosdb sql container create --account-name your-cosmos-account --resource-group fup-demo-rg --database-name fup_db --name signals --partition-key-path /prompt_id

# Azure OpenAI
az cognitiveservices account create --name your-openai-account --resource-group fup-demo-rg --kind OpenAI --sku S0 --location swedencentral
az cognitiveservices account deployment create --name your-openai-account --resource-group fup-demo-rg --deployment-name gpt-4o --model-name gpt-4o --model-version 2024-08-06 --model-format OpenAI --sku-capacity 10 --sku-name Standard
```

Assign yourself the required RBAC roles:

```bash
# Get your user object ID
USER_ID=$(az ad signed-in-user show --query id -o tsv)

# Cosmos DB Data Contributor
az cosmosdb sql role assignment create --account-name your-cosmos-account --resource-group fup-demo-rg --role-definition-name "Cosmos DB Built-in Data Contributor" --principal-id $USER_ID --scope "/"

# Cognitive Services OpenAI User
OPENAI_ID=$(az cognitiveservices account show --name your-openai-account --resource-group fup-demo-rg --query id -o tsv)
az role assignment create --assignee $USER_ID --role "Cognitive Services OpenAI User" --scope $OPENAI_ID
```

### 3. Configure environment

```bash
cd backend
cp .env.example .env
```

Edit `.env` with your endpoints:

```env
COSMOS_ENDPOINT=https://your-cosmos-account.documents.azure.com:443/
COSMOS_DATABASE=fup_db
AZURE_OPENAI_ENDPOINT=https://your-openai-account.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=gpt-4o
AZURE_OPENAI_USE_AD_AUTH=true
```

> **Note:** No API keys needed — the app uses Azure AD authentication via `DefaultAzureCredential`. Just make sure you're logged in with `az login`.

### 4. Install dependencies

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 5. Import FAQ data (300 questions)

```bash
python bulk_import.py
```

This imports 300 questions across 11 categories into Cosmos DB.

### 6. Start the backend

```bash
python main.py
```

Backend runs at `http://localhost:8000`. Verify: `http://localhost:8000/api/health`

### 7. Start the frontend

```bash
cd ../frontend
python -m http.server 8080
```

Open `http://localhost:8080/fup.html` in your browser.

---

## Pages

| URL | Description |
|-----|-------------|
| `http://localhost:8080/fup.html` | **FUP page** — AI-powered prompts with ranking |
| `http://localhost:8080/index.html` | **Traditional FAQ** — classic accordion for comparison |
| `http://localhost:8080/admin.html` | **Admin dashboard** — analytics and signal monitoring |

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
| `GET` | `/api/prompts/stats/overview` | Dashboard statistics |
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
- **Auth:** Azure AD (`DefaultAzureCredential`) — no API keys stored

---

## License

MIT — use this however you want. Built as a demo to show how AI can transform static FAQs into dynamic, traffic-ranked experiences.
