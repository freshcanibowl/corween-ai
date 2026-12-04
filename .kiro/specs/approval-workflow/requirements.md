# Requirements (starter; Kiro validation pending)
1. WHEN an operator submits valid synthetic observation, THEN system SHALL create `pending_approval` request.
2. IF approval actor does not match synthetic owner THEN system SHALL reject without tool execution.
3. WHEN owner approves pending request THEN system SHALL create a simulated reminder with `external_effect=false`.
4. IF request was approved or rejected THEN further approvals SHALL be rejected.
5. AFTER any state change system SHALL append a chained event and allow integrity check.
6. All scenarios SHALL be testable without network or production credentials.
