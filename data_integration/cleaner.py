"""
数据清洗：去重、缺失与异常处理。
"""
import pandas as pd

from utils.validator import clamp


def clean_weather(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    df = df.drop_duplicates(subset=["city_id", "collect_time"]).copy()
    df["temperature"] = df["temperature"].apply(lambda x: clamp(x, -50, 50) if pd.notnull(x) else None)
    df["humidity"] = df["humidity"].apply(lambda x: clamp(x, 0, 100) if pd.notnull(x) else None)
    return df


def clean_air(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    df = df.drop_duplicates(subset=["city_id", "collect_time"]).copy()
    df["aqi"] = df["aqi"].apply(lambda x: clamp(x, 0, 500) if pd.notnull(x) else None)
    return df
