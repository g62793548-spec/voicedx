import json
import os
from pathlib import Path

import ollama
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma3:4b")

LANGUAGE_MAP = {
    "EN": "English",
    "HI": "Hindi",
    "SW": "Swahili",
    "ES": "Spanish",
    "FR": "French",
    "AR": "Arabic",
    "PA": "Punjabi",
}

app = FastAPI(title="VoiceDx")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
_ollama = ollama.AsyncClient()


class AnalyzeRequest(BaseModel):
    age: int
    sex: str        # male | female | other
    duration: str   # hours | days | week | weeks | months
    setting: str    # rural | urban | remote
    symptoms: str
    language: str = "English"


@app.get("/")
async def index(request: Request):
    return templates.TemplateResponse(request, "index.html")


@app.post("/analyze")
async def analyze(body: AnalyzeRequest):
    language = LANGUAGE_MAP.get(body.language.upper(), body.language)

    system_prompt = f"""You MUST respond entirely in {language}. Every field in the JSON must be written in {language} — including topConditions names, immediateActions, emergencyMessage, and reasoning. Do not use English in any field unless the language selected IS English.

You are VoiceDx, an AI diagnostic assistant for community health workers
in remote, resource-limited {body.setting} settings. Respond in {language}.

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

REMINDER: All JSON values must be in {language}. This is mandatory."""

    user_message = (
        f"Patient: {body.age} year old {body.sex}. "
        f"Symptoms for {body.duration}: {body.symptoms}"
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user",   "content": user_message},
    ]

    async def generate():
        full_text = ""
        try:
            async for chunk in await _ollama.chat(
                model=OLLAMA_MODEL, messages=messages, stream=True
            ):
                content = chunk.message.content or ""
                full_text += content
                # Each chunk keeps the connection alive — defeats the proxy timeout
                yield f"data: {json.dumps({'t': content})}\n\n"
        except Exception as e:
            err = str(e)
            status = 503 if "connection refused" in err.lower() else 500
            yield f"data: {json.dumps({'error': err, 'status': status})}\n\n"
            return

        # Parse the fully accumulated JSON
        clean = full_text.replace("```json", "").replace("```", "").strip()
        start = clean.find("{")
        end   = clean.rfind("}")
        if start == -1 or end == -1:
            yield f"data: {json.dumps({'error': 'No JSON object found in LLM response'})}\n\n"
            return
        try:
            result = json.loads(clean[start:end + 1])
            yield f"data: {json.dumps({'done': True, 'result': result})}\n\n"
        except json.JSONDecodeError as e:
            yield f"data: {json.dumps({'error': f'JSON parse error: {e}'})}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
