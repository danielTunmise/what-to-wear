"""Suggestion engine: clothing advice from daily weather values.

Pure function applying the owner's thresholds for temperature, rain, UV,
and extreme heat. Returns an icon and an ordered suggestion list.
"""

from typing import List, Tuple


def build_suggestions(temp_max: float, precip_prob_max: int, uv_max: float) -> Tuple[str, List[str]]:
    """Return (icon, suggestions) for the given daily weather values.

    Icon is 'rain' when precipitation probability is over 30 percent,
    otherwise 'sun'.

    Suggestions follow the owner's thresholds in this order:
    temperature band, extreme-heat addition, rain, UV.
    """
    suggestions: List[str] = []

    if temp_max < 10:
        suggestions.append("coat")
    elif temp_max <= 20:
        suggestions.append("light jacket")
    else:
        suggestions.append("t-shirt")

    if temp_max > 32:
        suggestions.append("light clothes and water")

    if precip_prob_max > 30:
        suggestions.append("umbrella")

    if uv_max > 5:
        suggestions.append("sunglasses")

    icon = "rain" if precip_prob_max > 30 else "sun"
    return icon, suggestions
