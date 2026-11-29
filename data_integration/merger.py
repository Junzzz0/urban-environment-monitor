"""
数据合并：按城市与时间对齐最新记录。
"""
from typing import Optional, Dict
from database import db_manager


def merge_latest(session, city_id: int) -> Optional[Dict]:
    weather = db_manager.latest_weather(session, city_id)
    air = db_manager.latest_air(session, city_id)
    if not weather or not air:
        return None
    return {
        "city_id": city_id,
        "temperature": weather.temperature,
        "humidity": weather.humidity,
        "wind_speed": weather.wind_speed,
        "aqi": air.aqi,
        "pm25": air.pm25,
        "pm10": air.pm10,
        "collect_time": max(weather.collect_time, air.collect_time),
    }
