"""Unit tests for cost calculator and 9:16 Russian video pipeline orchestrator."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from pipeline.cost_calculator import calculate_cost, compare_all_presets
from pipeline.orchestrator import (
    VideoJobConfig,
    estimate_speech_duration_sec,
    normalize_russian_stresses,
    run_pipeline,
)


class TestCostCalculator(unittest.TestCase):
    def test_hybrid_target_fits_120_rub_budget(self) -> None:
        res = calculate_cost("hybrid_target", duration_sec=60.0, usd_to_rub=92.0)
        self.assertLessEqual(res.rub_per_min, 120.0)
        self.assertTrue(res.within_target_120_rub)

    def test_omni_flash_exceeds_120_rub_budget(self) -> None:
        res = calculate_cost("omni_flash", duration_sec=60.0, usd_to_rub=92.0)
        self.assertGreater(res.rub_per_min, 300.0)
        self.assertFalse(res.within_target_120_rub)

    def test_compare_all_presets_returns_four_options(self) -> None:
        rows = compare_all_presets(duration_sec=60.0, usd_to_rub=92.0)
        self.assertEqual(len(rows), 4)


class TestOrchestrator(unittest.TestCase):
    def test_russian_stress_normalization(self) -> None:
        out = normalize_russian_stresses("Эта сыворотка стоит меньше, чем доставка из каталога.")
        self.assertIn("с+ыворотка", out)
        self.assertIn("ст+оит", out)
        self.assertIn("дост+авка", out)

    def test_duration_estimation(self) -> None:
        sec = estimate_speech_duration_sec(" ".join(["слово"] * 135))
        self.assertAlmostEqual(sec, 60.0, delta=0.5)

    def test_dry_run_pipeline_writes_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = VideoJobConfig(
                script_ru="Привет! Эта сыворотка реально стоит внимания, быстрая доставка.",
                person_ref_image="person.jpg",
                product_ref_image="product.png",
                preset="hybrid_target",
                output_dir=tmp,
                dry_run=True,
            )
            report = run_pipeline(cfg)
            self.assertEqual(report.aspect_ratio, "9:16")
            self.assertEqual(len(report.stages), 4)
            self.assertTrue(report.within_budget_120_rub)
            saved = Path(tmp) / "run_report.json"
            self.assertTrue(saved.exists())
            parsed = json.loads(saved.read_text(encoding="utf-8"))
            self.assertEqual(parsed["preset"], "hybrid_target")


if __name__ == "__main__":
    unittest.main()
