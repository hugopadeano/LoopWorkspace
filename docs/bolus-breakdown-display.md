# Bolus breakdown — display-only proposal

Status: display-only experimental patch. Xcode iOS Simulator compilation succeeded for previous revision; the latest change requires another build. No clinical validation. Do not deploy based on compiler success.

## Goal
Add transparent, explicitly **informational** figures to the Loop meal bolus screen:
- carbohydrate-only estimate (grams / carbohydrate ratio in force at meal time);
- theoretical glucose correction (clearly labelled, based on current glucose, applicable target and sensitivity, only when data are available);
- difference between Loop's existing recommended bolus and the carb-only estimate, labelled **overall difference** rather than a pure correction.

Do not present these calculations as an additional insulin dose.

## Implementation boundaries
- Keep the original Loop bolus recommendation unchanged.
- Do not modify dosing algorithms, pump commands, safety thresholds, automation rules or insulin delivery.
- Do not add an actionable dosing button or feed any explanatory value back into the therapeutic control path.
- Do not assume a simplified correction calculation equals Loop's actual algorithm.
- Preserve original display for missing glucose, absent carbs and unavailable settings; handle clock-dependent settings and unit conversions.

## Code pointers to inspect (upstream LoopKit/Loop)
- `Loop/Views/BolusEntryView.swift`
- `Loop/View Models/BolusEntryViewModel.swift`
- `Loop/Views/CarbEntryView.swift`

## Workspace integration
This repository uses the Loop git submodule and the `.github/workflows/build_loop.yml` step named `Customize Loop`, which applies patch files under `patches/`. The repository's `main` branch and existing production build configuration must remain unchanged.

## Required checks before any use
1. Confirm exact currently pinned Loop submodule SHA and bolus view implementation.
2. Implement only isolated UI display changes and associated unit tests.
3. Review every diff to ensure there is no dosing or command-path change.
4. Test with a simulator or disconnected pump only; use synthetic data.
5. Obtain suitable independent software and clinical review before considering deployment in a system that administers insulin.

No code patch or build has been applied by this document.

## Implemented draft (2026-11-29)
- Exact pinned Loop submodule: `813f07cb18bf0d31c2dbd720b68703e454d9691e`.
- Patch: `patches/bolus-breakdown-display.patch`.
- New read-only ViewModel property `informationalCarbBolusAmount` uses entered meal grams and the scheduled carb ratio at `entry.startDate`; returns nil for missing/invalid settings.
- New SwiftUI rows show the carb-only estimate, plus the **overall difference** between Loop's existing manual recommendation and this simplified estimate. Values are expressly labelled informational / non-additive.
- No changes to `saveAndDeliver`, `enteredBolus`, `recommendedBolus`, automatic dosing, or pump commands.
- The theoretical glucose correction has now been added as a separate *signed, informational* estimate using current glucose, applicable target and sensitivity. It intentionally excludes IOB, carbohydrate absorption, predicted glucose minima and safety protections; it is not a dose recommendation. The latest version explicitly rejects future or stale CGM samples.
- Automated GitHub checks have validated patch application, Swift parsing and Xcode iOS Simulator compilation for prior revisions. Every new change must pass the checks again; compiler success is not clinical validation.
- On the experimental branch, `build_loop.yml` now selects only `.patch` files. Separate PR checks run static validation and simulator-only compilation without IPA distribution.
- Remain on this development branch. Do not merge to `main` or install on a pump-connected Loop build without independent code review and offline testing.

## Step-by-step GitHub validation and release hold

### Static verification (safe: no pump commands or TestFlight delivery)
1. Open [draft PR #1](https://github.com/hugopadeano/LoopWorkspace/pull/1).
2. Select the **Checks** tab; find **Validate Bolus UI Patch (No Build, No Deployment)**. The workflow is triggered on pull-request updates. If absent, open [Actions](https://github.com/hugopadeano/LoopWorkspace/actions) and inspect workflow availability/settings.
3. Open its run and the **Static Patch Validation** job. Check each step: checkout, confirm pinned Loop commit, validate/apply patch, display-only boundary, summary.
4. If any step fails, do not merge or run a signed build. Copy the failing step's output into the PR for diagnosis.

### Off-device checks still required
1. A macOS/Xcode environment must compile the modified Loop source separately, without activating a pump.
2. A reviewer must independently inspect all lines changed in `BolusEntryView.swift`, `BolusEntryViewModel.swift`, and the workflow.
3. Test with synthetic data (0/190/200 g, missing/stale CGM, absent carb ratio, rate changes over the day, zero recommendation, negative overall difference, large text/VoiceOver).
4. Confirm no informational value enters `saveAndDeliver`, `enteredBolus`, `enactBolus`, automatic dosing, or pump-device APIs.
5. Seek suitable clinical/software safety review before any deployment to an insulin-delivering configuration.

### What not to do
- **Do not click Merge pull request.**
- **Do not run "4. Build Loop" on the experimental branch**: that existing workflow signs and uploads to TestFlight.
- **Do not install this experimental patch into the Loop instance connected to an Omnipod.**
- No insulin dosing advice should be inferred from the explanatory numbers.

### Current status
- Draft PR and patch committed.
- Static and simulator-compilation checks have previously succeeded. The latest changes need their own check results.
- The user reports seeing the added UI fields; this is not a systematic functional or medical safety test.
- No verified signed release or deployment has been performed by these workflows.

## Static validation result
- GitHub Actions run: https://github.com/hugopadeano/LoopWorkspace/actions/runs/46308311884
- Job `Static Patch Validation`: checkout succeeded; pinned Loop SHA check succeeded; `git apply --check` and apply succeeded; changed-file and display-only static boundaries succeeded; final summary succeeded.
- This check does **not** compile Swift, verify UI runtime behavior, check clinical safety or authorize deployment. Keep PR in draft.

## Correction estimate audit notes
- Displays `(latest valid glucose - effective target midpoint) / current insulin sensitivity` as a **signed mathematical difference**, not a recommended bolus.
- Effective glucose target considers configured overrides and meal entry; premeal override is intentionally excluded when entering a meal, following existing Loop behavior.
- Latest CGM sample is rejected if beyond input recency interval or timestamped in the future; if missing, the correction line is omitted.
- The estimate ignores IOB, predicted glucose nadir, glucose rise/fall dynamics, absorption and Loop's dosing safety limit. Never add it to a bolus amount.
- Cases still to test with synthetic data: recent/old/future timestamps, manual entry, changing schedules, temporary target override, negative result, missing schedule, unusual concentration units and large Dynamic Type text.
- New patch revision must pass simulator compile and syntax checks before acceptance. This PR remains in draft.

## Automated display fixture tests (2026-11-29)
- `tests/test_bolus_breakdown_patch.py` was added to verify source-level invariants and elementary arithmetic fixtures on synthetic data.
- The PR static workflow runs these Python tests **after** applying the Swift patch; these are NOT Swift unit tests, clinical-dose tests or device tests.
- Extra checked assertions: invalid carbohydrate ratios suppress the estimate, stale/future CGM restrictions are present, effective target schedule and sensitivity validation are used.
- A combined CI run, https://github.com/hugopadeano/LoopWorkspace/actions/runs/46312135361, failed at Xcode bundle validation: framework `CGMBLEKitG5Plugin.framework` and `AmplitudeServiceKitPlugin.framework` did not contain `Info.plist`. The separate simulator build https://github.com/hugopadeano/LoopWorkspace/actions/runs/46312135420 succeeded. This discrepancy should be investigated before any distribution.
- All changed tests are non-therapeutic. No production insulin-delivery changes.
