"""
数据库管理封装，提供常用写入与查询。
"""
from contextlib import contextmanager
from datetime import datetime, timedelta
from typing import List, Optional

from sqlalchemy import select, desc

from database.models import SessionLocal, City, WeatherData, AirQuality, HealthIndex
from utils.logger import logger


@contextmanager
def session_scope():
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception as exc:  # pragma: no cover - 运行时异常记录
        session.rollback()
        logger.exception(exc)
        raise
    finally:
        session.close()


def upsert_city(session, name: str, province: str, lon: float, lat: float) -> City:
    city = session.execute(select(City).where(City.name == name)).scalar_one_or_none()
    if city:
        return city
    city = City(name=name, province=province, longitude=lon, latitude=lat)
    session.add(city)
    session.flush()
    return city


def add_weather(session, city: City, payload: dict) -> WeatherData:
    record = WeatherData(
        city_id=city.id,
        temperature=payload.get("temperature"),
        humidity=payload.get("humidity"),
        wind_speed=payload.get("wind_speed"),
        text=payload.get("text"),
        collect_time=payload.get("collect_time", datetime.utcnow()),
    )
    session.add(record)
    return record


def add_air_quality(session, city: City, payload: dict) -> AirQuality:
    record = AirQuality(
        city_id=city.id,
        aqi=payload.get("aqi"),
        pm25=payload.get("pm25"),
        pm10=payload.get("pm10"),
        category=payload.get("category"),
        collect_time=payload.get("collect_time", datetime.utcnow()),
    )
    session.add(record)
    return record


def add_health_index(session, city: City, payload: dict) -> HealthIndex:
    record = HealthIndex(
        city_id=city.id,
        weather_score=payload.get("weather_score"),
        air_score=payload.get("air_score"),
        overall_score=payload.get("overall_score"),
        health_level=payload.get("health_level"),
        suggestion=payload.get("suggestion"),
        collect_time=payload.get("collect_time", datetime.utcnow()),
    )
    session.add(record)
    return record


def latest_weather(session, city_id: int) -> Optional[WeatherData]:
    return session.execute(
        select(WeatherData).where(WeatherData.city_id == city_id).order_by(desc(WeatherData.collect_time))
    ).scalars().first()


def latest_air(session, city_id: int) -> Optional[AirQuality]:
    return session.execute(
        select(AirQuality).where(AirQuality.city_id == city_id).order_by(desc(AirQuality.collect_time))
    ).scalars().first()


def history_weather(session, city_id: int, hours: int = 24) -> List[WeatherData]:
    since = datetime.utcnow() - timedelta(hours=hours)
    return session.execute(
        select(WeatherData).where(WeatherData.city_id == city_id, WeatherData.collect_time >= since)
    ).scalars().all()


def list_cities(session) -> List[City]:
    return session.execute(select(City)).scalars().all()
