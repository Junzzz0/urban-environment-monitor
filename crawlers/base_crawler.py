"""
采集器基类：统一请求、重试与日志。
"""
import time
from typing import Any, Dict, Optional

import requests
from retrying import retry
from utils.logger import logger


class BaseCrawler:
    def __init__(self, base_url: str, api_key: str | None = None):
        self.base_url = base_url
        self.api_key = api_key

    @retry(stop_max_attempt_number=3, wait_exponential_multiplier=500, wait_exponential_max=4000)
    def get(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """统一 GET 调用，带简单重试。"""
        resp = requests.get(self.base_url, params=params, timeout=8)
        if resp.status_code == 403:
            logger.error(f"API 返回 403 错误，请检查 API Key 配置。响应内容: {resp.text}")
        resp.raise_for_status()
        return resp.json()

    def log_start(self, name: str, city: str):
        logger.info(f"{name} start -> {city}")

    def log_done(self, name: str, city: str):
        logger.info(f"{name} done -> {city}")

    @staticmethod
    def safe_float(value: Optional[str]) -> Optional[float]:
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def now_ts() -> float:
        return time.time()
