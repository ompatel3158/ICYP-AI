# UI and Multi-Session Architecture

## Summary
To enable a chat-like interface with multiple simultaneous sessions (histories), we are introducing a lightweight local web server using `Flask`. This fulfills the requirement of making the agent "chatble" with "multi-session" capabilities, fully confined to the `B:\` drive workspace.

## Detailed Architecture

### 1. Backend (Flask)
- A local web server running on `127.0.0.1:5050`.
- **Endpoints**:
  - `GET /` : Serves the main UI (HTML/JS/CSS).
  - `GET /api/sessions` : Lists all saved sessions from the `workspace_cache/sessions/` directory.
  - `POST /api/chat` : Accepts a user prompt and a `session_id`. It invokes the `run_agent_loop` and returns the AI's textual response and actions taken.
  - `GET /api/screenshot` : Retrieves the current screen capture (base64) so the user can see what the agent sees right in the chat UI.

### 2. Multi-Session Memory
- The `Memory` class in `agent.py` is updated to accept a `session_id`.
- Instead of a single `memory.json`, all histories are now saved as individual JSON files under `B:\AgentWorkspace\workspace_cache\sessions\<session_id>.json`.
- The system automatically loads the corresponding history when a chat is resumed.

### 3. Frontend UI
- A custom, dark-mode HTML/JS interface located in `src/templates/index.html`.
- **Features**: Sidebar to list and create sessions, a main chat window for the message history, an image panel showing the agent's live screen, and a text input box to chat (with optional STT trigger).

### 4. Security & Optimization
- Binds strictly to `localhost` to ensure no external network access to the remote control server.
- Base64 images are kept optimized and immediately cleared from the buffer.
