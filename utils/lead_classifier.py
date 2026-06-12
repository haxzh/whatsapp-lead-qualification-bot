from __future__ import annotations

from typing import Optional


BUSINESS_TYPE_ALIASES = {
    "meesho seller": "Meesho Seller",
    "meesho": "Meesho Seller",
    "amazon seller": "Amazon Seller",
    "amazon": "Amazon Seller",
    "dono": "Dono",
    "both": "Dono",
    "naya hai": "Naya Hai",
    "new": "Naya Hai",
    "new business": "Naya Hai",
}


def normalize_business_type(raw_value: str) -> Optional[str]:
    """Normalize and validate business type input."""
    normalized_value = raw_value.strip().lower()
    return BUSINESS_TYPE_ALIASES.get(normalized_value)


def classify_lead(business_type: str, monthly_orders: int) -> str:
    """Classify a lead as HOT, WARM, or COLD."""
    if business_type == "Naya Hai":
        return "COLD"

    if monthly_orders >= 500:
        return "HOT"

    return "WARM"
