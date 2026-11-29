"""
字段转换与时间格式统一。
"""
import pandas as pd


def unify_datetime(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    df = df.copy()
    df["collect_time"] = pd.to_datetime(df["collect_time"])
    return df


def rename_columns(df: pd.DataFrame, mapping: dict) -> pd.DataFrame:
    if df.empty:
        return df
    return df.rename(columns=mapping)
