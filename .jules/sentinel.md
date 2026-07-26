## 2026-07-26 - Path Traversal in Session ID
**Vulnerability:** The `session_id` used to construct the path for the session JSON file in `src/agent.py` was not sanitized, exposing a path traversal vulnerability where a malicious user could read or write arbitrary files on the system.
**Learning:** Unvalidated user input (like `session_id`) should never be used directly in file system operations (`os.path.join`). This is a common pattern in local applications that mistakenly trust user input or API parameters.
**Prevention:** Always validate and sanitize identifiers (e.g., using a regex like `re.sub(r"[^\w\-]", "_", identifier)`) before using them in file paths.
