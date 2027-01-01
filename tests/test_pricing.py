"""Unit tests for seedance-cost-cli 2027-01-01 live credit pricing and CLI commands."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest

from seedance_cost_cli.pricing import (
    BENCHMARK_GUIDE_URL,
    MICRO_CREDIT,
    calculate_breakevens,
    compare_models,
    format_credits,
    format_usd,
    micro,
    quote_model,
    resolve_model,
)


class PricingMathTest(unittest.TestCase):
    def test_seedance_flash_30s_vs_relays(self) -> None:
        sec_m = resolve_model("model-392400771926196214")
        run_m = resolve_model("model-392334768842175204")

        q_sec = quote_model(sec_m, duration_s=30, resolution="720P", ref_video=True)
        q_run = quote_model(run_m, duration_s=30, resolution="720P", ref_video=False)
        q_run_ref = quote_model(run_m, duration_s=30, resolution="720P", ref_video=True)

        self.assertTrue(q_sec.eligible)
        self.assertEqual(q_sec.total_cost_micro, micro("6.60"))
        self.assertEqual(q_sec.official_total_usd_micro, micro("7.38"))
        self.assertAlmostEqual(q_sec.saving_pct or 0.0, 83.42, places=1)

        self.assertTrue(q_run.eligible)
        self.assertFalse(q_run_ref.eligible)
        self.assertEqual(q_run.total_cost_micro, micro("5.60"))
        self.assertLess(q_run.total_cost_micro or 0, q_sec.total_cost_micro or 0)

        # 480P Flash: 0.18 cr/s vs 3.80 cr flat (breakeven 22s)
        self.assertEqual(quote_model(sec_m, 22, "480P").total_cost_micro, micro("3.96"))
        self.assertEqual(quote_model(run_m, 22, "480P").total_cost_micro, micro("3.80"))

    def test_seedance_pro_and_pro_flat_15s_rule(self) -> None:
        pro_sec = resolve_model("seedance-2.6-pro-sec")
        pro_flat = resolve_model("seedance-2.6-pro-flat")
        pro_alias = resolve_model("seedance-2.6-pro-saver")
        std_flat = resolve_model("seedance-2.6-standard-flat")

        self.assertEqual(pro_flat.model_id, pro_alias.model_id)
        # 14s: Pro Per-Sec (14 * 0.58 = 8.12 cr) cheaper than Pro 30s Flat (8.40 cr)
        self.assertLess(
            quote_model(pro_sec, 14, "720P").total_cost_micro or 0,
            quote_model(pro_flat, 14, "720P").total_cost_micro or 0,
        )
        # 15s: Pro 30s Flat (8.40 cr) cheaper than Pro Per-Sec (15 * 0.58 = 8.70 cr)
        self.assertLess(
            quote_model(pro_flat, 15, "720P").total_cost_micro or 0,
            quote_model(pro_sec, 15, "720P").total_cost_micro or 0,
        )
        # USDT +5% Studio pack: 8.40 Cr -> $1.48 USDT; $5 Trial Card: 8.40 Cr -> $1.75
        q_usdt = quote_model(pro_flat, 30, "720P", pack="studio_usdt")
        q_trial = quote_model(pro_flat, 30, "720P", pack="trial")
        self.assertEqual(format_usd(q_usdt.total_usd_micro), "$1.48")
        self.assertEqual(format_usd(q_trial.total_usd_micro), "$1.75")
        self.assertAlmostEqual(q_usdt.saving_pct or 0.0, 79.9, places=1)
        self.assertFalse(quote_model(pro_flat, 4, "720P").eligible)
        self.assertFalse(quote_model(pro_flat, 30, "720P", ref_video=True).eligible)
        self.assertEqual(quote_model(std_flat, 30, "720P", ref_video=False).total_cost_micro, micro("12.40"))

    def test_happywan_magi_and_fast15(self) -> None:
        promo = resolve_model("model-395663641099104262")
        per_sec = resolve_model("model-388373234946412546")
        flat = resolve_model("model-391156574416556714")
        magi = resolve_model("model-396365914364173362")
        fast15 = resolve_model("model-380964836437125373")

        self.assertTrue(promo.volatile_pool)
        self.assertEqual(quote_model(promo, 45, "480P").total_cost_micro, micro("2.60"))
        self.assertEqual(quote_model(promo, 45, "720P").total_cost_micro, micro("5.20"))
        self.assertFalse(quote_model(promo, 45, "720P", ref_video=True).eligible)

        self.assertEqual(quote_model(per_sec, 45, "480P").total_cost_micro, micro("8.91"))
        self.assertEqual(quote_model(per_sec, 45, "720P").total_cost_micro, micro("12.96"))
        self.assertEqual(quote_model(per_sec, 45, "1080P").total_cost_micro, micro("23.49"))
        self.assertFalse(quote_model(per_sec, 9, "720P").eligible)

        self.assertEqual(quote_model(flat, 45, "480P").total_cost_micro, micro("7.80"))
        self.assertEqual(quote_model(flat, 45, "720P").total_cost_micro, micro("10.20"))
        self.assertEqual(quote_model(flat, 45, "1080P").total_cost_micro, micro("12.60"))

        self.assertTrue(magi.volatile_pool)
        self.assertEqual(quote_model(magi, 30, "1080P", ref_video=True).total_cost_micro, micro("7.00"))
        self.assertEqual(format_usd(quote_model(magi, 30, "1080P", pack="studio_usdt").total_usd_micro), "$1.24")

        self.assertEqual(quote_model(fast15, 15, "720P").total_cost_micro, micro("2.20"))
        self.assertFalse(quote_model(fast15, 16, "720P").eligible)

    def test_pixverse_kling_seedance25_and_images(self) -> None:
        pix = resolve_model("model-1797423901545409")
        self.assertEqual(quote_model(pix, 60, "480P").total_cost_micro, micro("10.53"))
        self.assertEqual(quote_model(pix, 60, "720P").total_cost_micro, micro("18.954"))
        self.assertEqual(quote_model(pix, 60, "1080P").total_cost_micro, micro("31.59"))
        self.assertFalse(quote_model(pix, 61, "720P").eligible)

        kling = resolve_model("model-390902319505469232")
        self.assertEqual(quote_model(kling, 4, "480P").total_cost_micro, micro("0.928"))
        self.assertEqual(quote_model(kling, 45, "1080P").total_cost_micro, micro("30.6675"))
        self.assertFalse(quote_model(kling, 30, "720P").eligible)

        sd25 = resolve_model("model-102195989758083702")
        self.assertEqual(quote_model(sd25, 30, "720P").total_cost_micro, micro("19.20"))
        self.assertEqual(quote_model(sd25, 10, "1080P").total_cost_micro, micro("21.60"))

        banana = resolve_model("model-1796815661017002")
        self.assertEqual(quote_model(banana, None, "1K", runs=1).total_cost_micro, micro("0.39"))
        self.assertEqual(quote_model(banana, None, "2K", runs=1).total_cost_micro, micro("0.52"))
        self.assertEqual(quote_model(banana, None, "4K", runs=1).total_cost_micro, micro("0.78"))

        img = resolve_model("yw-image-2.6-fast")
        self.assertEqual(img.model_id, "model-102055135080873991")
        self.assertEqual(quote_model(img, None, "1K", runs=4).total_cost_micro, micro("0.16"))

    def test_breakevens(self) -> None:
        points = {f"{p.per_second_slug}->{p.per_run_slug}:{p.resolution}": p for p in calculate_breakevens()}
        self.assertEqual(points["seedance-2.6-flash-sec->seedance-2.6-flash-run:480P"].cheaper_from_s, 22)
        self.assertEqual(points["seedance-2.6-flash-sec->seedance-2.6-flash-run:720P"].cheaper_from_s, 26)
        self.assertEqual(points["seedance-2.6-pro-sec->seedance-2.6-pro-flat:720P"].cheaper_from_s, 15)
        self.assertEqual(points["seedance-2.6-pro-sec->seedance-2.6-standard-flat:720P"].cheaper_from_s, 22)
        self.assertEqual(points["happywan-sec->happywan-flat:480P"].cheaper_from_s, 40)
        self.assertEqual(points["happywan-sec->happywan-flat:720P"].cheaper_from_s, 36)
        self.assertEqual(points["happywan-sec->happywan-flat:1080P"].cheaper_from_s, 25)

    def test_compare_sorting_and_format(self) -> None:
        quotes_all = compare_models(duration_s=30, resolution="720P", runs=1, eligible_only=True)
        self.assertEqual(quotes_all[0].model.slug, "happywan-promo-flat")
        quotes_sd = compare_models(duration_s=30, resolution="720P", runs=1, family="seedance", eligible_only=True)
        self.assertEqual(quotes_sd[0].model.slug, "seedance-2.6-flash-run")
        self.assertEqual(format_credits(micro("5.60")), "5.60 cr")
        self.assertEqual(format_credits(6 * MICRO_CREDIT), "6.00 cr")
        self.assertEqual(format_usd(micro("1.483")), "$1.48")
        self.assertEqual(format_credits(None), "—")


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
        self.assertIn("HappyWan Promo (Flat)", res.stdout)
        self.assertIn("Seedance 2.6 Pro 30s Flat (Stable)", res.stdout)
        self.assertIn("https://studio.imzyw.com/api/open/v1", res.stdout)
        self.assertIn("https://studio.imzyw.com/api/public/models", res.stdout)

    def test_compare_json_and_markdown(self) -> None:
        res_json = self._run("compare", "-d", "45", "-r", "720P", "--format", "json")
        self.assertEqual(res_json.returncode, 0, res_json.stderr)
        data = json.loads(res_json.stdout)
        self.assertEqual(data["results"][0]["slug"], "happywan-promo-flat")
        self.assertEqual(data["results"][0]["total_cost_credits"], 5.2)
        self.assertEqual(data["sources"]["global_api_base"], "https://studio.imzyw.com/api/open/v1")
        self.assertEqual(data["sources"]["public_models_health"], "https://studio.imzyw.com/api/public/models")
        self.assertEqual(data["sources"]["global_api_guide"], BENCHMARK_GUIDE_URL)

        res_md = self._run("compare", "-d", "60", "-r", "1080P", "--format", "markdown")
        self.assertEqual(res_md.returncode, 0, res_md.stderr)
        self.assertIn("PixVerse V7", res_md.stdout)
        self.assertIn("| :---", res_md.stdout)

    def test_list_breakeven_matrix_quote(self) -> None:
        self.assertEqual(self._run("list", "--format", "json").returncode, 0)
        self.assertEqual(self._run("breakeven", "--format", "markdown").returncode, 0)
        self.assertEqual(self._run("matrix", "-r", "720P").returncode, 0)

        q_promo = self._run("quote", "happywan-promo-flat", "-d", "30", "--format", "json")
        self.assertEqual(q_promo.returncode, 0, q_promo.stderr)
        self.assertEqual(json.loads(q_promo.stdout)["quote"]["total_cost_credits"], 5.2)

        q_img = self._run("quote", "yw-image-2.6-fast", "-r", "4K", "-n", "3", "--format", "json")
        self.assertEqual(q_img.returncode, 0, q_img.stderr)
        self.assertEqual(json.loads(q_img.stdout)["quote"]["total_cost_credits"], 0.3)

        self.assertEqual(self._run("quote", "nonexistent-model").returncode, 1)
        self.assertEqual(self._run("quote", "kling-4.5-sec", "-r", "720P").returncode, 2)


if __name__ == "__main__":
    unittest.main()
