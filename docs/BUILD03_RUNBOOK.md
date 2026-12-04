# CoAi — Build 03 Kiro-native readiness

## What is done
- Isolated source copy, existing Build 02 core and tests, expanded Kiro steering, new Spec for Kiro integration, Windows preflight + regression scripts.
- Hook declaration is a **candidate** configuration requiring live Kiro IDE 1.x validation. No Kiro execution is claimed.

## Manual Kiro walkthrough
1. Extract ZIP into a new folder, never overwrite Build 02.
2. Run `scripts/Build03-Verify.ps1`; inspect output.
3. Open the root folder `coai-kiroween-2026` in current Kiro IDE.
4. Inspect `.kiro/specs/kiro-native-integration/{requirements,design,tasks}.md` and steering.
5. Start a Kiro session; request a reviewed plan to improve mock approval and append tests.
6. Check if `.kiro/hooks/run-tests.json` loads. If rejected, use Kiro's own hook creation UI to regenerate the hook according to installed version.
7. Trigger Hook by making an approved code change. Save Kiro transcript or screenshot and record test output in evidence; **do not fabricate**.
8. Create an independent public GitHub repo only after open-source/IP review; review LICENSE first.

## Definition of done
- Local Python regression pass; Kiro generated a real reviewed change; Kiro Hook actually fired; Kiro-generated artifact committed with timestamp and an honest evidence receipt.

## Known limitations
- `aaf` package name retained to avoid breaking imports.
- Demo authorization is NOT authentication; audit in-memory only; mock tool is not MCP.
- The included Kiro Hook is unverified in Kiro; validate it in Kiro before claiming success.
