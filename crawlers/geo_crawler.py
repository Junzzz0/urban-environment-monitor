"""
地理信息采集器，高德 API 
"""
from typing import Dict, Any, List

from config import AMAP_KEY, AMAP_GEO_URL, SAMPLE_MODE
from crawlers.base_crawler import BaseCrawler
from utils.logger import logger

SAMPLE_CITIES = [
    {"name": "北京", "province": "北京市", "location": "116.4074,39.9042"},
    {"name": "上海", "province": "上海市", "location": "121.4737,31.2304"},
    {"name": "广州", "province": "广东省", "location": "113.2644,23.1291"},
    {"name": "深圳", "province": "广东省", "location": "114.0579,22.5431"},
    {"name": "成都", "province": "四川省", "location": "104.0668,30.5728"},
    {"name": "杭州", "province": "浙江省", "location": "120.1551,30.2741"},
    {"name": "武汉", "province": "湖北省", "location": "114.3055,30.5931"},
    {"name": "西安", "province": "陕西省", "location": "108.9398,34.3416"},
]


class GeoCrawler(BaseCrawler):
    def __init__(self):
        super().__init__(AMAP_GEO_URL, AMAP_KEY)

    def fetch_city(self, city_name: str) -> Dict[str, Any]:
        if SAMPLE_MODE or not self.api_key:
            for item in SAMPLE_CITIES:
                if item["name"] == city_name:
                    return item
            raise ValueError("no sample city")
        params = {"address": city_name, "key": self.api_key}
        resp = self.get(params)
        first = resp.get("geocodes", [{}])[0]
        return {
            "name": city_name,
            "province": first.get("province", ""),
            "location": first.get("location", ""),
        }

    def default_cities(self) -> List[Dict[str, Any]]:
        if SAMPLE_MODE or not self.api_key:
            return SAMPLE_CITIES
        logger.info("使用线上高德 API 获取示例城市列表")
        # 可以根据需要调整返回的城市数量
        return [self.fetch_city(city["name"]) for city in SAMPLE_CITIES[:5]]
