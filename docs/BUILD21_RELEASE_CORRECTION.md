# CorWeen AI Build 21 — release correction

This is a corrected **release candidate**, not proof of publication or Kiro use.

- Restored CorWeen AI branding in the static browser-only simulation.
- Changed GitHub Pages to `workflow_dispatch` only; it does not automatically deploy on push.
- The Pages job runs the Python CI gate and source-release scan before the simulation is uploaded.
- The simulation does **not** execute Python/SQLite backend actions. Real synthetic execution is only available through `RUN-JUDGE-LAB.cmd` on localhost.
- Historical `coai_*` APIs and historical engineering notes retain names as source provenance.
- This release **does not** establish New Projects Only eligibility or genuine Kiro IDE use.
- Do not submit the hackathon entry until required evidence and review are complete.
