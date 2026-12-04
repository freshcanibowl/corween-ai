# CorWeen AI Native Kiro Sprint — Requirements

**All items below are pending genuine Kiro development.** These files are prepared outside Kiro and do not count as IDE usage evidence.

## User story
As a judge, I can filter the approval audit timeline to see each phase of one protected synthetic action, without weakening hash-chain validation or changing any approval state.

## Requirements
- R1. Event filter accepts absent/all, proposed, approved, executed.
- R2. Any other value yields a predictable HTTP 400; no SQL or string interpolation risk.
- R3. Form links preserve selected action identifier and filter across navigation.
- R4. Empty filter results display accessible descriptive text.
- R5. Entire global audit chain is verified before applying any filter; corrupted chain refuses display.
- R6. Filtering remains read-only and safely HTML-escaped.
- R7. Tests cover R1-R6 with negative cases and no regression.
- R8. Kiro auto-triggered Hook run and Kiro MCP call must be observed and independently verified; local Python run alone does not satisfy R8.
