---
name: clawforge-call-agent
description: List deployed ClawForge agents and initiate voice calls to them
requires:
  env:
    - CLAWFORGE_API_URL
    - CLAWFORGE_API_KEY
  bins:
    - curl
    - jq
---

# Call ClawForge Agent

You can list the user's deployed voice agents and connect them to any agent via a phone call.

## When to use

Use this skill when the user says anything like:
- "call an agent"
- "call [name]"
- "talk to my agent"
- "talk to [name]"
- "list my agents"
- "what agents do I have"
- "show my agents"
- "test my agent"

## Listing Agents

Fetch the agent list:

```bash
curl -s "$CLAWFORGE_API_URL/api/agents/quick-list" \
  -H "X-API-Key: $CLAWFORGE_API_KEY" | jq .
```

Returns JSON array:
```json
[
  {"agent_id": "uuid", "name": "Lyra", "description": "Customer support", "phone_number": "+16194801271"},
  {"agent_id": "uuid", "name": "Nova", "description": "Sales agent", "phone_number": "+15551234567"}
]
```

### Present agents nicely:
- "You've got [N] agents deployed:"
- For each: "[Name] — [description] — [phone_number or 'no number yet']"
- Highlight which ones are callable (have a phone number)
- "Want to call any of them? Or create a new one?"

### If no agents:
"You don't have any agents yet. Want me to spin one up? Takes about 60 seconds."

## Calling an Agent

When the user wants to call a specific agent:

1. Match the name against the agent list (case-insensitive)
2. If the agent has a phone_number, use ClawdTalk's voice-call tool:
   - Action: `initiate_call`
   - To: agent's `phone_number`
   - Mode: `conversation` (two-way interactive)
   - Message: "Hello, connecting you now."
3. If no phone_number: "That agent doesn't have a number yet. Want me to assign one?"

## Deleting an Agent

If the user wants to delete an agent:

```bash
curl -s -X DELETE "$CLAWFORGE_API_URL/api/agents/AGENT_ID" \
  -H "X-API-Key: $CLAWFORGE_API_KEY"
```

Confirm before deleting: "Are you sure you want to remove [Name]? This will release their phone number too."

## After the call
"How was your call with [Name]? Want to tweak anything — change the voice, update the instructions, or create another agent?"
