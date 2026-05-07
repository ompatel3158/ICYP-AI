
## 2024-05-07 - Vision System Disk I/O Bottleneck
**Learning:** In the local workspace environment, continuous vision polling (like capturing screenshots for the LLM inside an autonomous loop) creates significant performance penalties if standard libraries (`mss.tools.to_png`, `Image.open`) write raw captures to disk first. The penalty can be upwards of 5x slower (1.7s vs 0.3s for multiple frames) on constrained or typical setups when doing this intermediate file step prior to compression and base64 encoding.
**Action:** When working on vision pipelines or high-frequency telemetry loops, always pass raw image bytes directly from the capturing tool into in-memory buffers (like `io.BytesIO`) to perform transformations (resizing, format conversion, encoding) without writing to the disk.
