# Bolus breakdown — display-only proposal

Status: initial display-only patch committed on experimental branch. Context checks passed; compilation, simulator tests, independent review and clinical validation NOT performed. Do not deploy to an insulin-delivering device.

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
- The theoretical glucose correction was intentionally **not implemented yet**. It requires careful validation of glucose selection, target overrides, sensitivity schedules and misleading additive interpretation.
- Pure textual validation: all three patch hunks match the pinned upstream file contents and hunk lengths. This is **not** a `git apply --check`, Swift compilation, runtime test or medical validation.
- Build workflow `.github/workflows/build_loop.yml` has an existing `Customize Loop` stage using `git apply ./patches/*`. Check its handling of the placeholder `patches/save_patches_here.md` before attempting any build. No workflow dispatched.
- Remain on this development branch. Do not merge to `main` or install on a pump-connected Loop build without independent code review and offline testing.
