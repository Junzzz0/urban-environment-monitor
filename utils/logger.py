"""
日志工具，统一格式与输出。
"""
from loguru import logger
from pathlib import Path

LOG_PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "app.log"
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

logger.add(
    LOG_PATH,
    rotation="5 MB",
    retention="7 days",
    encoding="utf-8",
    enqueue=True,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level}</level> | {message}",
)

__all__ = ["logger"]
