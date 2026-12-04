---
inclusion: always
---
# Project structure
- `aaf/` is the legacy internal Python package namespace retained for compatibility through Build 03; product brand is CoAi. Do not rename without compatibility tests.
- `tests/`: offline regression tests.
- `docs/`: implementation decisions and security boundaries.
- `evidence/`: receipts must indicate whether Kiro truly ran. Never fabricate a Kiro run.
- `.kiro/`: specs, steering and hooks.
