## 2024-07-01 - Avoid Disk I/O for Screen Captures
**Learning:** Writing screen captures to disk (e.g. PNG format) and immediately reading them back for resizing creates a severe disk I/O bottleneck in autonomous agent loops. `mss` and `PIL` provide native in-memory integrations via `Image.frombytes` and `io.BytesIO`.
**Action:** When handling frequent, high-throughput media (like screenshots in an active loop), always map raw image bytes directly to memory buffers rather than temporary files to drastically reduce execution time and prevent disk clutter/leaks.
