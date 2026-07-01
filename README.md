# 🤖 AI Assistant — Aria

A production-ready AI assistant with memory, personality, REST API, CLI, and voice support.

## Features

- **💬 Chat** — Interactive CLI with rich formatting
- **🧠 Memory** — Short-term conversation + long-term vector RAG memory
- **🎭 Personality** — Customizable via JSON config
- **🌐 API** — FastAPI REST server with auth & rate limiting
- **🎙️ Voice** — Speech-to-text and text-to-speech (optional)
- **🔒 Secure** — API keys in `.env`, never hardcoded

## Quick Start

### 1. Clone & Setup
```bash
git clone https://github.com/YOUR_USERNAME/ai-assistant.git
cd ai-assistant
python -m venv venv
source venv/bin/activate  # Windows: .\venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure
```bash
cp .env.example .env
# Edit .env with your API keys
```

### 3. Run
```bash
# CLI mode
python main.py --mode cli

# API mode
python main.py --mode api

# Voice mode
python main.py --mode voice
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/chat` | Send message, get reply |
| POST | `/remember` | Store fact in memory |
| POST | `/recall` | Search long-term memory |
| GET | `/status` | Assistant status |
| DELETE | `/memory` | Clear memory |

**Auth:** Header `X-API-Key: your-key`

## Project Structure

```
ai-assistant/
├── main.py              # Entry point
├── config.py            # Configuration
├── requirements.txt     # Dependencies
├── .env.example         # Env template
├── core/                # Core logic
│   ├── assistant.py
│   ├── personality.py
│   └── llm.py
├── memory/              # Memory systems
│   ├── vector_store.py
│   └── conversation.py
├── api/                 # REST API
│   └── server.py
├── cli/                 # CLI interface
│   └── interface.py
├── voice/               # Voice mode
│   └── voice_assistant.py
└── data/                # Data files
    └── personality.json
```

## License

MIT
