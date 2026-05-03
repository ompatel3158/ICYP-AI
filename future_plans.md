# Future Plans for Local PC Agent

## Summary
The following document outlines the roadmap for expanding the Fully Contained Local PC Agent. Key focus areas are advanced memory optimization (Vector databases), visual system enhancements, secure remote monitoring within the local network, and fine-tuned browser automations. All future tasks remain strictly confined to the `B:\` drive architecture to ensure security and sandboxing.

## Current Implementation Status
- Completed: Advanced Memory Optimization (semantic memory retrieval with local SQLite vector-like index and optional LM Studio embeddings fallback).
- Completed: Secure Desktop Dashboard improvements (animated multi-panel UI, thinking window, autonomous loop controls, kill switch, and live watch API stream).
- Completed: Browser Interaction Stability baseline (persistent Playwright profile path, optional stealth support, safer URL checks).
- Completed: Multi-LLM routing baseline (primary/fast model selection and fallback routing logic).
- Completed: Enhanced Vision & OCR reliability baseline (Tesseract mode plus visual-model fallback for `click_text` when OCR binaries are absent).

---

## Detailed Plans

### 1. Advanced Memory Optimization (Vector Search)
Currently, the agent relies on an LLM-based sliding window summary which can lose nuanced context over time. 
- **Implementation**: Integrate a lightweight, fully local vector database like `ChromaDB` or `FAISS`.
- **Constraint**: Configure the database storage path strictly to `B:\AgentWorkspace\workspace_cache\vectordb`.
- **Benefit**: The agent can semantically search for past instructions or visual memories without passing huge text blobs to the local LLM.

### 2. Enhanced Vision & OCR
While Google Gemma limits are manually managed (thumbnail resizing), extracting exact text from the screen using OCR can improve precise clicking.
- **Implementation**: Introduce `Tesseract-OCR` or `EasyOCR`.
- **Logic**: Use `pytesseract` to scan the `mss` screenshot for exact bounding boxes of text, allowing the agent to call a new `click_text("Submit")` function instead of raw coordinates.
- **Constraint**: All binaries and trained models for the OCR engine must be placed in `B:\AgentWorkspace\dependencies`.

### 3. Browser Interaction Stability
The agent currently uses Playwright for basic search and form filling.
- **Implementation**: Add robust Playwright stealth plugins to bypass Captchas when interacting with other AI models or generic search engines.
- **Optimization**: Save browser context states (cookies, local storage) into a dedicated `workspace_cache/playwright_profile` folder so the agent stays logged in to essential services across reboots.

### 4. Secure Desktop Dashboard
The command-line interface provides raw logs, but a persistent GUI can make interaction easier.
- **Implementation**: Build a lightweight local Flask/FastAPI interface or a `PyQt` desktop app.
- **Features**: Real-time display of the latest screen capture, microphone status, active prompts, and a big red "KILL SWITCH" button.
- **Security Check**: The web server should bind strictly to `127.0.0.1` and never `0.0.0.1` (external network) unless explicitly authenticated to keep control local.

### 5. Multi-LLM Routing
Occasionally, Gemma may not be suited for rapid boolean decisions.
- **Implementation**: Add support into `agent.py` to ping a smaller model (e.g., `Llama-3-8B`) for quick "Yes/No/Error" routing, saving the larger context size for complex screen understanding tasks. 
- **Optimization**: This dramatically speeds up response times when complex reasoning isn't required.
