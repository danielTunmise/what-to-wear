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


def build_layered_suggestions(
    temp_max: float,
    apparent_temp_max: float,
    hourly_temperatures: List[float],
    hourly_times: List[str]
) -> List[str]:
    """Return time-based layering suggestions based on hourly temperature variation.

    Splits hourly data into morning (6-11), afternoon (12-17), and evening (18-23)
    using local hour from ISO timestamps. Computes average temp per part.
    If morning or evening avg differs from afternoon avg by >5°C, adds layered
    suggestion.

    Args:
        temp_max: Daily maximum temperature (not used but kept for API compatibility).
        apparent_temp_max: Feels-like maximum temperature (not used but kept for API compatibility).
        hourly_temperatures: List of hourly temperature values.
        hourly_times: List of ISO8601 timestamp strings.

    Returns:
        List of strings with layering advice, or empty list if no significant variation.
    """
    if not hourly_temperatures or not hourly_times:
        return []

    if len(hourly_temperatures) != len(hourly_times):
        return []

    morning_temps: List[float] = []
    afternoon_temps: List[float] = []
    evening_temps: List[float] = []

    for temp, time_str in zip(hourly_temperatures, hourly_times):
        try:
            hour = int(time_str[11:13])
        except (ValueError, IndexError):
            continue

        if 6 <= hour <= 11:
            morning_temps.append(temp)
        elif 12 <= hour <= 17:
            afternoon_temps.append(temp)
        elif 18 <= hour <= 23:
            evening_temps.append(temp)

    if not afternoon_temps:
        return []

    afternoon_avg = sum(afternoon_temps) / len(afternoon_temps)
    morning_avg = sum(morning_temps) / len(morning_temps) if morning_temps else afternoon_avg
    evening_avg = sum(evening_temps) / len(evening_temps) if evening_temps else afternoon_avg

    suggestions: List[str] = []

    morning_diff = afternoon_avg - morning_avg
    if morning_diff > 5:
        suggestions.append("light jacket for morning, remove later")

    evening_diff = afternoon_avg - evening_avg
    if evening_diff > 5:
        suggestions.append("light jacket for evening, bring one")

    return suggestions
