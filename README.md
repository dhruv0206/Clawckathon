<div align="center">

# ClawForge

### Voice AI agents you can call, text, and chat with.

Built for the **Clawckathon 2026** hackathon.

</div>

---

> **Every business needs a team that never sleeps.** A receptionist that picks up at 3am. A sales rep that handles 50 calls at once. A support agent that remembers every past conversation. ClawForge gives you that team — AI voice agents with real phone numbers, real voices, and real-time intelligence. Anytime, anywhere. Your agent is ready in seconds — just call it and hear it work.

---

## What is ClawForge?

ClawForge is a voice AI platform built on top of **ClawHouse** and **OpenClaw**. It uses ClawHouse for managed bot hosting with persistent memory and secure isolation, **ClawdTalk** for phone calls and SMS powered by **Telnyx**, and **Resemble AI** for ultra-realistic text-to-speech voices.

Users create voice agents from the dashboard, interact with them via phone, Telegram, or the web — and manage everything from a single interface.

## Project Goals

- **Make voice AI accessible** — anyone can create a voice agent without writing code, just by describing what it should do
- **Multi-channel reach** — agents are reachable via phone call, SMS (ClawdTalk + Telnyx), Telegram, and web browser
- **Real phone numbers** — every agent gets a real Telnyx phone number that works 24/7
- **Production-ready dashboard** — full management UI with agent creation, live call monitoring, transcripts, analytics, and API key management
- **Deep integration with Clawckathon sponsors** — ClawHouse (OpenClaw) for bot hosting, ClawdTalk for telephony, Telnyx for SIP/SMS infrastructure, Resemble AI for voice cloning and TTS

## Features

| Feature | Description |
|---------|-------------|
| Agent Creation | Create agents from the dashboard — pick a template, set a personality, choose a Resemble AI voice |
| Phone Calls & SMS | Every agent gets a Telnyx phone number via ClawdTalk. Call or text it anytime |
| Telegram Bot | Interact with agents through Telegram — create agents, list them, or start calls |
| Web Voice Chat | Real-time voice conversations in the browser via LiveKit WebRTC |
| ClawHouse Bot | OpenClaw skills let you create and manage agents through the ClawHouse bot using voice or text |
| Live Dashboard | Monitor active calls, view call history, read full transcripts, track analytics |
| Composable Pipeline | Modular STT → LLM → TTS pipeline. Swap providers without changing agent logic |
| Multiple Voices | 12+ Resemble AI voices — male and female, different tones and styles |
| Function Calling | Agents can call APIs, book appointments, send SMS, and perform actions mid-conversation |

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | Next.js 16, React 19, Tailwind CSS, Better Auth | Dashboard, agent management, web voice UI |
| Backend | FastAPI, SQLAlchemy, PostgreSQL | API, agent CRUD, call management, analytics |
| Agent Runtime | Python, LiveKit Agents SDK | Real-time voice pipeline orchestration |
| LLM | Google Gemini | Conversation intelligence and function calling |
| Text-to-Speech | Resemble AI | Ultra-realistic voice synthesis with 12+ voices |
| Speech-to-Text | AssemblyAI, Deepgram | Real-time speech recognition |
| Telephony | Telnyx (via ClawdTalk) | Phone numbers, inbound/outbound calls, SMS |
| Bot Hosting | ClawHouse (OpenClaw) | Managed bot instances with persistent memory |
| Real-time | LiveKit (WebRTC) | Low-latency audio streaming for web and SIP |

## Architecture

```
                        ┌─────────────────────────────────┐
                        │           User Channels          │
                        ├─────────┬──────────┬────────────┤
                        │  Phone  │ Telegram │    Web     │
                        │  (Call/ │   Bot    │  Browser   │
                        │   SMS)  │          │            │
                        └────┬────┴────┬─────┴─────┬──────┘
                             │         │           │
                     ClawdTalk +    Telegram    LiveKit
                      Telnyx SIP    Bot API     WebRTC
                             │         │           │
                             ▼         ▼           ▼
                   ┌─────────────────────────────────────┐
                   │       ClawForge Backend (FastAPI)     │
                   │                                       │
                   │  ┌─────────┐  ┌──────────┐  ┌──────┐│
                   │  │ Agents  │  │  Calls   │  │ Auth ││
                   │  │  CRUD   │  │ Manager  │  │      ││
                   │  └────┬────┘  └────┬─────┘  └──────┘│
                   └───────┼────────────┼─────────────────┘
                           │            │
                           ▼            ▼
              ┌────────────────────────────────────┐
              │        Agent Runtime (LiveKit)       │
              │                                      │
              │   STT (AssemblyAI/Deepgram)          │
              │       ↓                              │
              │   LLM (Google Gemini)                │
              │       ↓                              │
              │   TTS (Resemble AI)                  │
              │       ↓                              │
              │   Function Calling (APIs, SMS, etc.) │
              └────────────────────────────────────┘
                           │
              ┌────────────┴────────────┐
              │     ClawHouse Bot        │
              │     (OpenClaw Skills)    │
              │                          │
              │  • Create agent skill    │
              │  • Call agent skill       │
              │  • Persistent memory     │
              └──────────────────────────┘
```

