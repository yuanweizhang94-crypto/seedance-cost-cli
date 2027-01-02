"""Exact integer micro-credit pricing catalog and calculation engine.

All credit amounts are stored as exact integer micro-credits where
``1_000_000 == 1.00 Credit``. USD equivalents are computed from the selected
prepaid pack rate (default Studio Volume Pack: ``$89 / 480 Credits ≈ $0.1854/cr``;
with 10-chain USDT/USDC +5% bonus: ``$89 / 504 Credits ≈ $0.1766/cr``).

Synced on 2027-01-01 directly from https://studio.imzyw.com/api/public/models
(includes live 12-hour success rate, average render time, and stability tags).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

MICRO_CREDIT = 1_000_000
MICRO_USD = 1_000_000
PRICE_VERIFIED_DATE = "2027-01-01"

BENCHMARK_GUIDE_URL = "https://gpt.imzyw.com/guides/seedance-2-6-api-pricing-2027-genmagic-poyo-fal-ai-vs-ywave.html"
GLOBAL_STUDIO_URL = "https://studio.imzyw.com/?utm_source=github&utm_medium=cli&utm_campaign=seedance-cost-cli"
GLOBAL_API_URL = BENCHMARK_GUIDE_URL
GLOBAL_API_BASE = "https://studio.imzyw.com/api/open/v1"
PUBLIC_MODELS_URL = "https://studio.imzyw.com/api/public/models"
HOSTED_MCP_URL = "https://studio.imzyw.com/api/mcp"
TELEGRAM_BOT_URL = "https://t.me/YWaveStudioBot"
ENGLISH_TUTORIALS_URL = "https://gpt.imzyw.com/?utm_source=github&utm_medium=cli&utm_campaign=seedance-cost-cli"
Z2U_ESCROW_URL = "https://www.z2u.com/shop/ywshop"
WEB_CALC_URL = "https://yuanweizhang94-crypto.github.io/seedance-2-5-cost-calculator/"
STARTER_REPO_URL = "https://github.com/yuanweizhang94-crypto/ywave-seedance-api-starter"

# Prepaid Credit Packs (never expire, 1-click Google/GitHub sign-in, no monthly subscription, failed jobs 100% auto-refunded).
PACKS: Dict[str, Dict[str, object]] = {
    "trial": {"label": "$5 Trial Pack ($5 / 24 cr Card via Creem)", "price_usd": 5, "credits": 24, "usd_per_credit_micro": 208_333},
    "starter": {"label": "Starter Pack ($15 / 75 cr)", "price_usd": 15, "credits": 75, "usd_per_credit_micro": 200_000},
    "creator": {"label": "Creator Pack ($39 / 200 cr)", "price_usd": 39, "credits": 200, "usd_per_credit_micro": 195_000},
    "studio": {"label": "Studio Volume Pack ($89 / 480 cr Card)", "price_usd": 89, "credits": 480, "usd_per_credit_micro": 185_417},
    "studio_usdt": {"label": "Studio Volume Pack USDT +5% ($89 / 504 cr)", "price_usd": 89, "credits": 504, "usd_per_credit_micro": 176_587},
}
STUDIO_USD_PER_CREDIT_MICRO = int(PACKS["studio"]["usd_per_credit_micro"])


def micro(amount_str: str) -> int:
    """Convert a decimal string (up to 6 decimal places) into exact integer micro-units."""
    cleaned = amount_str.strip()
    negative = cleaned.startswith("-")
    if negative:
        cleaned = cleaned[1:]
    if "." in cleaned:
        whole, frac = cleaned.split(".", 1)
    else:
        whole, frac = cleaned, ""
    if len(frac) > 6:
        raise ValueError(f"More than 6 decimal places in value: {amount_str!r}")
    value = int(whole or "0") * MICRO_CREDIT + int(frac.ljust(6, "0") or "0")
    return -value if negative else value


def credits_to_usd_micro(credits_micro: int, pack: str = "studio") -> int:
    """Convert exact micro-credits to approximate micro-USD at the chosen pack rate."""
    rate = int(PACKS[pack]["usd_per_credit_micro"])
    return (credits_micro * rate + MICRO_CREDIT // 2) // MICRO_CREDIT


def format_credits(amount_micro: Optional[int], decimals: int = 4, trim: bool = True) -> str:
    """Format an integer micro-credit value (e.g. '5.60 cr', '8.40 cr', '0.1755 cr')."""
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
    return f"{sign}{whole}.{frac} cr"


def format_usd(amount_micro: Optional[int], decimals: int = 2) -> str:
    """Format an integer micro-USD value as '$X.XX'."""
    if amount_micro is None:
        return "—"
    sign = "-" if amount_micro < 0 else ""
    abs_val = abs(amount_micro)
    scale = 10 ** (6 - decimals)
    rounded = (abs_val + scale // 2) // scale
    whole = rounded // (10 ** decimals)
    frac = str(rounded % (10 ** decimals)).zfill(decimals)
    return f"{sign}${whole}.{frac}"


@dataclass(frozen=True)
class ModelRate:
    """Immutable specification of a single YWave live model billing route."""

    slug: str
    name: str
    family: str
    model_id: str
    media_type: str  # "video" or "image"
    billing_mode: str  # "per_second" or "per_run"
    rates_micro: Dict[str, int]  # resolution -> micro-credits per second or per run
    min_duration_s: Optional[int] = None
    max_duration_s: Optional[int] = None
    supports_ref_video: bool = True
    official_ref_key: Optional[str] = None
    status_note: str = "Fastest & Stable"
    volatile_pool: bool = False
    notes: str = ""
    unit_label: str = "clip"


# 2027-01-01 metered relay benchmark rates in integer micro-USD per second.
OFFICIAL_REFERENCES: Dict[str, Dict[str, object]] = {
    "western_seedance": {
        "label": "GenMagic $0.246/s (PoYo $0.253 · WaveSpeed ~$0.342 · fal.ai ~$0.505)",
        "rates_usd_micro": {
            "480P": micro("0.16"),
            "720P": micro("0.246"),
        },
        "source_note": "2027-01-01 720P 30s relays: GenMagic $7.38 ($0.246/s), PoYo $7.59 ($0.253/s), WaveSpeedAI ~$10.26, fal.ai ~$15.15 (credits expire 365d).",
    },
    "overseas_cloud": {
        "label": "Metered Cloud Video Ref (~$0.246/s 720P)",
        "rates_usd_micro": {
            "480P": micro("0.12"),
            "720P": micro("0.246"),
            "1080P": micro("0.342"),
        },
        "source_note": "2027-01-01 metered long-shot cloud API benchmark.",
    },
    "pixverse_official": {
        "label": "PixVerse Official 1080P Ref ($0.142/s)",
        "rates_usd_micro": {
            "1080P": micro("0.142"),
        },
        "source_note": "Official 1080P benchmark ~$0.142/s.",
    },
}


MODEL_CATALOG: Tuple[ModelRate, ...] = (
    # Seedance 2.6 — verified live routes (2027-01-01)
    ModelRate(
        slug="seedance-2.6-flash-sec",
        name="Seedance 2.6 Flash (Per-Sec)",
        family="seedance",
        model_id="model-392400771926196214",
        media_type="video",
        billing_mode="per_second",
        rates_micro={
            "480P": micro("0.18"),
            "720P": micro("0.22"),
        },
        min_duration_s=4,
        max_duration_s=30,
        supports_ref_video=True,
        official_ref_key="western_seedance",
        status_note="Fastest & Stable",
        notes="480P 0.18 cr/s, 720P 0.22 cr/s (~3.1-3.6m avg); 10 ref imgs + 5 ref vids + 5 audio; best for <15s shots",
    ),
    ModelRate(
        slug="seedance-2.6-flash-run",
        name="Seedance 2.6 Flash (Flat Rate)",
        family="seedance",
        model_id="model-392334768842175204",
        media_type="video",
        billing_mode="per_run",
        rates_micro={
            "480P": micro("3.80"),
            "720P": micro("5.60"),
        },
        min_duration_s=4,
        max_duration_s=30,
        supports_ref_video=False,
        official_ref_key="western_seedance",
        status_note="Fastest & Stable",
        notes="No ref video; 480P 3.8 cr ($0.67 USDT) beats Per-Sec at >=22s; 720P 5.6 cr ($0.99 USDT) beats Per-Sec at >=26s",
    ),
    ModelRate(
        slug="seedance-2.6-pro-sec",
        name="Seedance 2.6 Pro (Per-Sec)",
        family="seedance",
        model_id="model-392314331259042377",
        media_type="video",
        billing_mode="per_second",
        rates_micro={"720P": micro("0.58")},
        min_duration_s=10,
        max_duration_s=30,
        supports_ref_video=True,
        official_ref_key="western_seedance",
        status_note="Fastest & Stable",
        notes="720P 0.58 cr/s; 30 ref imgs + 10 ref vids + 10 audio; best Pro route for 10-14s or ref-video clips",
    ),
    ModelRate(
        slug="seedance-2.6-pro-flat",
        name="Seedance 2.6 Pro 30s Flat (Stable)",
        family="seedance",
        model_id="model-1797839494588339",
        media_type="video",
        billing_mode="per_run",
        rates_micro={"720P": micro("8.40")},
        min_duration_s=5,
        max_duration_s=30,
        supports_ref_video=False,
        official_ref_key="western_seedance",
        status_note="Fastest & Stable",
        notes="720P 8.4 cr/clip ($1.48 USDT / $1.75 Card Trial); 30 ref imgs + 10 audio (no ref vid); beats Pro Per-Sec at >=15s",
    ),
    ModelRate(
        slug="seedance-2.6-standard-flat",
        name="Seedance 2.6 Standard (Flat)",
        family="seedance",
        model_id="model-392326527665961837",
        media_type="video",
        billing_mode="per_run",
        rates_micro={"720P": micro("12.40")},
        min_duration_s=10,
        max_duration_s=30,
        supports_ref_video=False,
        official_ref_key="western_seedance",
        status_note="Fastest & Stable",
        notes="Backup flat-rate queue (no ref video); Pro 30s Flat (8.4 cr) is cheaper",
    ),
    ModelRate(
        slug="seedance-2.0-fast-15s",
        name="Seedance 2.0 Fast 15s Flat (Value)",
        family="seedance",
        model_id="model-380964836437125373",
        media_type="video",
        billing_mode="per_run",
        rates_micro={"720P": micro("2.20")},
        min_duration_s=4,
        max_duration_s=15,
        supports_ref_video=False,
        official_ref_key="western_seedance",
        status_note="Fastest & Stable",
        notes="720P 2.2 cr/clip ($0.39 USDT); 9 ref imgs + 3 audio; budget short-clip pool",
    ),
    # MAGI 2.5 Promo 1080P
    ModelRate(
        slug="magi-2.5-promo-1080p",
        name="MAGI 2.5 Promo (1080P · 30s Flat)",
        family="magi",
        model_id="model-396365914364173362",
        media_type="video",
        billing_mode="per_run",
        rates_micro={"1080P": micro("7.00")},
        min_duration_s=4,
        max_duration_s=30,
        supports_ref_video=True,
        official_ref_key="overseas_cloud",
        status_note="Flash pool · May pause",
        volatile_pool=True,
        notes="1080P 7.0 cr/clip ($1.24 USDT, avg ~6.3-7.7m); first/last frame + 50 img + 10 ref vid + 10 audio",
    ),
    # HappyWan — 4 live routes
    ModelRate(
        slug="happywan-promo-flat",
        name="HappyWan Promo (Flat)",
        family="happywan",
        model_id="model-395663641099104262",
        media_type="video",
        billing_mode="per_run",
        rates_micro={
            "480P": micro("2.60"),
            "720P": micro("5.20"),
        },
        min_duration_s=2,
        max_duration_s=45,
        supports_ref_video=False,
        official_ref_key="overseas_cloud",
        status_note="Flash pool · May pause",
        volatile_pool=True,
        notes="2-45s flash promo pool (no ref video); check /api/public/models before batch jobs",
    ),
    ModelRate(
        slug="happywan-sec",
        name="HappyWan (Per-Sec)",
        family="happywan",
        model_id="model-388373234946412546",
        media_type="video",
        billing_mode="per_second",
        rates_micro={
            "480P": micro("0.198"),
            "720P": micro("0.288"),
            "1080P": micro("0.522"),
        },
        min_duration_s=10,
        max_duration_s=45,
        supports_ref_video=True,
        official_ref_key="overseas_cloud",
        status_note="Fastest & Stable",
        notes="10-45s continuous shot; up to 50 ref imgs + 10 ref vids + 10 audio",
    ),
    ModelRate(
        slug="happywan-hq-sec",
        name="HappyWan High-Quota (Per-Sec)",
        family="happywan",
        model_id="model-179675078077178843",
        media_type="video",
        billing_mode="per_second",
        rates_micro={
            "480P": micro("0.2184"),
            "720P": micro("0.4732"),
            "1080P": micro("0.8736"),
        },
        min_duration_s=5,
        max_duration_s=45,
        supports_ref_video=True,
        official_ref_key="overseas_cloud",
        status_note="Fastest & Stable",
        notes="5-45s high-concurrency pool; 50 ref imgs + 10 ref vids + 10 audio",
    ),
    ModelRate(
        slug="happywan-flat",
        name="HappyWan 45s Flat (Stable)",
        family="happywan",
        model_id="model-391156574416556714",
        media_type="video",
        billing_mode="per_run",
        rates_micro={
            "480P": micro("7.80"),
            "720P": micro("10.20"),
            "1080P": micro("12.60"),
        },
        min_duration_s=5,
        max_duration_s=45,
        supports_ref_video=False,
        official_ref_key="overseas_cloud",
        status_note="Stable",
        notes="5-45s no ref video; 480P $1.38 / 720P $1.80 / 1080P $2.23 USDT",
    ),
    # PixVerse V7 (10-60s single shot)
    ModelRate(
        slug="pixverse-v7",
        name="PixVerse V7",
        family="pixverse",
        model_id="model-1797423901545409",
        media_type="video",
        billing_mode="per_second",
        rates_micro={
            "480P": micro("0.1755"),
            "720P": micro("0.3159"),
            "1080P": micro("0.5265"),
        },
        min_duration_s=10,
        max_duration_s=60,
        supports_ref_video=False,
        official_ref_key="pixverse_official",
        status_note="Fastest & Stable",
        notes="10-60s ultra-long shot",
    ),
    # Kling 4.5 (4-45s)
    ModelRate(
        slug="kling-4.5-sec",
        name="Kling 4.5 (Per-Sec)",
        family="kling",
        model_id="model-390902319505469232",
        media_type="video",
        billing_mode="per_second",
        rates_micro={
            "480P": micro("0.232"),
            "1080P": micro("0.6815"),
        },
        min_duration_s=4,
        max_duration_s=45,
        supports_ref_video=False,
        official_ref_key=None,
        status_note="Fastest & Stable",
        notes="4-45s first/last frame control + 9 ref imgs",
    ),
    # Seedance 2.5 live routes
    ModelRate(
        slug="seedance-2.5-flat",
        name="Seedance 2.5 30s Flat (Best Value)",
        family="seedance",
        model_id="model-383098755454392198",
        media_type="video",
        billing_mode="per_run",
        rates_micro={
            "480P": micro("6.00"),
            "720P": micro("8.20"),
        },
        min_duration_s=4,
        max_duration_s=30,
        supports_ref_video=False,
        official_ref_key="western_seedance",
        status_note="Fastest & Stable",
        notes="4-30s no ref video; 30 ref imgs + 10 audio",
    ),
    ModelRate(
        slug="seedance-2.5-sec",
        name="Seedance 2.5 (Per-Sec)",
        family="seedance",
        model_id="model-102195989758083702",
        media_type="video",
        billing_mode="per_second",
        rates_micro={
            "480P": micro("0.38"),
            "720P": micro("0.64"),
            "1080P": micro("2.16"),
        },
        min_duration_s=10,
        max_duration_s=30,
        supports_ref_video=True,
        official_ref_key="western_seedance",
        status_note="Fastest & Stable",
        notes="Live 10-30s Seedance 2.5 route incl. 1080P output",
    ),
    # Image generation models
    ModelRate(
        slug="yw-image-2.6-fast",
        name="YW Image 2.6 Fast",
        family="image",
        model_id="model-102055135080873991",
        media_type="image",
        billing_mode="per_run",
        rates_micro={
            "1K": micro("0.04"),
            "2K": micro("0.06"),
            "4K": micro("0.10"),
        },
        supports_ref_video=False,
        status_note="Fastest & Stable",
        unit_label="image",
        notes="Ultra-low-cost keyframes & storyboards (1K ~$0.007, 2K ~$0.011, 4K ~$0.018)",
    ),
    ModelRate(
        slug="nano-banana-3",
        name="Nano Banana 3",
        family="image",
        model_id="model-1796815661017002",
        media_type="image",
        billing_mode="per_run",
        rates_micro={
            "1K": micro("0.39"),
            "2K": micro("0.52"),
            "4K": micro("0.78"),
        },
        supports_ref_video=False,
        status_note="Fastest & Stable",
        unit_label="image",
        notes="High-fidelity image generation with up to 9 reference images",
    ),
)

_MODEL_BY_SLUG: Dict[str, ModelRate] = {m.slug: m for m in MODEL_CATALOG}
_MODEL_BY_ID: Dict[str, ModelRate] = {m.model_id: m for m in MODEL_CATALOG}
_SLUG_ALIASES: Dict[str, str] = {
    "banana-3": "nano-banana-3",
    "yw-image-2.6": "yw-image-2.6-fast",
    "seedance-2.6-super-deal": "seedance-2.6-pro-flat",
    "seedance-2.6-pro-saver": "seedance-2.6-pro-flat",
    "happywan-special-sec": "happywan-sec",
    "happywan-run": "happywan-flat",
    "pixverse-v7-sec": "pixverse-v7",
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
    pack: str
    unit_cost_micro: Optional[int]
    total_cost_micro: Optional[int]
    total_usd_micro: Optional[int]
    official_total_usd_micro: Optional[int]
    official_label: Optional[str]
    saving_usd_micro: Optional[int]
    saving_pct: Optional[float]

    def to_dict(self) -> Dict[str, object]:
        return {
            "slug": self.model.slug,
            "name": self.model.name,
            "family": self.model.family,
            "model_id": self.model.model_id,
            "media_type": self.model.media_type,
            "billing_mode": self.model.billing_mode,
            "status_note": self.model.status_note,
            "volatile_pool": self.model.volatile_pool,
            "resolution": self.resolution,
            "duration_s": self.duration_s,
            "runs": self.runs,
            "pack": self.pack,
            "eligible": self.eligible,
            "reason": self.reason,
            "unit_cost_credits": round(self.unit_cost_micro / MICRO_CREDIT, 6)
            if self.unit_cost_micro is not None
            else None,
            "total_cost_credits": round(self.total_cost_micro / MICRO_CREDIT, 6)
            if self.total_cost_micro is not None
            else None,
            "total_cost_usd_approx": round(self.total_usd_micro / MICRO_USD, 4)
            if self.total_usd_micro is not None
            else None,
            "official_label": self.official_label,
            "official_total_usd": round(self.official_total_usd_micro / MICRO_USD, 4)
            if self.official_total_usd_micro is not None
            else None,
            "saving_usd": round(self.saving_usd_micro / MICRO_USD, 4)
            if self.saving_usd_micro is not None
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
            "per_second_rate_credits": round(self.per_second_rate_micro / MICRO_CREDIT, 6),
            "per_run_slug": self.per_run_slug,
            "per_run_id": self.per_run_id,
            "per_run_rate_credits": round(self.per_run_rate_micro / MICRO_CREDIT, 6),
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
    pack: str = "studio",
) -> QuoteResult:
    """Calculate an exact credit quote and USD comparison for a single model."""
    if runs < 1:
        raise ValueError("runs must be >= 1")
    if pack not in PACKS:
        raise ValueError(f"pack must be one of: {', '.join(PACKS)}")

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
            pack=pack,
            unit_cost_micro=None,
            total_cost_micro=None,
            total_usd_micro=None,
            official_total_usd_micro=None,
            official_label=None,
            saving_usd_micro=None,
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
                pack=pack,
                unit_cost_micro=None,
                total_cost_micro=None,
                total_usd_micro=None,
                official_total_usd_micro=None,
                official_label=None,
                saving_usd_micro=None,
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
                pack=pack,
                unit_cost_micro=None,
                total_cost_micro=None,
                total_usd_micro=None,
                official_total_usd_micro=None,
                official_label=None,
                saving_usd_micro=None,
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
                pack=pack,
                unit_cost_micro=None,
                total_cost_micro=None,
                total_usd_micro=None,
                official_total_usd_micro=None,
                official_label=None,
                saving_usd_micro=None,
                saving_pct=None,
            )
        rate = model.rates_micro[res]
        unit_cost = rate * duration_s if model.billing_mode == "per_second" else rate
        total_cost = unit_cost * runs
        total_usd = credits_to_usd_micro(total_cost, pack)

        official_total_usd: Optional[int] = None
        official_label: Optional[str] = None
        saving_usd: Optional[int] = None
        saving_pct: Optional[float] = None
        if model.official_ref_key:
            ref = OFFICIAL_REFERENCES[model.official_ref_key]
            ref_rates = ref["rates_usd_micro"]
            assert isinstance(ref_rates, dict)
            if res in ref_rates:
                official_label = str(ref["label"])
                official_total_usd = int(ref_rates[res]) * duration_s * runs
                saving_usd = official_total_usd - total_usd
                if official_total_usd > 0:
                    saving_pct = (saving_usd / official_total_usd) * 100.0

        return QuoteResult(
            model=model,
            eligible=True,
            reason="OK",
            resolution=res,
            duration_s=duration_s,
            runs=runs,
            pack=pack,
            unit_cost_micro=unit_cost,
            total_cost_micro=total_cost,
            total_usd_micro=total_usd,
            official_total_usd_micro=official_total_usd,
            official_label=official_label,
            saving_usd_micro=saving_usd,
            saving_pct=saving_pct,
        )

    # Image model
    unit_cost = model.rates_micro[res]
    total_cost = unit_cost * runs
    total_usd = credits_to_usd_micro(total_cost, pack)
    return QuoteResult(
        model=model,
        eligible=True,
        reason="OK",
        resolution=res,
        duration_s=None,
        runs=runs,
        pack=pack,
        unit_cost_micro=unit_cost,
        total_cost_micro=total_cost,
        total_usd_micro=total_usd,
        official_total_usd_micro=None,
        official_label=None,
        saving_usd_micro=None,
        saving_pct=None,
    )


def compare_models(
    duration_s: int = 30,
    resolution: str = "720P",
    runs: int = 1,
    ref_video: bool = False,
    family: Optional[str] = None,
    eligible_only: bool = False,
    pack: str = "studio",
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
            pack=pack,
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
    ("seedance-2.6-pro-sec", "seedance-2.6-pro-flat", "720P"),
    ("seedance-2.6-pro-sec", "seedance-2.6-standard-flat", "720P"),
    ("happywan-sec", "happywan-flat", "480P"),
    ("happywan-sec", "happywan-flat", "720P"),
    ("happywan-sec", "happywan-flat", "1080P"),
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
