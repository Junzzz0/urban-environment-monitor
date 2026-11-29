"""
全局配置与环境变量加载。
"""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")

QWEATHER_KEY = os.getenv("QWEATHER_KEY", "")
AMAP_KEY = os.getenv("AMAP_KEY", "")
DB_PATH = os.getenv("DB_PATH", "database/weather_monitor.db")
SAMPLE_MODE = os.getenv("SAMPLE_MODE", "true").lower() == "true"

# 调度配置
CRON_INTERVAL_MINUTES = int(os.getenv("CRON_INTERVAL_MINUTES", "60"))

# API 基础地址
QWEATHER_WEATHER_URL = "https://devapi.qweather.com/v7/weather/now"
QWEATHER_AIR_URL = "https://devapi.qweather.com/v7/air/now"
AMAP_GEO_URL = "https://restapi.amap.com/v3/geocode/geo"


def get_db_url() -> str:
    db_path = BASE_DIR / DB_PATH
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{db_path.as_posix()}"


def is_online_mode() -> bool:
    """存在密钥且未强制示例模式时启用线上采集。"""
    return bool(QWEATHER_KEY and AMAP_KEY) and not SAMPLE_MODE
