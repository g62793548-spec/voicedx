#!/usr/bin/env bash
set -e

if ! curl -s http://localhost:11434 > /dev/null 2>&1; then
  echo "Error: Ollama is not running. Start it with: ollama serve"
  exit 1
fi

uvicorn app:app --host 0.0.0.0 --port 8000 --reload --timeout-keep-alive 120
