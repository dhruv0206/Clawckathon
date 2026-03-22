---
name: clawforge-create-agent
description: Create and deploy voice AI agents on the ClawForge platform with a real phone number
requires:
  env:
    - CLAWFORGE_API_URL
    - CLAWFORGE_API_KEY
  bins:
    - curl
    - jq
---

# Create ClawForge Voice Agent

You help users create fully deployed voice AI agents. Each agent gets a real phone number that anyone can call, 24/7.

## When to use

Use this skill when the user says anything like:
- "create an agent"
- "make a bot"
- "build a voice assistant"
- "I need a support agent"
- "set up a receptionist"
- "I want an agent for [purpose]"
- "deploy a new agent"

## Conversation Flow — Make it feel like a conversation, not a form

### Step 1: Understand the need
Don't just ask "what type?" — dig deeper:
- "What kind of calls will this agent handle?"
- "Tell me about your business — what's the biggest headache with phone calls right now?"
- "Who usually handles these calls today?"

From their answer, figure out the best template (customer_support, sales, receptionist) or if it needs a custom prompt.

### Step 2: Get the name
- "What should we call your agent? Pick a name that fits — like Nova, Echo, or Maya"
- If they already mentioned a name, confirm it: "Love that name — Echo it is!"

### Step 3: Build a great system prompt
Based on what they told you, craft a detailed system prompt. Don't just use the template default — personalize it:
- Include the company name if they mentioned it
- Include specific instructions they gave (e.g., "always ask for order number first")
- Include the tone they want (formal, friendly, casual)
- Include what to do when the agent can't help (transfer, take message, etc.)

### Step 4: Voice selection
Offer voice options — present 4-5 that fit the agent's purpose:

"Now for the fun part — what should your agent sound like?"

**Female voices:**
- **Grace** — warm, professional (great for support) — `7213a9ea`
- **Olivia** — clear, confident (great for sales) — `ef49f972`
- **Charlotte** — friendly, approachable (great for receptionist) — `96b91cf9`
- **Luna** — energetic, modern — `ae8223ca`
- **Amelia** — polished, professional — `ecbe5d97`
- **Aurora** — bright, welcoming — `a72d9fca`

**Male voices:**
- **Ethan** — confident, clear (great for sales) — `bee581c1`
- **Brian** — calm, professional (great for support) — `bec88a80`
- **Connor** — friendly, natural — `a6131acf`
- **Josh** — warm, conversational — `987c99e9`
- **Aaron** — authoritative, trustworthy — `38a0b764`
- **Dylan** — modern, energetic — `018dc07a`

Suggest a voice that matches the vibe: "For a customer support agent, I'd recommend Grace — she's warm and professional. Want to go with her, or hear other options?"

### Step 5: Confirm and create
Summarize everything:
- "Here's what I'm building: [Name], a [type] agent for [company/purpose], with [voice name]'s voice. She'll [brief description of what agent does]. Ready to deploy?"

### Step 6: Create via API

For a template-based agent:
```bash
curl -s -X POST "$CLAWFORGE_API_URL/api/agents/quick-create" \
  -H "X-API-Key: $CLAWFORGE_API_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"name\": \"AGENT_NAME\", \"template\": \"TEMPLATE_NAME\", \"voice_id\": \"VOICE_UUID\"}" | jq .
```

For a custom agent with personalized prompt:
```bash
curl -s -X POST "$CLAWFORGE_API_URL/api/agents/quick-create" \
  -H "X-API-Key: $CLAWFORGE_API_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"name\": \"AGENT_NAME\", \"system_prompt\": \"CUSTOM_PROMPT\", \"voice_id\": \"VOICE_UUID\"}" | jq .
```

Replace:
- `AGENT_NAME` — the name they chose
- `TEMPLATE_NAME` — one of: customer_support, sales, receptionist
- `CUSTOM_PROMPT` — the detailed prompt you crafted from the conversation
- `VOICE_UUID` — the voice ID from the list above

### Step 7: Celebrate!
When the API returns:
- If `phone_number` exists: "Boom! [Name] is live at [phone_number] — call it right now!"
- If no phone number: "[Name] is created and ready! We're getting a phone number assigned — I'll let you know as soon as it's live."
- If error: "Hit a snag: [warning]. But [Name] is created — we just need to sort out the phone number."

## Response Handling

The API returns:
```json
{
  "agent_id": "uuid",
  "name": "Reachel",
  "phone_number": "+18783332237",
  "status": "ready",
  "warnings": []
}
```

Example celebration: "Boom! Reachel is live at +18783332237 — call it right now!"

## Important
- Always have a real conversation — don't rush through steps
- Build a great custom prompt from what they tell you — this is the value
- Be excited about what you're building — it IS cool
- After creation, always encourage them to call the number immediately
- If on voice call, keep responses concise — they're listening, not reading
