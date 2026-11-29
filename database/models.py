"""
SQLAlchemy 模型定义与会话工厂。
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, create_engine, ForeignKey
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from config import get_db_url

Base = declarative_base()


class City(Base):
    __tablename__ = "cities"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, index=True)
    province = Column(String(50))
    longitude = Column(Float)
    latitude = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

    weather = relationship("WeatherData", back_populates="city")
    air_quality = relationship("AirQuality", back_populates="city")
    health = relationship("HealthIndex", back_populates="city")


class WeatherData(Base):
    __tablename__ = "weather_data"
    id = Column(Integer, primary_key=True, autoincrement=True)
    city_id = Column(Integer, ForeignKey("cities.id"))
    temperature = Column(Float)
    humidity = Column(Float)
    wind_speed = Column(Float)
    text = Column(String(50))
    collect_time = Column(DateTime, default=datetime.utcnow, index=True)

    city = relationship("City", back_populates="weather")


class AirQuality(Base):
    __tablename__ = "air_quality"
    id = Column(Integer, primary_key=True, autoincrement=True)
    city_id = Column(Integer, ForeignKey("cities.id"))
    aqi = Column(Float)
    pm25 = Column(Float)
    pm10 = Column(Float)
    category = Column(String(50))
    collect_time = Column(DateTime, default=datetime.utcnow, index=True)

    city = relationship("City", back_populates="air_quality")


class HealthIndex(Base):
    __tablename__ = "health_index"
    id = Column(Integer, primary_key=True, autoincrement=True)
    city_id = Column(Integer, ForeignKey("cities.id"))
    weather_score = Column(Float)
    air_score = Column(Float)
    overall_score = Column(Float)
    health_level = Column(String(20))
    suggestion = Column(String(255))
    collect_time = Column(DateTime, default=datetime.utcnow, index=True)

    city = relationship("City", back_populates="health")


def get_engine():
    return create_engine(get_db_url(), echo=False, future=True)


SessionLocal = sessionmaker(bind=get_engine(), autoflush=False, expire_on_commit=False)


def init_db():
    engine = get_engine()
    Base.metadata.create_all(engine)
