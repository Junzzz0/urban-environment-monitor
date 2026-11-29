"""
folium 地图生成。
"""
import folium
from folium.plugins import HeatMap
from typing import List, Dict


def heatmap(cities: List[Dict]) -> str:
    """
    cities: [{"name":..,"lat":..,"lon":..,"aqi":..}]
    返回 HTML 字符串，可直接在模板中渲染。
    """
    if not cities:
        return "<p>暂无数据</p>"
    center_lat = sum(c["lat"] for c in cities) / len(cities)
    center_lon = sum(c["lon"] for c in cities) / len(cities)
    # 使用高德地图底图，国内访问更稳定
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=5,
        tiles='https://webrd01.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}',
        attr='高德地图'
    )
    heat_data = [[c["lat"], c["lon"], c.get("aqi", 50)] for c in cities]
    HeatMap(heat_data, radius=18, blur=30, min_opacity=0.3).add_to(m)
    for c in cities:
        folium.Marker([c["lat"], c["lon"]], tooltip=f"{c['name']} AQI:{c.get('aqi')}").add_to(m)
    # 使用完整 HTML 以适配 Flask，而不是仅 Notebook repr（避免“Trust Notebook”提示）
    return m.get_root().render()
