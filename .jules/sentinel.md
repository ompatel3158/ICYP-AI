## 2025-02-23 - [Path Traversal in Session Memory]
**Vulnerability:** User-provided `session_id` was being passed directly into `os.path.join(config.SESSIONS_DIR, f"{self.session_id}.json")` in `src/agent.py`'s `Memory` class, allowing an attacker to read/write arbitrary JSON files on the server (e.g. `session_id=../../../etc/passwd`).
**Learning:** Identifiers coming from HTTP requests/routes must be sanitized before being used in file system paths. This is a common pattern in this repository where session IDs are passed around heavily.
**Prevention:** Always validate and sanitize user-provided identifiers (e.g., `session_id`) using strict regex (like `re.sub(r"[^\w\-]", "_", identifier)`) before utilizing them in file paths to prevent path traversal vulnerabilities.
