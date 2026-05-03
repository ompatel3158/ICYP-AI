# Local Agent Build Rules

## Summary
These are the strict instructions that apply to all interactions, code generation, and project updates within this workspace to ensure everything remains fully local, safe, and contained to the `B:` drive.

## Detailed Requirements

### 1. Drive Constraints (The "B Drive" Rule)
- **Strict Containment**: NEVER generate code or execute commands that save files, download caches, or create temporary data on the `C:` drive or any drive other than `B:`.
- **Absolute Paths**: Assume the workspace root is `B:\AgentWorkspace`. All cache configurations (e.g., `HF_HOME`, `PLAYWRIGHT_BROWSERS_PATH`, `TEMP`) must explicitly point to subdirectories inside this workspace.

### 2. Local AI & Tools Execution
- **LLM/Vision**: Always assume the usage of Local LM Studio models (e.g., Google Gemma 4 E2B) at `localhost:1234`.
- **Speech & Audio**: Always assume local Text-To-Speech (Voicebox) and local Speech-To-Text (e.g., SpeechRecognition/Sphinx/Whisper).
- **Automation**: Use `pyautogui` for OS control. Use browser automation (e.g., Playwright) for web searches or accessing external AI tools when necessary.

### 3. Safety, Optimization, and Security
- **Failsafes**: Always enable automation failsafes (e.g., `pyautogui.FAILSAFE = True`) to prevent runaway agents.
- **Memory Optimization**: All agent loops must implement self-summarization or pruning logic so context size stays small. Temporary files (like images or audio) MUST be deleted immediately after use.
- **Security Check**: Never run unknown scraped code directly without a sandboxed or safe confirmation.

### 4. Agent Communication Style
- **Markdown Formatting**: When generating markdown (`.md`) files, they MUST follow a specific structure: a summarized flow/overview at the very beginning, followed by the detailed explanations afterwards.
- **Suggestions & Next Steps**: ALWAYS conclude responses in chat with suggestions or the next recommended step the user should take.
- **Proactive Questioning**: Ask questions if disambiguation is needed. 
- **Web Search**: Use web search capabilities if external knowledge is required to complete a task.

