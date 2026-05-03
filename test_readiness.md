# Test Readiness Checklist

## Summary
This document lists what is already implemented and what you still need to add/configure so the local PC agent can be tested end-to-end with live visual watch, autonomous loop mode, voice input/output, internet tools, and OCR-based actions.

## Implemented in Code
- Live watch UI stream with automatic screen updates, autonomous status, and thinking window updates.
- Action marker overlay on the live image when click coordinates are available.
- Multi-session chat memory with semantic retrieval support.
- Full chat history retention per session (older messages are no longer deleted from session history).
- Autonomous loop mode with Start, Stop, Status, and Kill Switch endpoints.
- Generic local task planner that can open apps, wait for focus, type, click, and generate short prose for prompts like "write about birds".
- Browser automation hardening with persistent Playwright profile in workspace cache.
- External AI browser automation now runs non-headless with clearer login-required failure messaging.
- Multi-model routing baseline for fast and primary model usage.
- OCR click tool with fallback to vision-based coordinate estimation when local Tesseract is unavailable.

## Required Components You Need to Add or Verify

### 1. LM Studio
- Keep LM Studio server running at http://localhost:1234.
- Ensure your vision-capable model is loaded, preferably google/gemma-4-e2b.
- OpenAI-compatible endpoint must be enabled.

### 2. Voicebox TTS Endpoint
- A local TTS server must respond at http://localhost:5000/tts.
- If your Voicebox endpoint differs, update src/config.py value VOICEBOX_URL.
- If Voicebox is down, agent now falls back to offline local Windows TTS via pyttsx3.

### 3. Microphone Permissions
- Windows privacy settings must allow microphone access for Python terminal process.

### 4. Optional but Recommended: Local Tesseract Binary
- Place tesseract.exe at:
  B:\AgentWorkspace\dependencies\tesseract\tesseract.exe
- If this is missing, agent will still attempt vision fallback for click_text.

### 5. Detected Tesseract Installation
- Confirmed on your machine:
  C:\Program Files\Tesseract-OCR\tesseract.exe
- The agent now uses this path as the primary OCR executable automatically.

## Python Environment and Runtime Commands
- Activate local environment:
  .\.venv\Scripts\activate
- Install dependencies in workspace environment:
  .\.venv\Scripts\python -m pip install -r requirements.txt
- Start app:
  .\.venv\Scripts\python src/app.py

## Browser Automation Setup
- Chromium was installed in workspace cache path.
- If needed again, install with:
  set PLAYWRIGHT_BROWSERS_PATH=B:\AgentWorkspace\workspace_cache\playwright
  .\.venv\Scripts\python -m playwright install chromium

## End-to-End Test Flow
1. Open http://127.0.0.1:5050.
2. Create a new session.
3. Send a manual command and confirm chat + live watch + thinking updates.
4. Start autonomous mode with a safe goal and check iterations increase.
5. Use kill switch and confirm autonomous mode stops.
6. Test Mic button to verify local STT capture.
7. Test command that triggers click_text to validate OCR or vision fallback path.

## Notes
- Some third-party tools (for example LM Studio itself) may still write their own logs outside workspace by design.
- The agent runtime, cache paths, Playwright browser binaries, and app temp files are configured to stay inside B:\AgentWorkspace.
