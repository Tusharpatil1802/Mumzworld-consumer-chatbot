# Mumzworld Consumer Chatbot

An AI-powered customer support chatbot for Mumzworld — the largest e-commerce platform for mothers and babies in the Middle East. Built with FastAPI, MongoDB, and Groq LLM with agentic tool calling.

---

## Quick Start (under 5 minutes)

### Prerequisites
- Python 3.12
- MongoDB running locally (`brew install mongodb-community && brew services start mongodb-community`)
- A free [Groq API key](https://console.groq.com)

### 1. Clone & set up environment
```bash
git clone https://github.com/Tusharpatil1802/Mumzworld-consumer-chatbot.git
cd Mumzworld-consumer-chatbot
conda create -n myenv python=3.12
conda activate myenv
pip install -r requirements.txt
```

### 2. Configure environment
```bash
cp .env.example .env
# Edit .env and add your GROQ_API_KEY
```

Your `.env` should look like:
```
GROQ_API_KEY=your_groq_api_key_here
MONGO_URI=mongodb://localhost:27017/mumzworld
PORT=8001
LLM_MODEL=meta-llama/llama-4-scout-17b-16e-instruct
```

### 3. Seed the database
```bash
python seed.py
```

### 4. Run the server
```bash
python main.py
```

Open **http://localhost:8001** in your browser.

### 5. Test it
- Enter Customer ID: `MZ-1001` (Sara Al Mansouri) or `MZ-1002` (Fatima Hassan)
- Try: "Track my order", "Order history", "Browse strollers"
- Type in Arabic to get Arabic responses

---

## Project Structure

```
Mumzworld-consumer-chatbot/
├── main.py                  # FastAPI app entry point, lifespan, routing
├── config.py                # Settings via pydantic-settings + .env
├── database.py              # MongoDB connection (Motor async driver)
├── seed.py                  # Populates DB with demo customers, orders, products
├── requirements.txt
├── frontend/
│   └── index.html           # Single-page chat UI (vanilla JS)
├── routes/
│   └── chat.py              # POST /api/chat and /api/chat/identify endpoints
├── models/
│   └── schemas.py           # Pydantic request/response schemas
├── services/
│   ├── data_service.py      # All MongoDB queries (customers, orders, products)
│   └── llm_service.py       # Groq API calls + agentic tool-calling loop
└── evals/
    └── test_chat.py          # Automated eval suite
```

---

## Architecture

**Agentic tool-calling loop** (`services/llm_service.py`)

Instead of one monolithic prompt, the LLM is given tools it can call to fetch real data from MongoDB. The loop runs up to 3 iterations:
1. User message → LLM decides which tool to call
2. Tool executes → result appended to conversation
3. LLM generates final grounded response

This means the model **cannot hallucinate order numbers or prices** — it can only use data returned by tools.

**Why Groq?** Sub-second inference latency, OpenAI-compatible API, free tier sufficient for demos.

**Why MongoDB + Motor?** Flexible schema for product catalogs, async driver compatible with FastAPI, native Arabic + English text indexes.

**Why FastAPI?** Native async, auto OpenAPI docs at `/docs`, Pydantic validation built in.

---

## Model Choice & Tradeoffs

| Model | Tool Calling | Speed | Rate Limit |
|---|---|---|---|
| `meta-llama/llama-4-scout-17b-16e-instruct` | Best | Fast | High |
| `llama-3.3-70b-versatile` | Occasional errors | Slow | Low |
| `llama-3.1-8b-instant` | Good | Very fast | Very high |

---

## Known Failure Modes

| Failure | Cause | Mitigation |
|---|---|---|
| `tool_use_failed` 400 error | Some models inject URLs into function arguments | Use `llama-4-scout`; explicit rules in system prompt |
| 429 rate limit | Groq free tier limits | Use `llama-3.1-8b-instant` for higher limits |
| Index conflict on startup | Old MongoDB text index with different field names | Run `db.products.dropIndexes()` in mongosh |
| Model asks for customer ID | Tool schema marks `customer_id` as required | Set `"required": []` — backend injects it server-side |

---

## Running Evals

```bash
conda activate myenv
python evals/test_chat.py
```

---

## Demo Customer IDs

| ID | Name | Language |
|---|---|---|
| MZ-1001 | Sara Al Mansouri | English |
| MZ-1002 | Fatima Hassan | Arabic |
| MZ-1003 | Aisha Khalid | English |
| MZ-1004 | Layla Nasser | English |

---

## Tools Used

- **Groq API** — LLM inference engine; provided sub-second responses for the agentic tool-calling loop
- **meta-llama/llama-4-scout-17b-16e-instruct** — Primary LLM; chosen for strong tool-calling accuracy and high rate limits on Groq free tier
- **FastAPI** — Python web framework; handled async routing, Pydantic validation, and OpenAPI doc generation
- **MongoDB + Motor** — Database and async driver; stored customers, orders, and products with Arabic + English text indexes
- **Pydantic / pydantic-settings** — Schema validation for API requests/responses and `.env` config loading
- **httpx** — Async HTTP client used to call the Groq API from within FastAPI
- **Claude (Anthropic)** — Development assistant; helped debug dependency conflicts, restructure project layout, fix tool schema errors, and write evals and documentation
- **Conda** — Python environment manager; isolated Python 3.12 to avoid pydantic-core build failures on Python 3.13

---

## Timeline Log

| Time | What I Was Doing | What I Produced |
|---|---|---|
| 00:00 – 00:30 | Set up repo, installed dependencies, hit Python 3.13 / pydantic-core build error | Identified need for Python 3.12 conda env |
| 00:30 – 01:00 | Created conda env, fixed pymongo/motor version mismatch (`_QUERY_OPTIONS` error) | Working dependency install |
| 01:00 – 01:30 | Created `.env`, ran server, hit `No module named 'routes'` error | Diagnosed flat file structure vs. expected package layout |
| 01:30 – 02:00 | Created `routes/`, `models/`, `services/` folders, moved files into correct structure | Server started for the first time |
| 02:00 – 02:30 | Hit MongoDB index conflict on startup, dropped indexes, reseeded database | Clean DB with 4 customers, 15 products, 6 orders |
| 02:30 – 03:00 | Fixed frontend path (`../frontend` → `frontend`), got UI loading at localhost:8001 | Chatbot UI live and responding |
| 03:00 – 03:30 | Debugged Groq model errors — decommissioned model, tool format failures, rate limits | Settled on `llama-4-scout-17b-16e-instruct` |
| 03:30 – 04:00 | Fixed `Bearer` empty key error, tool schema `required` field causing validation failures | Chat endpoint returning real order data |
| 04:00 – 04:30 | Wrote evals, updated README, added `.env.example`, pushed to GitHub | Final working submission |

---

## Prompts That Mattered

**1. The tool-calling system prompt addition**
```
The customer is already authenticated. Their customer ID is available to all
tools automatically — you NEVER need to ask the customer for their ID.
Just call the appropriate tool directly.
```
*What changed:* Without this, the model asked "Could you provide your customer ID?" on every request even though the user was already logged in. Added after observing the model ignoring session context.

**2. The grounding rule**
```
NEVER make up order numbers, products, prices, or delivery dates —
only use data returned by tools. If no data is found, say clearly
that you cannot find that information.
```
*What changed:* Early tests showed the model inventing plausible-sounding order IDs when tools returned empty. This rule combined with tool-only data access eliminated hallucination.

**3. The Arabic language instruction**
```
For Arabic-speaking customers or when they write in Arabic,
respond fully in Arabic. For English-speaking customers, respond in English.
```
*What changed:* First version only said "support Arabic." The model responded in English with Arabic product names mixed in. "Respond fully in Arabic" fixed native-language output.

**4. Tool schema `required` fix**

Changed tool definitions from `"required": ["customer_id"]` to `"required": []`.

*What changed:* After telling the model not to ask for the customer ID, it stopped passing it in tool calls — but the schema still required it, causing Groq to reject every call. Removing it from required let the backend inject it server-side securely.

**5. Eval grounding check**
```python
def contains_none_of(forbidden_phrases):
    def check(reply):
        for phrase in forbidden_phrases:
            if phrase.lower() in reply.lower():
                return False, f"Response contained forbidden phrase: '{phrase}'"
        return True, "No hallucinated phrases found"
    return check
```
*Why it mattered:* Simple string matching catches hallucinated order IDs, wrong currencies, and fabricated product names without needing an LLM judge — fast and deterministic.

---

## Dead Ends

**1. Python 3.13 + pydantic-core**
Tried installing requirements on default Anaconda Python 3.13. `pydantic-core==2.18.2` uses PyO3 0.21.1 which only supports up to Python 3.12. Build failed after compiling 50+ Rust crates. *Lesson:* Check LLM framework Python version compatibility before starting — pinned dependencies age fast.

**2. `llama3-groq-70b-8192-tool-use-preview`**
The recommended tool-use model on most Groq documentation had been decommissioned by the time of development. *Lesson:* Always verify model availability via `/v1/models` before hardcoding a model name.

**3. `llama-3.3-70b-versatile` for tool calling**
The 70b model intermittently injected markdown URLs into function call arguments, producing malformed JSON that Groq rejected. Increasing system prompt strictness helped but didn't fully fix it. *Lesson:* General-purpose large models are not always better than smaller purpose-built ones for structured tasks.

**4. Flat file structure**
The original project had all files in the root directory but `main.py` imported from `routes.chat`, `models.schemas`, and `services.data_service` — package paths that assumed subdirectories. *Lesson:* Import paths must match directory structure exactly.

**5. MongoDB index conflict**
After seeding once then changing field names from camelCase to snake_case, restarting the server hit `IndexOptionsConflict`. Motor/pymongo won't silently update conflicting indexes. *Lesson:* Schema migrations need explicit index drops.

---

## Cuts from Scope

- **Order cancellation and returns** — Read-only order data only; write operations would require auth middleware and audit logging. Would build this with a proper auth layer.
- **Push notifications for delivery updates** — Would require WebSockets or polling. Cut because it added infrastructure complexity without demonstrating the core LLM capability.
- **Product image display in chat** — Seed data includes image URLs but the UI only shows text. Would reconsider with a richer frontend framework.
- **LLM response caching** — Identical queries hit Groq every time. Redis cache with short TTL would reduce latency and rate limit pressure significantly.
- **User authentication** — Customer ID is self-reported with no password or token. A real deployment needs JWT auth — cut because the brief focused on the AI layer.

---

## Reflection

- **Surprised by model sensitivity to schema.** Removing `customer_id` from `required` in the tool definition was the difference between the chatbot working and failing — even though the backend ignored that field entirely. The LLM validates its own output against the schema before sending.

- **Surprised by how fast model deprecations happen.** The recommended Groq tool-use model was already decommissioned. In production, model version pinning with a fallback strategy is essential, not optional.

- **The agentic loop is both the strength and the weakness.** Tool calling grounds responses in real data — exactly right for order tracking. But each loop iteration is a separate API call, multiplying rate limit exposure. With more time I'd add response caching and a circuit breaker.

- **Arabic support is easier to claim than to verify.** The system prompt and bilingual data are in place, but without native Arabic speaker review or a dedicated Arabic eval dataset, multilingual support is an architectural claim, not a tested guarantee.

- **With 5 more hours:** Add JWT authentication, write 20+ eval cases with an LLM-as-judge for response quality, add Redis caching for repeated queries, set up CI that runs evals on every push, and get native Arabic speaker review of the chatbot responses.#e
