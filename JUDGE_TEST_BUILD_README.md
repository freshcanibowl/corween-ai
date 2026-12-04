# CorWeen AI — Judge Test Build (Windows, localhost only)

**Not an official submission. Not a Kiro-native proof. Not an externally hosted application.**

## Start (Windows 10/11)

1. Install Python 3.10 or later. No third-party Python package is required for the included Reviewer UI.
2. Extract this ZIP, open the `corween-ai` folder, double-click `RUN-JUDGE-LAB.cmd`.
3. The launcher runs the existing regression suite; on success it starts the reviewer only at `127.0.0.1:8766`.
4. Open `http://127.0.0.1:8766/lab` in your browser and keep the terminal visible.
5. Note the **one-session demo approval token** printed in your terminal. It is generated randomly and is not saved to disk.

## Five-step real synthetic demo

1. **Propose:** select `scheduled`, enter a reason, and submit. An exact action hash is created.
2. **Blocked:** open the action review page, click **Execute or test replay** before approval; the request returns `BLOCKED` (`HTTP 409`).
3. **Approve:** navigate back, review the contract, paste the one-session demo token, and type `APPROVE EXACT ACTION`.
4. **Execute:** click execute again; expect `EXECUTED ONCE`. The synthetic record version advances.
5. **Replay:** click the replay link and execute again; expect `BLOCKED`. Check the audit timeline for the action.

The execution button is intentionally a separate action after approval. If you restart the app, the stored SQLite demo actions remain in `.coai-local/` (excluded from publication). To start with a clean synthetic database, stop the server and delete that local directory.

## Explicit limitations and safety

- No patient, veterinary, commercial, or production systems are affected. The synthetic record id is `DEMO-CARE-001`.
- Local approval token proves *possession of a demo secret*, **not** human identity, organizational consent, or production authorization.
- The audit hash chain verifies local consistency; it is not externally anchored or independently immutable.
- Do not port-forward, reverse-proxy, or expose this reviewer to the public internet.
- This local test ZIP is not a judge-accessible public URL. To satisfy the event, publish an appropriate public test build or provide authenticated access through an authorized channel.
- The Audit Timeline Event Filter task remains unimplemented and reserved for authentic Kiro IDE work.
- Reused CoAi engineering components are disclosed; first-creation dates and Kiroween New Projects Only eligibility are unresolved.

## Verification

`py -3 -m unittest discover -s tests -q`

Original red-green Kiro acceptance tests are stored separately in `kiro_tasks/acceptance/` and must not be claimed as passing.

**Status:** Local test build prepared and tested; release eligibility and actual Kiro evidence remain NO-GO.
