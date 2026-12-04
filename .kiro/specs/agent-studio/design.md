# Design

Python `http.server` serves `web/index.html`, CSS, JS, and local-only JSON endpoints. Browser fetches from the same host, avoiding CORS configuration. Engine remains the existing synthetic, lock-protected state machine. `GET /audit` returns in-memory audit event snapshots. Browser uses `textContent` for all untrusted data to prevent HTML injection in displayed fields. No outbound network calls, cookies, persistence, telemetry, or production integrations.
