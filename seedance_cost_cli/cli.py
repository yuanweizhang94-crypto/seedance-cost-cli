"""Command-line interface for seedance-cost-cli."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional, Sequence

from . import __version__
from .pricing import (
    ENGLISH_TUTORIALS_URL,
    GLOBAL_API_BASE,
    GLOBAL_API_URL,
    GLOBAL_STUDIO_URL,
    OFFICIAL_REFERENCES,
    PACKS,
    PRICE_VERIFIED_DATE,
    PUBLIC_MODELS_URL,
    TELEGRAM_BOT_URL,
    WEB_CALC_URL,
    Z2U_ESCROW_URL,
    BreakevenPoint,
    ModelRate,
    QuoteResult,
    calculate_breakevens,
    compare_models,
    format_credits,
    format_usd,
    get_models,
    quote_model,
    resolve_model,
)


def _pad(text: str, width: int, align: str = "left") -> str:
    if align == "right":
        return text.rjust(width)
    return text.ljust(width)


def _render_table(headers: Sequence[str], rows: Sequence[Sequence[str]], aligns: Optional[Sequence[str]] = None) -> str:
    if not aligns:
        aligns = ["left"] * len(headers)
    widths = [len(h) for h in headers]
    for row in rows:
        for idx, cell in enumerate(row):
            widths[idx] = max(widths[idx], len(cell))
    lines = [
        "  ".join(_pad(h, widths[i], aligns[i]) for i, h in enumerate(headers)),
        "  ".join("-" * widths[i] for i in range(len(headers))),
    ]
    for row in rows:
        lines.append("  ".join(_pad(c, widths[i], aligns[i]) for i, c in enumerate(row)))
    return "\n".join(lines)


def _render_markdown(headers: Sequence[str], rows: Sequence[Sequence[str]], aligns: Optional[Sequence[str]] = None) -> str:
    if not aligns:
        aligns = ["left"] * len(headers)
    header_line = "| " + " | ".join(headers) + " |"
    sep_cells = ["---:" if a == "right" else ":---" for a in aligns]
    sep_line = "| " + " | ".join(sep_cells) + " |"
    body = ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join([header_line, sep_line] + body)


def _format_compare(
    quotes: List[QuoteResult],
    duration_s: int,
    resolution: str,
    runs: int,
    ref_video: bool,
    pack: str,
    fmt: str,
) -> str:
    if fmt == "json":
        payload = {
            "price_verified_date": PRICE_VERIFIED_DATE,
            "pack": {"key": pack, **PACKS[pack]},
            "query": {
                "duration_s": duration_s,
                "resolution": resolution.upper(),
                "runs": runs,
                "ref_video": ref_video,
            },
            "sources": {
                "global_studio": GLOBAL_STUDIO_URL,
                "global_api_base": GLOBAL_API_BASE,
                "public_models_health": PUBLIC_MODELS_URL,
                "telegram_bot": TELEGRAM_BOT_URL,
                "global_api_guide": GLOBAL_API_URL,
                "english_tutorials": ENGLISH_TUTORIALS_URL,
                "z2u_escrow": Z2U_ESCROW_URL,
                "web_calculator": WEB_CALC_URL,
            },
            "results": [q.to_dict() for q in quotes],
        }
        return json.dumps(payload, ensure_ascii=False, indent=2)

    headers = ["Model", "Model ID", "Billing", "Credits", "Approx USD", "Benchmark", "Saving", "Stability / Status"]
    aligns = ["left", "left", "left", "right", "right", "right", "right", "left"]
    rows: List[List[str]] = []
    cheapest = next((q for q in quotes if q.eligible), None)
    for q in quotes:
        billing = "per-sec" if q.model.billing_mode == "per_second" else "flat"
        if q.eligible:
            cr_str = format_credits(q.total_cost_micro)
            usd_str = format_usd(q.total_usd_micro)
            bench_str = format_usd(q.official_total_usd_micro) if q.official_total_usd_micro is not None else "—"
            save_str = f"{q.saving_pct:.1f}%" if q.saving_pct is not None else "—"
            prefix = "LOWEST · " if q is cheapest else ""
            ref_note = " (no ref vid)" if not q.model.supports_ref_video else ""
            status = f"{prefix}{q.model.status_note}{ref_note}"
        else:
            cr_str = usd_str = bench_str = save_str = "—"
            status = f"N/A: {q.reason}"
        rows.append([q.model.name, q.model.model_id, billing, cr_str, usd_str, bench_str, save_str, status])

    ref_tag = "with ref video" if ref_video else "no ref video"
    title = (
        f"AI Video API Cost Comparison — {duration_s}s @ {resolution.upper()} × {runs} run(s) "
        f"({ref_tag}, {PACKS[pack]['label']}) [synced {PRICE_VERIFIED_DATE}]"
    )
    footer = (
        f"\nStudio (EN/RU): https://studio.imzyw.com | Live health API: {PUBLIC_MODELS_URL}\n"
        f"API base: {GLOBAL_API_BASE} | USDT +5% Bonus: {TELEGRAM_BOT_URL} | Escrow: {Z2U_ESCROW_URL}"
    )
    if fmt == "markdown":
        return f"### {title}\n\n{_render_markdown(headers, rows, aligns)}\n{footer}"
    return f"{title}\n\n{_render_table(headers, rows, aligns)}\n{footer}"


def _format_list(models: List[ModelRate], fmt: str) -> str:
    if fmt == "json":
        payload = {
            "price_verified_date": PRICE_VERIFIED_DATE,
            "packs": PACKS,
            "official_references": {
                k: {"label": v["label"], "source_note": v["source_note"]}
                for k, v in OFFICIAL_REFERENCES.items()
            },
            "models": [
                {
                    "slug": m.slug,
                    "name": m.name,
                    "family": m.family,
                    "model_id": m.model_id,
                    "media_type": m.media_type,
                    "billing_mode": m.billing_mode,
                    "status_note": m.status_note,
                    "volatile_pool": m.volatile_pool,
                    "duration_range_s": [m.min_duration_s, m.max_duration_s] if m.media_type == "video" else None,
                    "supports_ref_video": m.supports_ref_video,
                    "rates_credits": {r: v / 1_000_000 for r, v in m.rates_micro.items()},
                    "unit_label": m.unit_label,
                    "notes": m.notes,
                }
                for m in models
            ],
            "public_models_url": PUBLIC_MODELS_URL,
            "global_api_base": GLOBAL_API_BASE,
        }
        return json.dumps(payload, ensure_ascii=False, indent=2)

    headers = ["Slug", "Name", "Model ID", "Range", "Ref Video", "Credit Rates", "Stability"]
    rows: List[List[str]] = []
    for m in models:
        unit = "/s" if m.billing_mode == "per_second" else ("/img" if m.media_type == "image" else "/clip")
        rates_str = ", ".join(f"{r} {format_credits(v)}{unit}" for r, v in m.rates_micro.items())
        if m.media_type == "video":
            rng = f"{m.min_duration_s}–{m.max_duration_s}s"
            ref_str = "yes" if m.supports_ref_video else "no"
        else:
            rng = m.unit_label
            ref_str = "n/a"
        rows.append([m.slug, m.name, m.model_id, rng, ref_str, rates_str, m.status_note])

    title = f"Verified Live YWave Credit Catalog ({PRICE_VERIFIED_DATE}, Studio Pack $89/480 cr = $0.1854/cr)"
    footer = f"\nLive health JSON: {PUBLIC_MODELS_URL} | API base: {GLOBAL_API_BASE}"
    if fmt == "markdown":
        return f"### {title}\n\n{_render_markdown(headers, rows)}\n{footer}"
    return f"{title}\n\n{_render_table(headers, rows)}\n{footer}"


def _format_breakevens(points: List[BreakevenPoint], fmt: str) -> str:
    if fmt == "json":
        return json.dumps(
            {
                "price_verified_date": PRICE_VERIFIED_DATE,
                "breakevens": [p.to_dict() for p in points],
                "public_models_url": PUBLIC_MODELS_URL,
                "global_api_base": GLOBAL_API_BASE,
            },
            ensure_ascii=False,
            indent=2,
        )

    headers = ["Pair", "Res", "Per-Sec", "Flat Rate", "Tie (s)", "Switch Window", "Ref Constraint"]
    aligns = ["left", "left", "right", "right", "right", "left", "left"]
    rows: List[List[str]] = []
    for p in points:
        pair = f"{p.per_second_slug} → {p.per_run_slug}"
        switch = f"{p.cheaper_from_s}–{p.max_duration_s}s"
        constraint = "no ref video" if p.requires_no_ref_video else "any"
        rows.append(
            [
                pair,
                p.resolution,
                f"{format_credits(p.per_second_rate_micro)}/s",
                f"{format_credits(p.per_run_rate_micro)}/clip",
                f"{p.exact_tie_s:.2f}",
                switch,
                constraint,
            ]
        )

    title = f"Per-Second vs Flat-Rate Breakeven Durations [synced {PRICE_VERIFIED_DATE}]"
    footer = f"\nLive health JSON: {PUBLIC_MODELS_URL} | API base: {GLOBAL_API_BASE}"
    if fmt == "markdown":
        return f"### {title}\n\n{_render_markdown(headers, rows, aligns)}\n{footer}"
    return f"{title}\n\n{_render_table(headers, rows, aligns)}\n{footer}"


def _format_quote(q: QuoteResult, fmt: str) -> str:
    if fmt == "json":
        return json.dumps(
            {
                "price_verified_date": PRICE_VERIFIED_DATE,
                "quote": q.to_dict(),
                "public_models_url": PUBLIC_MODELS_URL,
                "global_api_base": GLOBAL_API_BASE,
            },
            ensure_ascii=False,
            indent=2,
        )
    if not q.eligible:
        return f"{q.model.name} ({q.model.model_id}): INELIGIBLE — {q.reason}"
    lines = [
        f"Model:     {q.model.name} ({q.model.model_id})",
        f"Stability: {q.model.status_note}" + (" [volatile flash pool]" if q.model.volatile_pool else ""),
        f"Spec:      {q.resolution}" + (f", {q.duration_s}s" if q.duration_s else f", {q.model.unit_label}") + f", ×{q.runs} run(s)",
        f"Unit:      {format_credits(q.unit_cost_micro)}",
        f"Total:     {format_credits(q.total_cost_micro)} (~{format_usd(q.total_usd_micro)} @ {PACKS[q.pack]['label']})",
    ]
    if q.official_total_usd_micro is not None and q.saving_usd_micro is not None and q.saving_pct is not None:
        lines.append(f"Benchmark: {format_usd(q.official_total_usd_micro)} ({q.official_label})")
        lines.append(f"Saving:    {format_usd(q.saving_usd_micro)} ({q.saving_pct:.1f}%)")
    if q.model.notes:
        lines.append(f"Notes:     {q.model.notes}")
    lines.append(f"API Base:  {GLOBAL_API_BASE}")
    return "\n".join(lines)


def _format_matrix(durations: Sequence[int], resolution: str, fmt: str) -> str:
    models = [m for m in get_models(media_type="video") if resolution.upper() in m.rates_micro]
    if fmt == "json":
        data = {
            "price_verified_date": PRICE_VERIFIED_DATE,
            "resolution": resolution.upper(),
            "durations_s": list(durations),
            "rows": [
                {
                    "slug": m.slug,
                    "name": m.name,
                    "model_id": m.model_id,
                    "costs_credits": {
                        f"{d}s": (
                            round(q.total_cost_micro / 1_000_000, 6)
                            if (q := quote_model(m, duration_s=d, resolution=resolution)).eligible
                            and q.total_cost_micro is not None
                            else None
                        )
                        for d in durations
                    },
                }
                for m in models
            ],
        }
        return json.dumps(data, ensure_ascii=False, indent=2)

    headers = ["Model", "Model ID"] + [f"{d}s" for d in durations]
    aligns = ["left", "left"] + ["right"] * len(durations)
    rows: List[List[str]] = []
    for m in models:
        row = [m.name, m.model_id]
        for d in durations:
            q = quote_model(m, duration_s=d, resolution=resolution)
            row.append(format_credits(q.total_cost_micro) if q.eligible else "—")
        rows.append(row)

    title = f"Credit Cost Matrix @ {resolution.upper()} (per clip) [synced {PRICE_VERIFIED_DATE}]"
    footer = f"\nLive health JSON: {PUBLIC_MODELS_URL} | API base: {GLOBAL_API_BASE}"
    if fmt == "markdown":
        return f"### {title}\n\n{_render_markdown(headers, rows, aligns)}\n{footer}"
    return f"{title}\n\n{_render_table(headers, rows, aligns)}\n{footer}"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="seedance-cost",
        description=(
            "Compare live 2027-01-01 YWave AI video & image credit costs (Seedance 2.6 Pro 30s Flat $1.48 USDT, "
            "Flash 30s, MAGI 2.5 1080P, HappyWan 45s, PixVerse V7 60s, Kling 4.5) vs metered relay benchmarks."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    sub = parser.add_subparsers(dest="command")

    p_cmp = sub.add_parser("compare", help="Compare video models for a duration and resolution")
    p_cmp.add_argument("-d", "--duration", type=int, default=30, help="Clip duration in seconds (default: 30)")
    p_cmp.add_argument("-r", "--resolution", default="720P", help="Resolution: 480P, 720P, 1080P (default: 720P)")
    p_cmp.add_argument("-n", "--runs", type=int, default=1, help="Number of clips/runs (default: 1)")
    p_cmp.add_argument("--pack", choices=["studio", "studio_usdt", "creator", "starter", "trial"], default="studio", help="Prepaid credit pack")
    p_cmp.add_argument("--ref-video", action="store_true", help="Exclude routes without reference video support")
    p_cmp.add_argument(
        "-f", "--family",
        default="all",
        choices=["all", "seedance", "happywan", "magi", "pixverse", "kling"],
        help="Filter by model family",
    )
    p_cmp.add_argument("--eligible-only", action="store_true", help="Hide ineligible routes")
    p_cmp.add_argument("--format", choices=["table", "markdown", "json"], default="table", help="Output format")

    p_list = sub.add_parser("list", help="List all verified video & image models and credit rates")
    p_list.add_argument(
        "-f", "--family",
        default="all",
        choices=["all", "seedance", "happywan", "magi", "pixverse", "kling", "image"],
        help="Filter by model family",
    )
    p_list.add_argument("--format", choices=["table", "markdown", "json"], default="table", help="Output format")

    p_be = sub.add_parser("breakeven", help="Show per-second vs flat-rate breakeven durations")
    p_be.add_argument("--format", choices=["table", "markdown", "json"], default="table", help="Output format")

    p_q = sub.add_parser("quote", help="Quote a single video or image model by slug or model ID")
    p_q.add_argument("model", help="Model slug (e.g. happywan-promo-flat, nano-banana-3) or live model ID")
    p_q.add_argument("-d", "--duration", type=int, default=30, help="Duration in seconds for video models")
    p_q.add_argument("-r", "--resolution", default="720P", help="Resolution (e.g. 480P, 720P, 1080P, 1K, 2K, 4K)")
    p_q.add_argument("-n", "--runs", type=int, default=1, help="Number of runs/images")
    p_q.add_argument("--pack", choices=["studio", "studio_usdt", "creator", "starter", "trial"], default="studio", help="Prepaid credit pack")
    p_q.add_argument("--ref-video", action="store_true", help="Require reference video support")
    p_q.add_argument("--format", choices=["text", "json"], default="text", help="Output format")

    p_mx = sub.add_parser("matrix", help="Print a duration cost matrix across video models")
    p_mx.add_argument("-r", "--resolution", default="720P", help="Resolution (default: 720P)")
    p_mx.add_argument(
        "--durations",
        default="10,15,20,25,30,45,60",
        help="Comma-separated durations in seconds (default: 10,15,20,25,30,45,60)",
    )
    p_mx.add_argument("--format", choices=["table", "markdown", "json"], default="table", help="Output format")

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = _build_parser()
    raw_args = list(argv) if argv is not None else sys.argv[1:]
    if not raw_args:
        raw_args = ["compare"]

    args = parser.parse_args(raw_args)

    try:
        if args.command == "compare":
            quotes = compare_models(
                duration_s=args.duration,
                resolution=args.resolution,
                runs=args.runs,
                ref_video=args.ref_video,
                family=args.family,
                eligible_only=args.eligible_only,
                pack=args.pack,
            )
            print(
                _format_compare(
                    quotes,
                    duration_s=args.duration,
                    resolution=args.resolution,
                    runs=args.runs,
                    ref_video=args.ref_video,
                    pack=args.pack,
                    fmt=args.format,
                )
            )
            return 0

        if args.command == "list":
            models = get_models(family=args.family)
            print(_format_list(models, fmt=args.format))
            return 0

        if args.command == "breakeven":
            points = calculate_breakevens()
            print(_format_breakevens(points, fmt=args.format))
            return 0

        if args.command == "quote":
            model = resolve_model(args.model)
            q = quote_model(
                model=model,
                duration_s=args.duration,
                resolution=args.resolution,
                runs=args.runs,
                ref_video=args.ref_video,
                pack=args.pack,
            )
            print(_format_quote(q, fmt=args.format))
            return 0 if q.eligible else 2

        if args.command == "matrix":
            durations = [int(x.strip()) for x in args.durations.split(",") if x.strip()]
            if not durations or any(d < 1 for d in durations):
                raise ValueError("--durations must contain positive integers")
            print(_format_matrix(durations, resolution=args.resolution, fmt=args.format))
            return 0

    except (KeyError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    parser.print_help()
    return 1
