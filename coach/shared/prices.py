"""Sarvam chat and decision prices, and the sum that turns tokens into rupees.

Source: https://docs.sarvam.ai/api/getting-started/pricing (checked 25 Dec 2026)
Prices are before GST. The sarvam-105b and deepseek prices are introductory,
until the end of 2026, so check them again in January.
"""
from decimal import Decimal

MILLION = Decimal(1_000_000)

# Rupees per 1 million tokens: (input, cached input, output)
PRICES = {
    "sarvam-105b": ("10", "0.25", "25"),
    "sarvam-105b-conversations": ("10", "0.25", "25"),
    "glm5.3": ("126", "20", "390"),
    "glm5.3-flash": ("13.5", "2.5", "45"),
    "gemma4": ("35", "10", "90"),
    "deepseekv4.1-flash-1017": ("14", "0.25", "55"),
    "deepseekv4.1-flash-1017-interactive": ("25", "0.5", "105"),
    "deepseekv4.1-flash-1214": ("14", "0.25", "55"),
    "qwen38-27b": ("18", "5", "230"),
    # These return decisions, not text, so only input is charged.
    "sarvam-prism": ("4", "4", "0"),
    "clef": ("20", "20", "0"),
}


def cost_in_rupees(model, input_tokens, cached_tokens, output_tokens):
    """Exact cost of one call, or None if we don't know this model's price.

    cached_tokens are part of input_tokens. Hidden thinking is already
    counted inside output_tokens.
    """
    if model not in PRICES:
        return None
    price_in, price_cached, price_out = (Decimal(p) for p in PRICES[model])
    return (
        (input_tokens - cached_tokens) * price_in
        + cached_tokens * price_cached
        + output_tokens * price_out
    ) / MILLION


def rupees(amount):
    return f"₹{amount:,.2f}" if amount >= 1 or amount == 0 else f"₹{amount:.5f}"
