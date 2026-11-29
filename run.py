"""
命令行入口：初始化数据库、采集一次、启动Web。
"""
import argparse
from pathlib import Path

from crawlers.scheduler import collect_once
from database.models import init_db, City
from database.db_manager import session_scope, add_health_index
from data_integration.merger import merge_latest
from data_integration.health_calculator import calculate_health_index
from utils.logger import logger
from web.app import app


def integrate_health(city_ids):
    with session_scope() as session:
        for cid in city_ids:
            merged = merge_latest(session, cid)
            if not merged:
                continue
            city = session.get(City, cid)
            overall, level, advise, w_score, a_score = calculate_health_index(merged)
            add_health_index(
                session,
                city,
                {
                    "overall_score": overall,
                    "health_level": level,
                    "suggestion": advise,
                    "weather_score": w_score,
                    "air_score": a_score,
                    "collect_time": merged["collect_time"],
                },
            )
    logger.info("健康指数已写入")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--init-db", action="store_true", help="初始化数据库")
    parser.add_argument("--collect-once", action="store_true", help="立即采集一次并集成")
    parser.add_argument("--serve", action="store_true", help="启动 Web 服务")
    args = parser.parse_args()

    if args.init_db:
        init_db()
        Path("data/processed").mkdir(parents=True, exist_ok=True)
        logger.info("数据库初始化完成")

    if args.collect_once:
        city_ids = collect_once()
        integrate_health(city_ids)
        logger.info("采集与集成完成")

    if args.serve:
        app.run(host="127.0.0.1", port=5000)


if __name__ == "__main__":  # pragma: no cover
    main()
