"""Zero-dependency CLI for estimating AI video and image generation costs."""

from .pricing import (
    MICRO_YUAN,
    OFFICIAL_REFERENCES,
    PRICE_VERIFIED_DATE,
    ModelRate,
    QuoteResult,
    calculate_breakevens,
    compare_models,
    format_cny,
    get_models,
    quote_model,
)

__version__ = "0.2.0"

__all__ = [
    "__version__",
    "MICRO_YUAN",
    "OFFICIAL_REFERENCES",
    "PRICE_VERIFIED_DATE",
    "ModelRate",
    "QuoteResult",
    "calculate_breakevens",
    "compare_models",
    "format_cny",
    "get_models",
    "quote_model",
]
