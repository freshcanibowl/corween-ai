# CorWeen AI — Genuine Kiro Test-First Sprint

**Not a simulated Kiro completion record.** These acceptance tests were authored outside Kiro and must initially be RED. The normal regression suite (`tests/`) must remain GREEN. The implementation of the new event-kind filtering feature must be made by actual Kiro IDE/CLI/Web and documented from that runtime.

## On a fresh copy, before any Kiro code changes

```powershell
py -3 -m unittest discover -s tests -q
py -3 -m unittest discover -s kiro_tasks/acceptance -p "test_*.py" -v
py -3 scripts/native_evidence.py baseline
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\Prepare-Kiro-Native.ps1
```

Expected: the main regression is GREEN and event filter acceptance is RED. The acceptance command's nonzero exit code is **expected before implementation**, not an error in the core product. Preserve this original output in `.coai-local/native-proof/`.

### In actual Kiro
Open this folder, review `.kiro/specs/corween-ai-native-sprint/`, follow `docs/CORWEEN_KIRO_PROMPT.md` and implement event-kind filtering in `aaf/reviewer.py`. Add new real regression tests under `tests/`, leaving this acceptance suite as independently written success criteria. Make sure Hook is enabled in Kiro and visibly auto-fired, and invoke `coai_verify_record_audit` in Kiro MCP. Record unmodified native logs and actual diff. Local MCP probe alone does not pass the Kiro gate.

### After Kiro
Re-run both suites. They should be GREEN. Then execute:

```powershell
py -3 scripts/native_evidence.py check
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\Restore-Public-MCP.ps1
py -3 scripts/kiro_release_snapshot.py
```

`MANUAL_REVIEW_REQUIRED` is **not** an attestation. Check actual Kiro session / Hook / MCP evidence. Keep `.coai-local/` out of Git. Do not upload source until provenance, IP rights and secret scan are verified. Do not treat the original 120 or 128 regression tests as Kiro usage proof.
