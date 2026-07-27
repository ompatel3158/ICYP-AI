## 2024-05-18 - Path Traversal in Session Handling
**Vulnerability:** User-provided session_id was directly used in file paths and vector db ids.
**Learning:** Always sanitize inputs meant for local file paths and database keys to prevent unintended state manipulation or access.
**Prevention:** Sanitize identifiers via regex `re.sub(r"[^\w\-]", "_", str(identifier))` into a local variable before passing them to internal components.
