"""
路由与 API 定义。
"""
from flask import Blueprint, jsonify, render_template

from database.db_manager import session_scope, list_cities, latest_weather, latest_air
from database.models import HealthIndex, City
from data_integration.health_calculator import calculate_health_index
from data_integration.merger import merge_latest
from visualization import charts, maps

bp = Blueprint("main", __name__)


def city_to_dict(city):
    return {
        "id": city.id,
        "name": city.name,
        "province": city.province,
        "longitude": city.longitude,
        "latitude": city.latitude,
    }


@bp.route("/")
def index():
    with session_scope() as session:
        cities = list_cities(session)
        payload = []
        for c in cities:
            air = latest_air(session, c.id)
            payload.append(
                {"name": c.name, "lat": c.latitude, "lon": c.longitude, "aqi": air.aqi if air else 50}
            )
    return render_template("index.html", map_html=maps.heatmap(payload))


@bp.route("/city/<int:city_id>")
def city_detail(city_id: int):
    with session_scope() as session:
        cities = list_cities(session)
        if not cities:
            return render_template("city_detail.html", city={}, weather=None, air=None, line_opts="{}", bar_opts="{}", radar_opts="{}", pie_opts="{}")
        city = session.get(City, city_id) or cities[0]
        weather = latest_weather(session, city.id)
        air = latest_air(session, city.id)
        chart_opts = charts.temperature_line(session, city.id)
        bar_opts = charts.aqi_bar(city.name if city else "城市", [air.pm25 if air else 0, air.pm10 if air else 0, air.aqi if air else 0])
        radar_opts = charts.radar_metrics(
            city.name if city else "城市",
            [
                (getattr(weather, "temperature", None) or 0) + 50,
                getattr(weather, "humidity", None) or 0,
                100 - (air.aqi or 0) / 5 if air else 60,
                (getattr(weather, "wind_speed", None) or 0) * 10,
                80,
            ],
        )
        pie_opts = charts.pollutant_pie(city.name if city else "城市", air.pm25 if air else 0, air.pm10 if air else 0)
    return render_template(
        "city_detail.html",
        city=city,
        weather=weather,
        air=air,
        line_opts=chart_opts,
        bar_opts=bar_opts,
        radar_opts=radar_opts,
        pie_opts=pie_opts,
    )


@bp.route("/history")
def history_page():
    return render_template("history.html")


@bp.route("/forecast")
def forecast_page():
    return render_template("forecast.html")


@bp.route("/api/cities")
def api_cities():
    with session_scope() as session:
        cities = list_cities(session)
    return jsonify([city_to_dict(c) for c in cities])


@bp.route("/api/realtime/<int:city_id>")
def api_realtime(city_id: int):
    with session_scope() as session:
        weather = latest_weather(session, city_id)
        air = latest_air(session, city_id)
    return jsonify(
        {
            "weather": {
                "temperature": getattr(weather, "temperature", None),
                "humidity": getattr(weather, "humidity", None),
                "wind_speed": getattr(weather, "wind_speed", None),
                "text": getattr(weather, "text", None),
            },
            "air": {
                "aqi": getattr(air, "aqi", None),
                "pm25": getattr(air, "pm25", None),
                "pm10": getattr(air, "pm10", None),
                "category": getattr(air, "category", None),
            },
        }
    )


@bp.route("/api/health/<int:city_id>")
def api_health(city_id: int):
    with session_scope() as session:
        health = (
            session.query(HealthIndex)
            .filter(HealthIndex.city_id == city_id)
            .order_by(HealthIndex.collect_time.desc())
            .first()
        )
        merged = merge_latest(session, city_id)
        if merged:
            overall, level, advise, w_score, a_score = calculate_health_index(merged)
            response = {
                "overall_score": overall,
                "health_level": level,
                "suggestion": advise,
                "weather_score": w_score,
                "air_score": a_score,
            }
        else:
            response = {
                "overall_score": getattr(health, "overall_score", None),
                "health_level": getattr(health, "health_level", None),
                "suggestion": getattr(health, "suggestion", None),
                "weather_score": getattr(health, "weather_score", None),
                "air_score": getattr(health, "air_score", None),
            }
    return jsonify(response)