## How It Works

1. **Create an agent** — from the dashboard, pick a template (support, sales, receptionist) or describe a custom persona. Choose one of 12+ Resemble AI voices.

2. **Agent gets a phone number** — the backend provisions a Telnyx phone number via ClawdTalk and connects it to the agent's LiveKit SIP trunk.

3. **Someone calls or texts** — the call routes through Telnyx → LiveKit SIP → Agent Runtime. The agent listens (AssemblyAI STT), thinks (Gemini LLM), speaks (Resemble AI TTS), and can perform actions mid-call (function calling).

4. **Or interact via Telegram/Web/ClawHouse** — same agent, multiple channels. The Telegram bot and ClawHouse OpenClaw skills connect to the same backend API.

5. **Monitor from the dashboard** — see active calls in real time, read full transcripts, track call volume, success rates, and agent performance.

## Project Setup

### Prerequisites

- Node.js 18+
- Python 3.11+
- PostgreSQL
- LiveKit server (or LiveKit Cloud account)

### Environment Variables

**Backend** (`backend/.env`):
```env
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/clawforge
LIVEKIT_API_KEY=your_livekit_key
LIVEKIT_API_SECRET=your_livekit_secret
LIVEKIT_URL=wss://your-livekit-instance.livekit.cloud
RESEMBLE_API_KEY=your_resemble_key
TELNYX_API_KEY=your_telnyx_key
ASSEMBLYAI_API_KEY=your_assemblyai_key
GOOGLE_API_KEY=your_gemini_key
SERVICE_API_KEY=your_service_key
```

**Frontend** (`frontend/.env.local`):
```env
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5433/clawforge
BETTER_AUTH_SECRET=your_auth_secret
LIVEKIT_API_KEY=your_livekit_key
LIVEKIT_API_SECRET=your_livekit_secret
NEXT_PUBLIC_LIVEKIT_URL=wss://your-livekit-instance.livekit.cloud
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**Agent** (`agent/.env`):
```env
LIVEKIT_API_KEY=your_livekit_key
LIVEKIT_API_SECRET=your_livekit_secret
LIVEKIT_URL=wss://your-livekit-instance.livekit.cloud
RESEMBLE_API_KEY=your_resemble_key
GOOGLE_API_KEY=your_gemini_key
```

### Running Locally

```bash
# 1. Start PostgreSQL
# Make sure PostgreSQL is running on port 5432

# 2. Frontend (http://localhost:3000)
cd frontend
npm install
npm run dev

# 3. Backend (http://localhost:8000)
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux
pip install -r requirements.txt
uvicorn app.main:app --reload

# 4. Agent (connects to LiveKit)
cd agent
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python agent.py dev
```

### ClawHouse Setup

1. Create a new bot on [ClawHouse](https://clawhouse.com)
2. Add two workspace skills (prompts in `skills/` directory):
   - `clawforge-create-agent` — lets the bot create voice agents via conversation
   - `clawforge-call-agent` — lets the bot list agents and initiate calls
3. Set environment variables on the bot:
   - `CLAWFORGE_API_URL` — your backend URL
   - `CLAWFORGE_API_KEY` — your service API key

## Execution

### What we built during the hackathon

- Full-stack voice AI platform with dashboard (Next.js + FastAPI)
- Agent creation flow with template selection and Resemble AI voice picker
- Real-time voice pipeline: AssemblyAI STT → Google Gemini → Resemble AI TTS
- Telnyx phone number provisioning via ClawdTalk for every agent
- LiveKit WebRTC integration for browser-based voice calls
- Telegram bot for agent creation and management
- ClawHouse OpenClaw skills for voice-driven agent creation and calling
- Call logging, transcript storage, and analytics dashboard
- Multi-channel architecture — same agent reachable via phone, Telegram, web, and ClawHouse

---

Built at Clawckathon 2026.
