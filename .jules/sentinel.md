## 2024-07-19 - Path Traversal in File Saving and Loading
**Vulnerability:** User-provided `session_id` was used directly in file paths (e.g. `os.path.join(config.SESSIONS_DIR, f"{self.session_id}.json")`) without sanitization, leading to a path traversal vulnerability. An attacker could potentially read or write files outside of the intended directory.
**Learning:** Unsanitized user inputs used in `os.path.join` can lead to directory traversal, regardless of whether the directory is meant for "cache" or temporary files.
**Prevention:** Always sanitize identifiers like `session_id` before using them in file paths, for example by using `re.sub(r"[^\w\-]", "_", str(identifier))`.
