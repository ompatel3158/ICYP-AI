## 2024-05-19 - Removed Disk I/O from screen capturing
**Learning:** Frequent disk reads and writes inside the screen capture mechanism (`mss.tools.to_png` and `Image.open`) acts as a massive bottleneck because the application relies on an endless stream of screenshots.
**Action:** When working with `mss` or any high-frequency data pipeline, convert directly from memory buffers (e.g. `Image.frombytes`) to prevent blocking the OS thread with I/O calls.
