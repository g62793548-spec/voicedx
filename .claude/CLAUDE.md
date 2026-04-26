# CLAUDE.md — VoiceDx Prototype

## Project Overview
VoiceDx is a voice-first, offline AI diagnostic assistant for rural community health workers.
Target: Working MVP by April 27, 2025.
Hackathon: Gemma 4 Good Hackathon (Kaggle / Google DeepMind) — deadline May 18.

## What This Is
A FastAPI web app where health workers describe patient symptoms (by voice or text),
and Gemma 4 running locally via Ollama returns a structured triage: severity level,
differential diagnosis, and immediate action plan — all without internet.

---

## Tech Stack
- **Backend**: Python 3.11+, FastAPI, Uvicorn
- **LLM**: Ollama with gemma3:4b (local, offline)
- **Frontend**: Vanilla HTML/CSS/JS, Jinja2 templates
- **Voice**: Browser Web Speech API (no dependencies)
- **Config**: python-dotenv (.env file)

---

## Coding Rules

### Always
- Use async/await in FastAPI endpoints
- Return proper HTTP status codes (422 for validation, 500 for LLM errors)
- Parse LLM JSON responses with try/except — LLMs sometimes return malformed JSON
- Strip markdown fences (```json ... ```) before parsing LLM output
- Use python-dotenv to read OLLAMA_MODEL from .env
- Keep all CSS and JS in index.html (no separate files needed for MVP)

### Never
- Use a frontend framework (React, Vue) — vanilla JS only
- Add a database — in-memory/localStorage only for MVP
- Add authentication
- Call external APIs — everything must work offline

### Code Style
- Python: type hints on all function signatures
- FastAPI: use Pydantic models for request/response validation
- JS: use async/await fetch, not XMLHttpRequest
- CSS: use CSS variables for the color theme

---

## Color Theme (Dark Medical)
```css
--bg: #0a0f0a
--surface: #101810
--green: #22ff6e
--amber: #ffb830
--red: #ff4444
--text: #e8f5e8
--muted: #4a6b4a
```

---

## LLM System Prompt (use exactly)
```
You are VoiceDx, an AI diagnostic assistant for community health workers
in remote, resource-limited {setting} settings. Respond in {language}.

RULES:
- Return ONLY valid JSON, no markdown backticks, no preamble
- severity must be: LOW, MEDIUM, or HIGH
- HIGH means patient needs emergency referral IMMEDIATELY
- Be specific and practical for a non-doctor health worker
- Consider that advanced equipment may NOT be available

Return this exact JSON structure:
{{
  "severity": "LOW|MEDIUM|HIGH",
  "emergency": true|false,
  "emergencyMessage": "string or null",
  "topConditions": [
    {{"name": "string", "likelihood": "High|Medium|Low", "reasoning": "brief string"}},
    {{"name": "string", "likelihood": "High|Medium|Low", "reasoning": "brief string"}},
    {{"name": "string", "likelihood": "High|Medium|Low", "reasoning": "brief string"}}
  ],
  "immediateActions": ["string", "string", "string"],
  "referralNeeded": true|false,
  "referralUrgency": "Immediate|Within 24h|Within 1 week|Not needed",
  "reasoning": "2-3 sentence clinical reasoning string"
}}
```

---

## API Contract

### POST /analyze
**Pydantic Request Model:**
```python
class AnalyzeRequest(BaseModel):
    age: int
    sex: str  # male | female | other
    duration: str  # hours | days | week | weeks | months
    setting: str  # rural | urban | remote
    symptoms: str
    language: str = "English"
```

**Response**: JSON matching the LLM schema above, or:
```json
{"error": "description of what went wrong"}
```

---

## Demo Scenarios (hardcode these in the frontend)
```javascript
const SCENARIOS = [
  {
    name: "🧠 Meningitis Risk",
    age: 28, sex: "female", duration: "days", setting: "rural",
    symptoms: "High fever for 2 days, severe headache, stiff neck, sensitivity to bright light, nausea"
  },
  {
    name: "🦟 Malaria Suspect",
    age: 12, sex: "male", duration: "days", setting: "remote",
    symptoms: "Cyclical fever with chills every 2 days, heavy sweating, fatigue, mild headache, no appetite"
  },
  {
    name: "❤️ Chest Emergency",
    age: 55, sex: "male", duration: "hours",  setting: "rural",
    symptoms: "Crushing chest pain radiating to left arm, shortness of breath, sweating, dizziness, started 2 hours ago"
  }
]
```

---

## Error Handling Patterns

### LLM JSON parse failure
```python
try:
    text = response['message']['content']
    clean = text.replace('```json', '').replace('```', '').strip()
    result = json.loads(clean)
except (json.JSONDecodeError, KeyError) as e:
    raise HTTPException(status_code=500, detail=f"LLM response parse error: {str(e)}")
```

### Ollama not running
```python
except Exception as e:
    if "connection refused" in str(e).lower():
        raise HTTPException(status_code=503, detail="Ollama is not running. Start with: ollama serve")
    raise HTTPException(status_code=500, detail=str(e))
```

---

## File Structure to Create
```
voicedx/
├── app.py
├── templates/
│   └── index.html
├── .env
├── requirements.txt
└── run.sh
```

---

## Build Sequence
The project is built in 7 sequential prompts. Each prompt builds on the previous.
The user will say "next" to get the next prompt.

**Prompt 1** — Scaffold: project structure, requirements.txt, .env, FastAPI app serving index.html
**Prompt 2** — UI skeleton: dark dashboard, patient form, symptom textarea, buttons
**Prompt 3** — /analyze endpoint: Pydantic model, Ollama call, JSON parse, error handling
**Prompt 4** — Results rendering: severity badge, emergency alert, conditions, actions, referral
**Prompt 5** — Voice input: Web Speech API, language buttons, recording animation
**Prompt 6** — Demo scenarios + polish: 3 scenario buttons, patient counter, mobile responsive
**Prompt 7** — run.sh + README: one-command start, Ollama check, documentation

---

## Important Notes for Claude Code
- Run `pip install -r requirements.txt` after creating it
- Run `ollama pull gemma3:4b` to get the model (use gemma3:4b — gemma4 tag may not exist yet on Ollama)
- Test the /analyze endpoint with curl before building the frontend
- The UI must work in Chrome (Web Speech API has best Chrome support)
- localhost:8000 is the default port
