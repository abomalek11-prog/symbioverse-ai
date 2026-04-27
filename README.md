# SymbioVerse AI - Phase 1 (Symbiont Core)

SymbioVerse AI is an agentic, local-first foundation for building a living symbiotic relationship between user and AI.

Phase 1 focuses on the **Symbiont Core**:
- Stateful agent workflows using LangGraph
- Persistent long-term memory (user profile, interactions, emotional context)
- Text + optional voice input pipeline
- Suggestions for world-building hooks (Emotion -> World)
- Privacy-first defaults, including Local Only Mode

## Project Structure

```text
symbioverse/
  agents/          # LangGraph workflow + prompting
  memory/          # Persistent memory store (SQLite + encryption-ready)
  core/            # Config, privacy guards, logging, shared schemas
  utils/           # Audio and helper utilities
  interfaces/      # Input/output contracts for external clients (mobile/game)
tests/             # Unit tests for core components
```

## Quick Start

1. Create environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
```

2. Copy environment file:

```powershell
Copy-Item .env.example .env
```

3. Run CLI prototype:

```powershell
python -m symbioverse.main
```

## Privacy Model

- `LOCAL_ONLY_MODE=true` by default
- No network model calls are allowed when local-only mode is enabled
- Sensitive text is redacted in logs where possible
- Audio processing is designed for local transcription providers

## Notes

- This phase intentionally keeps world simulation abstract through `world_building_suggestion` outputs.
- You can connect a Unity/Godot client later through APIs or IPC around the `interfaces` package.
