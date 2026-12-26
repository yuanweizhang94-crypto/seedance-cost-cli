"""Exact integer micro-yuan pricing catalog and calculation engine.

All monetary amounts are stored as exact integer micro-yuan where
``1_000_000 == CNY 1.00`` (1 Credit = ¥1.00 CNY; global packs ~$0.195/credit)
to eliminate floating-point rounding drift.

Public retail prices verified on 2026-12-26 across https://studio.imzyw.com and
https://yw.ljvideo.cn/models. Always re-check live route availability and prices
before submitting production jobs.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

MICRO_YUAN = 1_000_000
PRICE_VERIFIED_DATE = "2026-12-26"
GLOBAL_STUDIO_URL = "https://studio.imzyw.com/?utm_source=github&utm_medium=cli&utm_campaign=seedance-cost-cli"
GLOBAL_API_URL = "https://ai.gptyw.pro/video-api.html?utm_source=github&utm_medium=cli&utm_campaign=seedance-cost-cli"
GLOBAL_API_BASE = "https://studio.imzyw.com/api/open/v1"
Z2U_ESCROW_URL = "https://www.z2u.com/shop/ywshop"
CATALOG_URL = "https://yw.ljvideo.cn/models"
API_DOCS_URL = "https://yw.ljvideo.cn/api-docs"
WEB_CALC_URL = "https://yuanweizhang94-crypto.github.io/seedance-2-5-cost-calculator/"
STARTER_REPO_URL = "https://github.com/yuanweizhang94-crypto/ywave-seedance-api-starter"


def micro(cny_str: str) -> int:
    """Convert a decimal CNY string (up to 6 decimal places) into micro-yuan."""
    cleaned = cny_str.strip()
    negative = cleaned.startswith("-")
    if negative:
        cleaned = cleaned[1:]
    if "." in cleaned:
        whole, frac = cleaned.split(".", 1)
    else:
        whole, frac = cleaned, ""
    if len(frac) > 6:
        raise ValueError(f"More than 6 decimal places in price: {cny_str!r}")
    value = int(whole or "0") * MICRO_YUAN + int(frac.ljust(6, "0") or "0")
    return -value if negative else value


def format_cny(amount_micro: Optional[int], decimals: int = 4, trim: bool = True) -> str:
    """Format an integer micro-yuan value as a CNY string (e.g. '¥3.00', '¥7.475')."""
    if amount_micro is None:
        return "—"
    sign = "-" if amount_micro < 0 else ""
    abs_val = abs(amount_micro)
    scale = 10 ** (6 - decimals)
    rounded = (abs_val + scale // 2) // scale
    whole = rounded // (10 ** decimals)
    frac = str(rounded % (10 ** decimals)).zfill(decimals)
    if trim and decimals > 2:
        frac = frac.rstrip("0")
        if len(frac) < 2:
            frac = frac.ljust(2, "0")
    return f"{sign}¥{whole}.{frac}"


@dataclass(frozen=True)
class ModelRate:
    """Immutable specification of a single model billing route."""

    slug: str
    name: str
    family: str
    model_id: str
    media_type: str  # "video" or "image"
    billing_mode: str  # "per_second" or "per_run"
    rates_micro: Dict[str, int]  # resolution -> micro-yuan per second or per run
    min_duration_s: Optional[int] = None
    max_duration_s: Optional[int] = None
    fixed_duration_s: Optional[int] = None
    supports_ref_video: bool = True
    official_ref_key: Optional[str] = None
    notes: str = ""
    unit_label: str = "run"


# Official cloud / overseas aggregator reference rates (per second, in integer micro-yuan)
OFFICIAL_REFERENCES: Dict[str, Dict[str, object]] = {
    "volcengine_seedance": {
        "label": "Volcengine / fal.ai / BytePlus ref",
        "rates_micro": {
            "480P": micro("1.15"),
            "720P": micro("1.51"),
        },
        "source_note": "~¥1.51/s 720P official ref (fal.ai $0.16–$0.20/s Flash, BytePlus/WaveSpeed $0.25–$0.50/s Full; 30s 720P ≈ ¥45.30)",
    },
    "meta_muse_official": {
        "label": "Meta Muse Video 2 official ref ($2.40/30s)",
        "rates_micro": {
            "720P": micro("0.576"),
        },
        "source_note": "$2.40 per 30s clip ($0.08/s ≈ ¥0.576/s = ¥17.28 per 30s)",
    },
    "bailian_wan": {
        "label": "Alibaba Cloud Bailian official ref",
        "rates_micro": {
            "480P": micro("0.30"),
            "720P": micro("0.60"),
            "1080P": micro("1.20"),
        },
        "source_note": "480P ¥0.30/s · 720P ¥0.60/s · 1080P ¥1.20/s (45s 720P = ¥27.00; Runway ref ~$0.12/s)",
    },
    "pixverse_official": {
        "label": "PixVerse official 1080P ref",
        "rates_micro": {
            "1080P": micro("0.90"),
        },
        "source_note": "~¥0.90/s ($0.142/s) official 1080P (60s 1080P ≈ ¥54.00)",
    },
}


MODEL_CATALOG: Tuple[ModelRate, ...] = (
    # Seedance 2.6 — all 5 verified live modes
    ModelRate(
        slug="seedance-2.6-flash-sec",
        name="Seedance 2.6 Flash (Per-Second)",
        family="seedance",
        model_id="model-392400771926196214",
        media_type="video",
        billing_mode="per_second",
        rates_micro={
            "480P": micro("0.10"),
            "720P": micro("0.12"),
        },
        min_duration_s=4,
        max_duration_s=30,
        supports_ref_video=True,
        official_ref_key="volcengine_seedance",
        notes="720P 0.12 cr/s (~$0.023/s vs fal.ai $0.16–$0.20/s, save ~88%); ref video same price; optimal <25s (720P) / <19s (480P)",
    ),
    ModelRate(
        slug="seedance-2.6-flash-run",
        name="Seedance 2.6 Flash (Per-Run)",
        family="seedance",
        model_id="model-392334768842175204",
        media_type="video",
        billing_mode="per_run",
        rates_micro={
            "480P": micro("1.90"),
            "720P": micro("3.00"),
        },
        min_duration_s=4,
        max_duration_s=30,
        supports_ref_video=False,
        official_ref_key="volcengine_seedance",
        notes="No ref video; 720P 3.00 cr (~$0.58) optimal at 25–30s (ties at 25s); 480P 1.90 cr optimal at 19–30s",
    ),
    ModelRate(
        slug="seedance-2.6-flagship-sec",
        name="Seedance 2.6 Flagship (Per-Second)",
        family="seedance",
        model_id="model-392314331259042377",
        media_type="video",
        billing_mode="per_second",
        rates_micro={"720P": micro("0.33")},
        min_duration_s=10,
        max_duration_s=30,
        supports_ref_video=True,
        official_ref_key="volcengine_seedance",
        notes="ACTIVE multi-ref Flagship (30 ref imgs + 10 ref vids + 10 ref audios); optimal 10–15s before switching to Full Saver",
    ),
    ModelRate(
        slug="seedance-2.6-super-deal",
        name="Seedance 2.6 Full Saver (Per-Run)",
        family="seedance",
        model_id="model-1797839494588339",
        media_type="video",
        billing_mode="per_run",
        rates_micro={"720P": micro("5.00")},
        min_duration_s=5,
        max_duration_s=30,
        supports_ref_video=True,
        official_ref_key="volcengine_seedance",
        notes="5.00 cr/30s (~$0.032/s vs BytePlus/WaveSpeed $0.25–$0.50/s, save 87%–91%); 30 ref imgs + 10 ref vids + 10 ref audios; beats Flagship per-sec at >=16s",
    ),
    ModelRate(
        slug="seedance-2.6-flagship-run",
        name="Seedance 2.6 Standard (Per-Run, no-ref)",
        family="seedance",
        model_id="model-392326527665961837",
        media_type="video",
        billing_mode="per_run",
        rates_micro={"720P": micro("8.20")},
        min_duration_s=10,
        max_duration_s=30,
        supports_ref_video=False,
        official_ref_key="volcengine_seedance",
        notes="Standard no-ref backup queue (8.20 cr/run); Full Saver (5.00 cr/run) is cheaper across 5–30s",
    ),
    # Meta Muse Video 2 — 720P 4–30s Native Synced Audio flat 1.90 cr (~$0.37)
    ModelRate(
        slug="meta-muse-video-2",
        name="Meta Muse Video 2 (720P Native Audio)",
        family="muse",
        model_id="model-394873088030400010",
        media_type="video",
        billing_mode="per_run",
        rates_micro={"720P": micro("1.90")},
        min_duration_s=4,
        max_duration_s=30,
        supports_ref_video=False,
        official_ref_key="meta_muse_official",
        notes="Flat 1.90 cr (¥1.90 / ~$0.37) for 4–30s 720P w/ native synced Foley/audio & up to 10 ref images; saves 85%–89% vs $2.40 official",
    ),
    # HappyWan (Wan 4.0, up to 45s single shot)
    ModelRate(
        slug="happywan-special-sec",
        name="HappyWan Special (Per-Second)",
        family="happywan",
        model_id="model-388373234946412546",
        media_type="video",
        billing_mode="per_second",
        rates_micro={
            "480P": micro("0.12"),
            "720P": micro("0.18"),
            "1080P": micro("0.30"),
        },
        min_duration_s=10,
        max_duration_s=45,
        supports_ref_video=True,
        official_ref_key="bailian_wan",
        notes="10–45s single shot ($0.023–$0.058/s); saves 60%–75% vs Bailian & ~70% vs Runway $0.12/s",
    ),
    ModelRate(
        slug="happywan-run",
        name="HappyWan Per-Run (no-ref)",
        family="happywan",
        model_id="model-391156574416556714",
        media_type="video",
        billing_mode="per_run",
        rates_micro={
            "480P": micro("4.025"),
            "720P": micro("7.475"),
        },
        min_duration_s=5,
        max_duration_s=45,
        supports_ref_video=False,
        official_ref_key="bailian_wan",
        notes="No reference video; beats Special per-sec at >=34s (480P) and >=42s (720P)",
    ),
    # PixVerse V7 (up to 60s single shot)
    ModelRate(
        slug="pixverse-v7-sec",
        name="PixVerse V7 Special (Per-Second)",
        family="pixverse",
        model_id="model-1797423901545409",
        media_type="video",
        billing_mode="per_second",
        rates_micro={
            "480P": micro("0.115"),
            "720P": micro("0.207"),
            "1080P": micro("0.345"),
        },
        min_duration_s=10,
        max_duration_s=60,
        supports_ref_video=False,
        official_ref_key="pixverse_official",
        notes="10–60s single shot; 1080P ¥0.345/s (~$0.067/s) is ~62% below ~¥0.90/s official",
    ),
    # Kling 4.5 (up to 45s single shot)
    ModelRate(
        slug="kling-4.5-sec",
        name="Kling 4.5 (Per-Second)",
        family="kling",
        model_id="model-390902319505469232",
        media_type="video",
        billing_mode="per_second",
        rates_micro={
            "480P": micro("0.184"),
            "1080P": micro("0.6325"),
        },
        min_duration_s=10,
        max_duration_s=45,
        supports_ref_video=False,
        official_ref_key=None,
        notes="10–45s first/last frame; iterate in 480P draft (¥0.184/s) -> render final 1080P (¥0.6325/s)",
    ),
    # Image generation models
    ModelRate(
        slug="banana-3",
        name="Banana 3 (香蕉 3, Single image)",
        family="image",
        model_id="model-1796815661017002",
        media_type="image",
        billing_mode="per_run",
        rates_micro={
            "1K": micro("0.345"),
            "2K": micro("0.46"),
            "4K": micro("0.69"),
        },
        supports_ref_video=False,
        unit_label="image",
        notes="High-fidelity image generation with up to 9 reference images (ACTIVE)",
    ),
    ModelRate(
        slug="magic-mj",
        name="Magic MJ (4-image grid)",
        family="image",
        model_id="model-389365808612900864",
        media_type="image",
        billing_mode="per_run",
        rates_micro={
            "1K": micro("0.575"),
            "2K": micro("0.92"),
        },
        supports_ref_video=False,
        unit_label="4-image grid",
        notes="4-image grid output per run (~$0.11 / 4 imgs at 1K; also see Midjourney v9 model-1798050716057105)",
    ),
    ModelRate(
        slug="lj-image-2.6",
        name="LJ image2.6 (Single image)",
        family="image",
        model_id="model-1793885493943591",
        media_type="image",
        billing_mode="per_run",
        rates_micro={
            "1K": micro("0.04"),
            "2K": micro("0.06"),
            "4K": micro("0.10"),
        },
        supports_ref_video=False,
        unit_label="image",
        notes="Single keyframe / concept image per run ($0.008–$0.02/img)",
    ),
)

_MODEL_BY_SLUG: Dict[str, ModelRate] = {m.slug: m for m in MODEL_CATALOG}
_MODEL_BY_ID: Dict[str, ModelRate] = {m.model_id: m for m in MODEL_CATALOG}
_SLUG_ALIASES: Dict[str, str] = {
    "muse": "meta-muse-video-2",
    "muse-video-2": "meta-muse-video-2",
    "seedance-2.6-full-saver": "seedance-2.6-super-deal",
}


@dataclass(frozen=True)
class QuoteResult:
    """Computed cost quote for a single model route."""

    model: ModelRate
    eligible: bool
    reason: str
    resolution: str
    duration_s: Optional[int]
    runs: int
    unit_cost_micro: Optional[int]
    total_cost_micro: Optional[int]
    official_unit_micro: Optional[int]
    official_total_micro: Optional[int]
    official_label: Optional[str]
    saving_micro: Optional[int]
    saving_pct: Optional[float]

    def to_dict(self) -> Dict[str, object]:
        return {
            "slug": self.model.slug,
            "name": self.model.name,
            "family": self.model.family,
            "model_id": self.model.model_id,
            "media_type": self.model.media_type,
            "billing_mode": self.model.billing_mode,
            "resolution": self.resolution,
            "duration_s": self.duration_s,
            "runs": self.runs,
            "eligible": self.eligible,
            "reason": self.reason,
            "unit_cost_cny": round(self.unit_cost_micro / MICRO_YUAN, 6)
            if self.unit_cost_micro is not None
            else None,
            "total_cost_cny": round(self.total_cost_micro / MICRO_YUAN, 6)
            if self.total_cost_micro is not None
            else None,
            "official_label": self.official_label,
            "official_total_cny": round(self.official_total_micro / MICRO_YUAN, 6)
            if self.official_total_micro is not None
            else None,
            "saving_cny": round(self.saving_micro / MICRO_YUAN, 6)
            if self.saving_micro is not None
            else None,
            "saving_pct": round(self.saving_pct, 2) if self.saving_pct is not None else None,
            "notes": self.model.notes,
        }


@dataclass(frozen=True)
class BreakevenPoint:
    """Duration where a flat per-run route matches or beats a per-second route."""

    family: str
    resolution: str
    per_second_slug: str
    per_second_id: str
    per_second_rate_micro: int
    per_run_slug: str
    per_run_id: str
    per_run_rate_micro: int
    exact_tie_s: float
    cheaper_from_s: int
    max_duration_s: int
    requires_no_ref_video: bool

    def to_dict(self) -> Dict[str, object]:
        return {
            "family": self.family,
            "resolution": self.resolution,
            "per_second_slug": self.per_second_slug,
            "per_second_id": self.per_second_id,
            "per_second_rate_cny": round(self.per_second_rate_micro / MICRO_YUAN, 6),
            "per_run_slug": self.per_run_slug,
            "per_run_id": self.per_run_id,
            "per_run_rate_cny": round(self.per_run_rate_micro / MICRO_YUAN, 6),
            "exact_tie_s": round(self.exact_tie_s, 2),
            "cheaper_from_s": self.cheaper_from_s,
            "max_duration_s": self.max_duration_s,
            "requires_no_ref_video": self.requires_no_ref_video,
        }


def get_models(
    family: Optional[str] = None,
    media_type: Optional[str] = None,
) -> List[ModelRate]:
    """Return models filtered by optional family and media_type."""
    result: List[ModelRate] = []
    norm_family = family.lower().strip() if family else None
    norm_media = media_type.lower().strip() if media_type else None
    for model in MODEL_CATALOG:
        if norm_family and norm_family != "all" and model.family != norm_family:
            continue
        if norm_media and norm_media != "all" and model.media_type != norm_media:
            continue
        result.append(model)
    return result


def resolve_model(identifier: str) -> ModelRate:
    """Resolve a model by exact slug, alias, or live model ID."""
    key = identifier.strip()
    lower = key.lower()
    if lower in _SLUG_ALIASES:
        return _MODEL_BY_SLUG[_SLUG_ALIASES[lower]]
    if key in _MODEL_BY_SLUG:
        return _MODEL_BY_SLUG[key]
    if key in _MODEL_BY_ID:
        return _MODEL_BY_ID[key]
    available = ", ".join(m.slug for m in MODEL_CATALOG)
    raise KeyError(f"Unknown model {identifier!r}. Available slugs: {available}")


def normalize_resolution(resolution: str) -> str:
    """Normalize resolution strings like '720p' -> '720P', '1k' -> '1K'."""
    return resolution.strip().upper()


def quote_model(
    model: ModelRate,
    duration_s: Optional[int] = 30,
    resolution: str = "720P",
    runs: int = 1,
    ref_video: bool = False,
) -> QuoteResult:
    """Calculate an exact quote and eligibility check for a single model."""
    if runs < 1:
        raise ValueError("runs must be >= 1")

    res = normalize_resolution(resolution)
    if res not in model.rates_micro:
        supported = "/".join(model.rates_micro.keys())
        return QuoteResult(
            model=model,
            eligible=False,
            reason=f"Resolution {res} unsupported (supported: {supported})",
            resolution=res,
            duration_s=duration_s if model.media_type == "video" else None,
            runs=runs,
            unit_cost_micro=None,
            total_cost_micro=None,
            official_unit_micro=None,
            official_total_micro=None,
            official_label=None,
            saving_micro=None,
            saving_pct=None,
        )

    if model.media_type == "video":
        if duration_s is None or duration_s < 1:
            raise ValueError("duration_s must be a positive integer for video models")
        if ref_video and not model.supports_ref_video:
            return QuoteResult(
                model=model,
                eligible=False,
                reason="Does not support reference video input",
                resolution=res,
                duration_s=duration_s,
                runs=runs,
                unit_cost_micro=None,
                total_cost_micro=None,
                official_unit_micro=None,
                official_total_micro=None,
                official_label=None,
                saving_micro=None,
                saving_pct=None,
            )
        if model.min_duration_s is not None and duration_s < model.min_duration_s:
            return QuoteResult(
                model=model,
                eligible=False,
                reason=f"Duration {duration_s}s < min {model.min_duration_s}s",
                resolution=res,
                duration_s=duration_s,
                runs=runs,
                unit_cost_micro=None,
                total_cost_micro=None,
                official_unit_micro=None,
                official_total_micro=None,
                official_label=None,
                saving_micro=None,
                saving_pct=None,
            )
        if model.max_duration_s is not None and duration_s > model.max_duration_s:
            return QuoteResult(
                model=model,
                eligible=False,
                reason=f"Duration {duration_s}s > max {model.max_duration_s}s",
                resolution=res,
                duration_s=duration_s,
                runs=runs,
                unit_cost_micro=None,
                total_cost_micro=None,
                official_unit_micro=None,
                official_total_micro=None,
                official_label=None,
                saving_micro=None,
                saving_pct=None,
            )
        rate = model.rates_micro[res]
        if model.billing_mode == "per_second":
            unit_cost = rate * duration_s
        else:
            unit_cost = rate
        total_cost = unit_cost * runs

        official_unit: Optional[int] = None
        official_total: Optional[int] = None
        official_label: Optional[str] = None
        saving_micro: Optional[int] = None
        saving_pct: Optional[float] = None
        if model.official_ref_key:
            ref = OFFICIAL_REFERENCES[model.official_ref_key]
            ref_rates = ref["rates_micro"]
            assert isinstance(ref_rates, dict)
            if res in ref_rates:
                official_label = str(ref["label"])
                official_unit = int(ref_rates[res]) * duration_s
                official_total = official_unit * runs
                saving_micro = official_total - total_cost
                if official_total > 0:
                    saving_pct = (saving_micro / official_total) * 100.0

        return QuoteResult(
            model=model,
            eligible=True,
            reason="OK",
            resolution=res,
            duration_s=duration_s,
            runs=runs,
            unit_cost_micro=unit_cost,
            total_cost_micro=total_cost,
            official_unit_micro=official_unit,
            official_total_micro=official_total,
            official_label=official_label,
            saving_micro=saving_micro,
            saving_pct=saving_pct,
        )

    # Image model
    unit_cost = model.rates_micro[res]
    total_cost = unit_cost * runs
    return QuoteResult(
        model=model,
        eligible=True,
        reason="OK",
        resolution=res,
        duration_s=None,
        runs=runs,
        unit_cost_micro=unit_cost,
        total_cost_micro=total_cost,
        official_unit_micro=None,
        official_total_micro=None,
        official_label=None,
        saving_micro=None,
        saving_pct=None,
    )


def compare_models(
    duration_s: int = 30,
    resolution: str = "720P",
    runs: int = 1,
    ref_video: bool = False,
    family: Optional[str] = None,
    eligible_only: bool = False,
) -> List[QuoteResult]:
    """Compare video models for a given shot spec, sorted cheapest eligible first."""
    models = get_models(family=family, media_type="video")
    quotes = [
        quote_model(
            model=m,
            duration_s=duration_s,
            resolution=resolution,
            runs=runs,
            ref_video=ref_video,
        )
        for m in models
    ]
    if eligible_only:
        quotes = [q for q in quotes if q.eligible]
    quotes.sort(key=lambda q: (0 if q.eligible else 1, q.total_cost_micro or 0, q.model.slug))
    return quotes


_BREAKEVEN_PAIRS: Tuple[Tuple[str, str, str], ...] = (
    ("seedance-2.6-flash-sec", "seedance-2.6-flash-run", "480P"),
    ("seedance-2.6-flash-sec", "seedance-2.6-flash-run", "720P"),
    ("seedance-2.6-flagship-sec", "seedance-2.6-super-deal", "720P"),
    ("seedance-2.6-flagship-sec", "seedance-2.6-flagship-run", "720P"),
    ("happywan-special-sec", "happywan-run", "480P"),
    ("happywan-special-sec", "happywan-run", "720P"),
)


def calculate_breakevens() -> List[BreakevenPoint]:
    """Compute exact per-second vs per-run breakeven durations for paired models."""
    points: List[BreakevenPoint] = []
    for sec_slug, run_slug, res in _BREAKEVEN_PAIRS:
        sec_m = _MODEL_BY_SLUG[sec_slug]
        run_m = _MODEL_BY_SLUG[run_slug]
        sec_rate = sec_m.rates_micro[res]
        run_rate = run_m.rates_micro[res]
        exact_tie = run_rate / sec_rate
        cheaper_from = (run_rate // sec_rate) + 1
        max_dur = min(sec_m.max_duration_s or 0, run_m.max_duration_s or 0)
        points.append(
            BreakevenPoint(
                family=sec_m.family,
                resolution=res,
                per_second_slug=sec_m.slug,
                per_second_id=sec_m.model_id,
                per_second_rate_micro=sec_rate,
                per_run_slug=run_m.slug,
                per_run_id=run_m.model_id,
                per_run_rate_micro=run_rate,
                exact_tie_s=exact_tie,
                cheaper_from_s=cheaper_from,
                max_duration_s=max_dur,
                requires_no_ref_video=not run_m.supports_ref_video,
            )
        )
    return points
