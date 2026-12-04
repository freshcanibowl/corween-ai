---
inclusion: always
---
# Security and data guardrails
Only synthetic demo records. No secrets; never check in `.env`. No outbound writes to production/cloud. Default deny, human approval before mock action, no execution on failed validation. Never claim string equality is real authentication. Require tests for bypass, replay, duplicate requests and audit tampering. Hash chains alone are not immutable storage.
