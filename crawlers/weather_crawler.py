"""
和风天气采集器。
"""
import random
from datetime import datetime
from typing import Dict, Any

from config import QWEATHER_KEY, QWEATHER_WEATHER_URL, SAMPLE_MODE
from crawlers.base_crawler import BaseCrawler
from utils.logger import logger
from utils.validator import validate_temperature, validate_humidity


# 基础天气数据模板
SAMPLE_WEATHER_BASE = {
    "北京": {"temp": 18, "humidity": 42, "windSpeed": 3.2, "text": "晴"},
    "上海": {"temp": 21, "humidity": 55, "windSpeed": 2.8, "text": "多云"},
    "广州": {"temp": 26, "humidity": 72, "windSpeed": 2.1, "text": "阴"},
    "深圳": {"temp": 28, "humidity": 68, "windSpeed": 3.5, "text": "多云"},
    "成都": {"temp": 19, "humidity": 78, "windSpeed": 1.8, "text": "阴"},
    "杭州": {"temp": 22, "humidity": 62, "windSpeed": 2.4, "text": "晴"},
    "武汉": {"temp": 20, "humidity": 65, "windSpeed": 2.9, "text": "多云"},
    "西安": {"temp": 17, "humidity": 48, "windSpeed": 3.0, "text": "晴"},
}


def generate_dynamic_weather(city_name: str) -> Dict[str, Any]:
    """生成动态天气数据，模拟真实 API 返回的数据波动"""
    base = SAMPLE_WEATHER_BASE.get(city_name)
    if not base:
        # 如果没有预设数据，生成随机数据
        base = {
            "temp": 20,
            "humidity": 60,
            "windSpeed": 2.5,
            "text": random.choice(["晴", "多云", "阴", "小雨"])
        }

    # 添加随机波动，模拟真实数据变化
    return {
        "temp": base["temp"] + random.uniform(-2, 2),  # 温度波动 ±2°C
        "humidity": max(0, min(100, base["humidity"] + random.randint(-5, 5))),  # 湿度波动 ±5%
        "windSpeed": max(0, base["windSpeed"] + random.uniform(-0.5, 0.5)),  # 风速波动 ±0.5
        "text": base["text"],
        "obsTime": datetime.now().isoformat(),  # 使用当前时间
    }


class WeatherCrawler(BaseCrawler):
    def __init__(self):
        super().__init__(QWEATHER_WEATHER_URL, QWEATHER_KEY)

    def fetch(self, city_name: str, location: str) -> Dict[str, Any]:
        """
        :param city_name: 展示用中文名
        :param location: 和风城市ID或经纬度 "lon,lat"
        """
        self.log_start("weather", city_name)
        if SAMPLE_MODE or not self.api_key:
            # 使用动态生成的示例数据，模拟真实 API 效果
            data = generate_dynamic_weather(city_name)
            logger.info(f"使用动态示例天气数据: {city_name} - {data['temp']:.1f}°C")
        else:
            params = {"key": self.api_key, "location": location}
            data = self.get(params).get("now", {})
        payload = {
            "temperature": validate_temperature(data.get("temp")),
            "humidity": validate_humidity(data.get("humidity")),
            "wind_speed": self.safe_float(data.get("windSpeed")),
            "text": data.get("text"),
            "collect_time": datetime.fromisoformat(data.get("obsTime")) if data.get("obsTime") else datetime.utcnow(),
        }
        self.log_done("weather", city_name)
        return payload
