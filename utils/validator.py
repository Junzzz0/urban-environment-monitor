"""
数据校验与转换工具。
"""
from datetime import datetime
from typing import Optional


def clamp(value: float, min_value: float, max_value: float) -> float:
    return max(min_value, min(value, max_value))


def validate_temperature(value: Optional[float]) -> Optional[float]:
    if value is None:
        return None
    if -50 <= value <= 50:
        return float(value)
    return None


def validate_humidity(value: Optional[float]) -> Optional[float]:
    if value is None:
        return None
    if 0 <= value <= 100:
        return float(value)
    return None


def validate_aqi(value: Optional[float]) -> Optional[float]:
    if value is None:
        return None
    if 0 <= value <= 500:
        return float(value)
    return None


def parse_iso(dt_str: str) -> datetime:
    return datetime.fromisoformat(dt_str)
