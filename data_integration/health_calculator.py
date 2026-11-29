"""
环境健康指数计算。
"""
from typing import Dict, Tuple
from utils.validator import clamp


def weather_score(temperature: float | None, humidity: float | None, wind_speed: float | None) -> float:
    temp_score = 100 - abs((temperature or 0) - 22) * 3
    humid_score = 100 - abs((humidity or 50) - 50) * 1.2
    wind_score = 100 - abs((wind_speed or 2) - 2) * 10
    score = (temp_score * 0.4 + humid_score * 0.4 + wind_score * 0.2)
    return clamp(score, 0, 100)


def air_score(aqi: float | None) -> float:
    if aqi is None:
        return 50.0
    return clamp(100 - aqi / 5, 0, 100)


def level_from_score(score: float) -> str:
    if score >= 85:
        return "优"
    if score >= 70:
        return "良"
    if score >= 50:
        return "中"
    return "差"


def suggestion(score: float) -> str:
    if score >= 85:
        return "环境优秀，户外活动友好。"
    if score >= 70:
        return "环境良好，可正常出行。"
    if score >= 50:
        return "环境一般，敏感人群适度防护。"
    return "环境较差，建议减少户外活动。"


def calculate_health_index(record: Dict) -> Tuple[float, str, str, float, float]:
    w_score = weather_score(record.get("temperature"), record.get("humidity"), record.get("wind_speed"))
    a_score = air_score(record.get("aqi"))
    overall = clamp(w_score * 0.4 + a_score * 0.6, 0, 100)
    level = level_from_score(overall)
    advise = suggestion(overall)
    return overall, level, advise, w_score, a_score
