"""Zero-dependency CLI for estimating global AI video and image API credit costs."""

from .pricing import (
    MICRO_CREDIT,
    OFFICIAL_REFERENCES,
    PACKS,
    PRICE_VERIFIED_DATE,
    STUDIO_USD_PER_CREDIT_MICRO,
    ModelRate,
    QuoteResult,
    calculate_breakevens,
    compare_models,
    format_credits,
    format_usd,
    get_models,
    quote_model,
)

__version__ = "0.3.0"

__all__ = [
    "__version__",
    "MICRO_CREDIT",
    "STUDIO_USD_PER_CREDIT_MICRO",
    "OFFICIAL_REFERENCES",
    "PACKS",
    "PRICE_VERIFIED_DATE",
    "ModelRate",
    "QuoteResult",
    "calculate_breakevens",
    "compare_models",
    "format_credits",
    "format_usd",
    "get_models",
    "quote_model",
]
