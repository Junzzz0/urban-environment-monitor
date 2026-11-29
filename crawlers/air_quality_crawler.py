"""
空气质量采集器。
"""
import random
from datetime import datetime
from typing import Dict, Any

from config import QWEATHER_KEY, QWEATHER_AIR_URL, SAMPLE_MODE
from crawlers.base_crawler import BaseCrawler
from utils.logger import logger
from utils.validator import validate_aqi


# 基础空气质量数据模板
SAMPLE_AIR_BASE = {
    "北京": {"aqi": 85, "pm2p5": 35, "pm10": 60, "category": "良"},
    "上海": {"aqi": 78, "pm2p5": 28, "pm10": 55, "category": "良"},
    "广州": {"aqi": 65, "pm2p5": 22, "pm10": 45, "category": "良"},
    "深圳": {"aqi": 58, "pm2p5": 18, "pm10": 38, "category": "良"},
    "成都": {"aqi": 95, "pm2p5": 42, "pm10": 75, "category": "良"},
    "杭州": {"aqi": 72, "pm2p5": 25, "pm10": 50, "category": "良"},
    "武汉": {"aqi": 88, "pm2p5": 32, "pm10": 65, "category": "良"},
    "西安": {"aqi": 105, "pm2p5": 48, "pm10": 82, "category": "轻度污染"},
}


def generate_dynamic_air(city_name: str) -> Dict[str, Any]:
    """生成动态空气质量数据，模拟真实 API 返回的数据波动"""
    base = SAMPLE_AIR_BASE.get(city_name)
    if not base:
        # 如果没有预设数据，生成随机数据
        base = {
            "aqi": 75,
            "pm2p5": 30,
            "pm10": 55,
            "category": "良"
        }

    # 添加随机波动
    aqi = max(0, base["aqi"] + random.randint(-10, 10))  # AQI 波动 ±10

    # 根据 AQI 值确定等级
    if aqi <= 50:
        category = "优"
    elif aqi <= 100:
        category = "良"
    elif aqi <= 150:
        category = "轻度污染"
    elif aqi <= 200:
        category = "中度污染"
    elif aqi <= 300:
        category = "重度污染"
    else:
        category = "严重污染"

    return {
        "aqi": aqi,
        "pm2p5": max(0, base["pm2p5"] + random.randint(-5, 5)),  # PM2.5 波动 ±5
        "pm10": max(0, base["pm10"] + random.randint(-8, 8)),  # PM10 波动 ±8
        "category": category,
        "pubTime": datetime.now().isoformat(),  # 使用当前时间
    }


class AirQualityCrawler(BaseCrawler):
    def __init__(self):
        super().__init__(QWEATHER_AIR_URL, QWEATHER_KEY)

    def fetch(self, city_name: str, location: str) -> Dict[str, Any]:
        self.log_start("air", city_name)
        if SAMPLE_MODE or not self.api_key:
            # 使用动态生成的示例数据，模拟真实 API 效果
            data = generate_dynamic_air(city_name)
            logger.info(f"使用动态示例空气质量数据: {city_name} - AQI {data['aqi']} ({data['category']})")
        else:
            params = {"key": self.api_key, "location": location}
            data = self.get(params).get("now", {})
        payload = {
            "aqi": validate_aqi(data.get("aqi")),
            "pm25": self.safe_float(data.get("pm2p5")),
            "pm10": self.safe_float(data.get("pm10")),
            "category": data.get("category"),
            "collect_time": datetime.fromisoformat(data.get("pubTime")) if data.get("pubTime") else datetime.utcnow(),
        }
        self.log_done("air", city_name)
        return payload
