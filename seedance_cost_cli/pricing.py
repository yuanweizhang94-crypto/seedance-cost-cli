"""Exact integer micro-yuan pricing catalog and calculation engine.

All monetary amounts are stored as exact integer micro-yuan where
``1_000_000 == CNY 1.00`` to eliminate floating-point rounding drift.

Public retail prices verified on 2026-12-23 from https://yw.ljvideo.cn/models
(reference docs: https://yw.ljvideo.cn/api-docs). Always re-check live route
availability and prices before submitting production jobs.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

MICRO_YUAN = 1_000_000
PRICE_VERIFIED_DATE = "2026-12-23"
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
    """Format an integer micro-yuan value as a CNY string (e.g. '¥2.875')."""
    if amount_micro is None:
        return "—"
    sign = "-" if amount_micro < 0 else ""
    abs_val = abs(amount_micro)
    # Round half up to requested decimals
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


# Official cloud reference rates (per second, in integer micro-yuan)
OFFICIAL_REFERENCES: Dict[str, Dict[str, object]] = {
    "volcengine_seedance": {
        "label": "Volcengine official ref",
        "rates_micro": {
            "720P": micro("1.51"),
        },
        "source_note": "~¥1.51/s reference rate (30s 720P ≈ ¥45.30)",
    },
    "bailian_wan": {
        "label": "Alibaba Cloud Bailian official ref",
        "rates_micro": {
            "480P": micro("0.30"),
            "720P": micro("0.60"),
            "1080P": micro("1.20"),
        },
        "source_note": "480P ¥0.30/s · 720P ¥0.60/s · 1080P ¥1.20/s (45s 720P = ¥27.00)",
    },
    "pixverse_official": {
        "label": "PixVerse official 1080P ref",
        "rates_micro": {
            "1080P": micro("0.90"),
        },
        "source_note": "~¥0.90/s official 1080P (60s 1080P ≈ ¥54.00)",
    },
}


MODEL_CATALOG: Tuple[ModelRate, ...] = (
    # Seedance 2.6 — all 5 verified modes (720P)
    ModelRate(
        slug="seedance-2.6-flash-sec",
        name="Seedance 2.6 Flash (Per-Second)",
        family="seedance",
        model_id="model-392400771926196214",
        media_type="video",
        billing_mode="per_second",
        rates_micro={"720P": micro("0.115")},
        min_duration_s=4,
        max_duration_s=30,
        supports_ref_video=True,
        official_ref_key="volcengine_seedance",
        notes="Ref video same price; >80% off Volcengine ¥1.51/s; optimal for 4–24s Flash clips",
    ),
    ModelRate(
        slug="seedance-2.6-flash-run",
        name="Seedance 2.6 Flash (Per-Run)",
        family="seedance",
        model_id="model-392334768842175204",
        media_type="video",
        billing_mode="per_run",
        rates_micro={"720P": micro("2.875")},
        min_duration_s=4,
        max_duration_s=30,
        supports_ref_video=False,
        official_ref_key="volcengine_seedance",
        notes="No ref video; optimal for 25–30s Flash clips (ties at 25s, cheaper at 26–30s)",
    ),
    ModelRate(
        slug="seedance-2.6-flagship-sec",
        name="Seedance 2.6 Flagship (Per-Second)",
        family="seedance",
        model_id="model-392314331259042377",
        media_type="video",
        billing_mode="per_second",
        rates_micro={"720P": micro("0.3335")},
        min_duration_s=10,
        max_duration_s=30,
        supports_ref_video=False,
        official_ref_key="volcengine_seedance",
        notes="Verify live status before batch jobs (MAINTENANCE on 2026-12-23 check); optimal 10–15s when active",
    ),
    ModelRate(
        slug="seedance-2.6-super-deal",
        name="Seedance 2.6 Super Deal (Per-Run)",
        family="seedance",
        model_id="model-1797839494588339",
        media_type="video",
        billing_mode="per_run",
        rates_micro={"720P": micro("5.175")},
        min_duration_s=5,
        max_duration_s=30,
        supports_ref_video=True,
        official_ref_key="volcengine_seedance",
        notes="30 ref images + 10 ref videos + 10 ref audios; cheaper than Flagship per-second at >=16s",
    ),
    ModelRate(
        slug="seedance-2.6-flagship-run",
        name="Seedance 2.6 Flagship (Per-Run, no-ref)",
        family="seedance",
        model_id="model-392326527665961837",
        media_type="video",
        billing_mode="per_run",
        rates_micro={"720P": micro("8.625")},
        min_duration_s=4,
        max_duration_s=30,
        supports_ref_video=False,
        official_ref_key="volcengine_seedance",
        notes="No reference video; cheaper than Flagship per-second at 26–30s",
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
            "480P": micro("0.092"),
            "720P": micro("0.161"),
            "1080P": micro("0.2875"),
        },
        min_duration_s=10,
        max_duration_s=45,
        supports_ref_video=True,
        official_ref_key="bailian_wan",
        notes="10–45s single shot; saves 69.3%–76.0% vs Bailian",
    ),
    ModelRate(
        slug="happywan-run",
        name="HappyWan Per-Run (no-ref)",
        family="happywan",
        model_id="model-391156574416556714",
        media_type="video",
        billing_mode="per_run",
        rates_micro={
            "480P": micro("3.45"),
            "720P": micro("5.175"),
        },
        min_duration_s=5,
        max_duration_s=45,
        supports_ref_video=False,
        official_ref_key="bailian_wan",
        notes="No reference video; 45s 720P saves 80.8% vs Bailian",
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
        notes="10–60s single shot; 1080P ¥0.345/s is ~62% below ~¥0.90/s official",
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
    # MiniMax-H3 fixed storyboard/draft clip
    ModelRate(
        slug="minimax-h3",
        name="MiniMax-H3 (768P 15s)",
        family="minimax",
        model_id="model-1793543789907796",
        media_type="video",
        billing_mode="per_run",
        rates_micro={"768P": micro("0.65")},
        min_duration_s=15,
        max_duration_s=15,
        fixed_duration_s=15,
        supports_ref_video=True,
        official_ref_key=None,
        notes="Fixed 768P 15s clip, great for low-cost draft validation",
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
        notes="4-image grid output per run (verify live status; MAINTENANCE on 2026-12-23 check)",
    ),
    ModelRate(
        slug="lj-image-2.6",
        name="LJ image2.6 (Single image)",
        family="image",
        model_id="model-1793885493943591",
        media_type="image",
        billing_mode="per_run",
        rates_micro={
            "1K": micro("0.05"),
            "2K": micro("0.075"),
            "4K": micro("0.125"),
        },
        supports_ref_video=False,
        unit_label="image",
        notes="Single keyframe / concept image per run",
    ),
)

_MODEL_BY_SLUG: Dict[str, ModelRate] = {m.slug: m for m in MODEL_CATALOG}
_MODEL_BY_ID: Dict[str, ModelRate] = {m.model_id: m for m in MODEL_CATALOG}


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
    """Resolve a model by exact slug or live model ID."""
    key = identifier.strip()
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
        # Smallest integer second where per-run is strictly cheaper than per-second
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
