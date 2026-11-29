"""Non-clinical checks for the experimental *display-only* bolus UI patch.

These checks examine Swift source strings and elementary arithmetic fixtures.
They do NOT execute Loop, validate insulin dosing, or simulate a pump.
"""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
VIEW = ROOT / "Loop/Loop/Views/BolusEntryView.swift"
MODEL = ROOT / "Loop/Loop/View Models/BolusEntryViewModel.swift"


class BolusBreakdownDisplayChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.view = VIEW.read_text()
        cls.model = MODEL.read_text()

    def test_explanatory_fields_present(self):
        for fragment in (
            'informationalBolusBreakdown',
            'informationalCarbBolusAmount',
            'informationalGlucoseCorrectionAmount',
            'Overall difference (info)',
            'do not add these figures',
        ):
            self.assertIn(fragment, self.view + self.model)

    def test_invalid_ratio_suppresses_estimate(self):
        self.assertIn('gramsPerUnit.isFinite, gramsPerUnit > 0', self.model)
        self.assertIn('return grams / gramsPerUnit', self.model)

    def test_cgm_freshness_restrictions_present(self):
        for fragment in (
            '!isGlucoseDataStale',
            'latest.startDate <= date',
            'date.timeIntervalSince(latest.startDate) <= LoopCoreConstants.inputDataRecencyInterval',
        ):
            self.assertIn(fragment, self.model)

    def test_correction_uses_effective_target_and_valid_sensitivity(self):
        for fragment in (
            'effectiveGlucoseTargetRangeSchedule(presumingMealEntry:',
            'sensitivity.isFinite, sensitivity > 0',
            'return (measured - target) / sensitivity',
        ):
            self.assertIn(fragment, self.model)

    def test_synthetic_arithmetic_fixtures_not_dosing_tests(self):
        # Mathematical identity only; not Loop's dose recommendation.
        examples = ((190, 14, 190 / 14), (0, 14, 0), (70, 10, 7))
        for grams, ratio, expected in examples:
            self.assertAlmostEqual(grams / ratio, expected)

        for glucose, target, sensitivity, expected in (
            (160, 100, 40, 1.5),
            (80, 100, 40, -0.5),
            (100, 100, 40, 0.0),
        ):
            self.assertAlmostEqual((glucose - target) / sensitivity, expected)


if __name__ == "__main__":
    unittest.main()
