"""
定时调度入口，负责采集天气/空气质量并写入数据库。
"""
from typing import List

import schedule

from crawlers.geo_crawler import GeoCrawler
from crawlers.weather_crawler import WeatherCrawler
from crawlers.air_quality_crawler import AirQualityCrawler
from database.db_manager import session_scope, upsert_city, add_weather, add_air_quality
from utils.logger import logger
from config import CRON_INTERVAL_MINUTES


geo = GeoCrawler()
weather = WeatherCrawler()
air = AirQualityCrawler()


def collect_once(cities: List[dict] | None = None) -> List[int]:
    """
    采集一次天气和空气质量数据，返回处理的 city_id 列表。
    """
    city_payloads = cities or geo.default_cities()
    processed_ids = []
    with session_scope() as session:
        for city in city_payloads:
            try:
                city_obj = upsert_city(
                    session,
                    name=city["name"],
                    province=city.get("province", ""),
                    lon=float(city["location"].split(",")[0]),
                    lat=float(city["location"].split(",")[1]),
                )
                weather_payload = weather.fetch(city_obj.name, city["location"])
                air_payload = air.fetch(city_obj.name, city["location"])
                add_weather(session, city_obj, weather_payload)
                add_air_quality(session, city_obj, air_payload)
                processed_ids.append(city_obj.id)
            except Exception as exc:  # pragma: no cover
                logger.exception(f"采集 {city['name']} 失败: {exc}")
    return processed_ids


def start_scheduler():
    schedule.every(CRON_INTERVAL_MINUTES).minutes.do(collect_once)
    logger.info(f"采集调度已启动，间隔 {CRON_INTERVAL_MINUTES} 分钟")
    while True:  # pragma: no cover - 手动运行时启用
        schedule.run_pending()
