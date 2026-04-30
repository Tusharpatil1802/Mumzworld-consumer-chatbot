# 🤱 Mumzworld Customer Chatbot — Python / FastAPI Version

> Full Python rewrite of the Mumzworld AI chatbot. FastAPI backend, Motor async MongoDB driver, Groq LLM with agentic tool calling.

## Stack

| Layer | Technology |
|---|---|
| **API Framework** | FastAPI + Uvicorn |
| **Database** | MongoDB via Motor (async) |
| **Data Validation** | Pydantic v2 |
| **LLM** | Groq API → Llama 3.3 70B |
| **HTTP Client** | httpx (async) |
| **Config** | pydantic-settings + dotenv |
| **Frontend** | Vanilla JS single HTML file |

## Setup & Run (5 minutes)

### Prerequisites
- Python 3.10+
- MongoDB running locally (`brew services start mongodb-community`)
- Free Groq API key from [console.groq.com](https://console.groq.com)

### 1. Install dependencies
```bash
cd mumzworld-python/backend
pip install -r requirements.txt
```

### 2. Configure environment
```bash
cp .env.example .env
```
Edit `.env`:
```
MONGO_URI=mongodb://localhost:27017/mumzworld
GROQ_API_KEY=gsk_your_key_here
LLM_MODEL=llama-3.3-70b-versatile
PORT=8000
```

### 3. Seed the database
```bash
python seed/seed.py
```

### 4. Start the server
```bash
python main.py
```

### 5. Open the app
Go to **http://localhost:8000**

### Demo Customer IDs
| ID | Name | Orders |
|---|---|---|
| `MZ-1001` | Sara Al Mansouri | 4 orders (in transit, processing, 2 delivered) |
| `MZ-1002` | Fatima Hassan | 2 orders (shipped, delivered) |
| `MZ-1003` | Aisha Khalid | 0 orders |

## API Docs
FastAPI auto-generates docs at **http://localhost:8000/docs**

## Project Structure
```
backend/
├── main.py              ← FastAPI app, lifespan, routes registration
├── config.py            ← pydantic-settings (reads .env)
├── database.py          ← Motor async MongoDB connection
├── models/
│   └── schemas.py       ← Pydantic request/response models
├── routes/
│   └── chat.py          ← POST /api/chat, /identify, GET /categories
├── services/
│   ├── data_service.py  ← All MongoDB async queries
│   └── llm_service.py   ← Groq agentic loop with tool calling
└── seed/
    └── seed.py          ← Demo data population script
frontend/
└── index.html           ← Single-file chat UI
```
