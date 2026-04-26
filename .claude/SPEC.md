# VoiceDx — Prototype Spec (MVP by April 27)

## What We're Building
A voice-first, offline AI diagnostic assistant for rural community health workers.
Health worker speaks symptoms → Gemma 4 returns triage, differential diagnosis, action plan.

---

## MVP Scope (April 27 Deadline)

### IN SCOPE ✅
- Voice input via browser Web Speech API
- Text input fallback
- Patient form (age, sex, duration, setting)
- AI diagnosis via Ollama + Gemma 4 E4B (local)
- JSON response rendering: severity, conditions, actions, referral
- 3 demo scenarios (pre-filled)
- Basic multilingual support (EN, HI, SW, ES)
- Dark medical dashboard UI
- FastAPI backend + Jinja2 frontend

### OUT OF SCOPE ❌ (save for May 15 production)
- Fine-tuning with Unsloth
- Whisper offline voice transcription
- PWA / service worker offline caching
- Mobile app (Cactus/LiteRT)
- Patient history / database
- Auth / multi-user
- Clinical dataset integration
- Real benchmarks

---

## Tech Stack

| Layer | Tool | Why |
|-------|------|-----|
| LLM | Ollama + Gemma 4 E4B | Local, offline, hackathon-aligned |
| Backend | FastAPI (Python) | Fast to build, async |
| Frontend | Vanilla HTML/CSS/JS | No build step needed |
| Templates | Jinja2 | Served by FastAPI |
| Voice | Web Speech API | Zero dependencies |
| Env | python-dotenv | Clean config |

---

## File Structure
```
voicedx/
├── app.py              # FastAPI app + /analyze endpoint
├── templates/
│   └── index.html      # Full UI
├── static/
│   └── style.css       # (optional, can be inline)
├── .env                # OLLAMA_MODEL=gemma3:4b
├── requirements.txt    # fastapi uvicorn ollama jinja2 python-dotenv
├── run.sh              # One-command start
└── README.md
```

---

## API Contract

### POST /analyze
**Request:**
```json
{
  "age": 35,
  "sex": "female",
  "duration": "days",
  "setting": "rural",
  "symptoms": "high fever, stiff neck, sensitivity to light",
  "language": "English"
}
```

**Response:**
```json
{
  "severity": "HIGH",
  "emergency": true,
  "emergencyMessage": "Possible meningitis. Refer immediately.",
  "topConditions": [
    {"name": "Bacterial Meningitis", "likelihood": "High"},
    {"name": "Viral Meningitis", "likelihood": "Medium"},
    {"name": "Severe Malaria", "likelihood": "Low"}
  ],
  "immediateActions": [
    "Keep patient calm and lying down",
    "Do not give aspirin",
    "Refer to hospital within 1 hour"
  ],
  "referralNeeded": true,
  "referralUrgency": "Immediate",
  "reasoning": "Triad of fever, neck stiffness, photophobia is classic meningism..."
}
```

---

## System Prompt (Core IP)
```
You are VoiceDx, an AI diagnostic assistant for community health workers
in remote, resource-limited settings. Respond in {language}.

Rules:
- Return ONLY valid JSON, no markdown
- Severity: LOW / MEDIUM / HIGH
- HIGH = immediate emergency referral required
- Be practical for a non-doctor health worker
- Consider {setting} resource constraints

JSON schema: {severity, emergency, emergencyMessage, topConditions[{name,likelihood}], immediateActions[], referralNeeded, referralUrgency, reasoning}
```

---

## Demo Scenarios
1. **Meningitis Risk** — 28F, 2 days, fever + stiff neck + photophobia → HIGH
2. **Malaria Suspect** — 12M, 5 days, cyclical fever + chills + sweating → MEDIUM
3. **Chest Emergency** — 55M, hours, crushing chest pain + left arm pain → HIGH

---

## Prompt Sequence (7 prompts, ~4 hours total)
See CLAUDE.md for exact prompts.
Say "next" to get each prompt one at a time.
