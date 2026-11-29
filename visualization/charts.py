"""
pyecharts 图表生成，返回可嵌入模板的 JSON 配置。
"""
from pyecharts.charts import Line, Bar, Radar, Pie
from pyecharts import options as opts

from database.db_manager import history_weather


def temperature_line(session, city_id: int):
    records = history_weather(session, city_id, hours=24)
    x = [r.collect_time.strftime("%H:%M") for r in records]
    y = [r.temperature for r in records]
    chart = (
        Line()
        .add_xaxis(x)
        .add_yaxis("温度(°C)", y, is_smooth=True)
        .set_global_opts(title_opts=opts.TitleOpts(title="24小时温度变化"))
    )
    return chart.dump_options_with_quotes()


def aqi_bar(city_name: str, values: list):
    chart = (
        Bar()
        .add_xaxis(["PM2.5", "PM10", "AQI"])
        .add_yaxis(city_name, values)
        .set_global_opts(title_opts=opts.TitleOpts(title="空气质量指标"))
    )
    return chart.dump_options_with_quotes()


def radar_metrics(title: str, values: list[float]):
    schema = [
        {"name": "温度", "max": 100},
        {"name": "湿度", "max": 100},
        {"name": "AQI", "max": 100},
        {"name": "风速", "max": 100},
        {"name": "舒适度", "max": 100},
    ]
    chart = (
        Radar()
        .add_schema(schema)
        .add(title, [values])
        .set_global_opts(title_opts=opts.TitleOpts(title="综合指标雷达图"))
    )
    return chart.dump_options_with_quotes()


def pollutant_pie(city_name: str, pm25: float, pm10: float):
    data = [opts.PieItem(name="PM2.5", value=pm25), opts.PieItem(name="PM10", value=pm10)]
    chart = Pie().add(city_name, data).set_global_opts(title_opts=opts.TitleOpts(title="污染物占比"))
    return chart.dump_options_with_quotes()
