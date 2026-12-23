"""Unit tests for seedance-cost-cli pricing math and CLI commands."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest

from seedance_cost_cli.pricing import (
    MICRO_YUAN,
    calculate_breakevens,
    compare_models,
    format_cny,
    micro,
    quote_model,
    resolve_model,
)


class PricingMathTest(unittest.TestCase):
    def test_seedance_flash_30s_vs_volcengine(self) -> None:
        sec_m = resolve_model("model-392400771926196214")
        run_m = resolve_model("model-392334768842175204")

        q_sec = quote_model(sec_m, duration_s=30, resolution="720P", ref_video=True)
        q_run = quote_model(run_m, duration_s=30, resolution="720P", ref_video=False)
        q_run_ref = quote_model(run_m, duration_s=30, resolution="720P", ref_video=True)

        self.assertTrue(q_sec.eligible)
        self.assertEqual(q_sec.total_cost_micro, micro("3.45"))
        self.assertEqual(q_sec.official_total_micro, micro("45.30"))
        self.assertAlmostEqual(q_sec.saving_pct or 0.0, (45.30 - 3.45) / 45.30 * 100, places=2)

        self.assertTrue(q_run.eligible)
        self.assertFalse(q_run_ref.eligible)
        self.assertEqual(q_run.total_cost_micro, micro("2.875"))
        self.assertLess(q_run.total_cost_micro or 0, q_sec.total_cost_micro or 0)

    def test_seedance_flagship_and_super_deal(self) -> None:
        flag_sec = resolve_model("seedance-2.6-flagship-sec")
        super_run = resolve_model("seedance-2.6-super-deal")
        flag_run = resolve_model("seedance-2.6-flagship-run")

        # 15s: Flagship per-second cheaper than Super Deal
        self.assertLess(
            quote_model(flag_sec, 15, "720P").total_cost_micro or 0,
            quote_model(super_run, 15, "720P").total_cost_micro or 0,
        )
        # 16s: Super Deal cheaper than Flagship per-second
        self.assertLess(
            quote_model(super_run, 16, "720P").total_cost_micro or 0,
            quote_model(flag_sec, 16, "720P").total_cost_micro or 0,
        )
        # Super Deal min duration is 5s
        self.assertFalse(quote_model(super_run, 4, "720P").eligible)
        # Flagship per-run excludes ref video
        self.assertFalse(quote_model(flag_run, 30, "720P", ref_video=True).eligible)
        self.assertEqual(quote_model(flag_run, 30, "720P", ref_video=False).total_cost_micro, micro("8.625"))

    def test_happywan_45s_vs_bailian(self) -> None:
        special = resolve_model("model-388373234946412546")
        per_run = resolve_model("model-391156574416556714")

        q480 = quote_model(special, 45, "480P")
        q720 = quote_model(special, 45, "720P")
        q1080 = quote_model(special, 45, "1080P")
        self.assertEqual(q480.total_cost_micro, micro("4.14"))
        self.assertEqual(q720.total_cost_micro, micro("7.245"))
        self.assertEqual(q1080.total_cost_micro, micro("12.9375"))
        self.assertEqual(q720.official_total_micro, micro("27.00"))
        self.assertAlmostEqual(q720.saving_pct or 0.0, 73.17, places=1)

        # Special requires >= 10s
        self.assertFalse(quote_model(special, 9, "720P").eligible)

        # HappyWan Per-Run 45s 720P saves 80.8% vs Bailian ¥27.00
        qr720 = quote_model(per_run, 45, "720P")
        self.assertTrue(qr720.eligible)
        self.assertEqual(qr720.total_cost_micro, micro("5.175"))
        self.assertAlmostEqual(qr720.saving_pct or 0.0, 80.83, places=1)
        self.assertFalse(quote_model(per_run, 45, "720P", ref_video=True).eligible)
        self.assertFalse(quote_model(per_run, 45, "1080P").eligible)

    def test_pixverse_kling_minimax_and_images(self) -> None:
        pix = resolve_model("model-1797423901545409")
        self.assertEqual(quote_model(pix, 60, "480P").total_cost_micro, micro("6.90"))
        self.assertEqual(quote_model(pix, 60, "720P").total_cost_micro, micro("12.42"))
        pix_1080 = quote_model(pix, 60, "1080P")
        self.assertEqual(pix_1080.total_cost_micro, micro("20.70"))
        self.assertEqual(pix_1080.official_total_micro, micro("54.00"))
        self.assertAlmostEqual(pix_1080.saving_pct or 0.0, 61.67, places=1)
        self.assertFalse(quote_model(pix, 61, "720P").eligible)

        banana = resolve_model("model-1796815661017002")
        self.assertEqual(quote_model(banana, None, "1K", runs=1).total_cost_micro, micro("0.345"))
        self.assertEqual(quote_model(banana, None, "2K", runs=1).total_cost_micro, micro("0.46"))
        self.assertEqual(quote_model(banana, None, "4K", runs=1).total_cost_micro, micro("0.69"))

        kling = resolve_model("model-390902319505469232")
        self.assertEqual(quote_model(kling, 45, "480P").total_cost_micro, micro("8.28"))
        self.assertEqual(quote_model(kling, 45, "1080P").total_cost_micro, micro("28.4625"))
        self.assertFalse(quote_model(kling, 30, "720P").eligible)

        mm = resolve_model("minimax-h3")
        self.assertEqual(quote_model(mm, 15, "768P").total_cost_micro, micro("0.65"))
        self.assertFalse(quote_model(mm, 16, "768P").eligible)

        mj = resolve_model("magic-mj")
        self.assertEqual(quote_model(mj, None, "1K", runs=2).total_cost_micro, micro("1.15"))
        self.assertEqual(quote_model(mj, None, "2K", runs=1).total_cost_micro, micro("0.92"))

        img = resolve_model("lj-image-2.6")
        self.assertEqual(quote_model(img, None, "1K", runs=4).total_cost_micro, micro("0.20"))
        self.assertEqual(quote_model(img, None, "2K", runs=1).total_cost_micro, micro("0.075"))
        self.assertEqual(quote_model(img, None, "4K", runs=1).total_cost_micro, micro("0.125"))

    def test_breakevens(self) -> None:
        points = {f"{p.per_second_slug}->{p.per_run_slug}:{p.resolution}": p for p in calculate_breakevens()}
        self.assertEqual(points["seedance-2.6-flash-sec->seedance-2.6-flash-run:720P"].cheaper_from_s, 26)
        self.assertEqual(points["seedance-2.6-flagship-sec->seedance-2.6-super-deal:720P"].cheaper_from_s, 16)
        self.assertEqual(points["seedance-2.6-flagship-sec->seedance-2.6-flagship-run:720P"].cheaper_from_s, 26)
        self.assertEqual(points["happywan-special-sec->happywan-run:720P"].cheaper_from_s, 33)
        self.assertEqual(points["happywan-special-sec->happywan-run:480P"].cheaper_from_s, 38)

    def test_compare_sorting_and_format(self) -> None:
        quotes = compare_models(duration_s=30, resolution="720P", runs=1, eligible_only=True)
        self.assertEqual(quotes[0].model.slug, "seedance-2.6-flash-run")
        self.assertEqual(format_cny(micro("2.875")), "¥2.875")
        self.assertEqual(format_cny(3 * MICRO_YUAN), "¥3.00")
        self.assertEqual(format_cny(None), "—")


class CliIntegrationTest(unittest.TestCase):
    def _run(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-m", "seedance_cost_cli", *args],
            capture_output=True,
            text=True,
        )

    def test_default_command_runs_compare(self) -> None:
        res = self._run()
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("Seedance 2.6 Flash (Per-Run)", res.stdout)
        self.assertIn("https://yw.ljvideo.cn/models", res.stdout)
        self.assertIn("https://yw.ljvideo.cn/api-docs", res.stdout)

    def test_compare_json_and_markdown(self) -> None:
        res_json = self._run("compare", "-d", "45", "-r", "720P", "--format", "json")
        self.assertEqual(res_json.returncode, 0, res_json.stderr)
        data = json.loads(res_json.stdout)
        self.assertEqual(data["results"][0]["slug"], "happywan-run")
        self.assertEqual(data["results"][0]["total_cost_cny"], 5.175)

        res_md = self._run("compare", "-d", "60", "-r", "1080P", "--format", "markdown")
        self.assertEqual(res_md.returncode, 0, res_md.stderr)
        self.assertIn("PixVerse V7 Special", res_md.stdout)
        self.assertIn("| :---", res_md.stdout)

    def test_list_breakeven_matrix_quote(self) -> None:
        self.assertEqual(self._run("list", "--format", "json").returncode, 0)
        self.assertEqual(self._run("breakeven", "--format", "markdown").returncode, 0)
        self.assertEqual(self._run("matrix", "-r", "720P").returncode, 0)

        q_ok = self._run("quote", "magic-mj", "-r", "2K", "-n", "3", "--format", "json")
        self.assertEqual(q_ok.returncode, 0, q_ok.stderr)
        self.assertEqual(json.loads(q_ok.stdout)["quote"]["total_cost_cny"], 2.76)

        q_bad = self._run("quote", "nonexistent-model")
        self.assertEqual(q_bad.returncode, 1)

        q_inel = self._run("quote", "kling-4.5-sec", "-r", "720P")
        self.assertEqual(q_inel.returncode, 2)


if __name__ == "__main__":
    unittest.main()
