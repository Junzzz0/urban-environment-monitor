# Urban Environment Monitor · 智慧城市环境健康监测与预警平台

A Flask and SQLite dashboard that collects weather and air-quality data, normalizes it, and computes a city-level environmental health index. The built-in sample mode exercises the pipeline without API credentials.

一个集数据采集、清洗集成、健康指数计算与可视化展示于一体的课程实验项目。核心流程：采集天气/空气质量/地理数据 → 清洗与集成 → 计算健康指数 → Flask Web 展示。

## 快速开始
- Python 3.10+ 推荐，先准备虚拟环境：`python -m venv venv && venv\Scripts\activate`
- 安装依赖：`pip install -r requirements.txt`
- 默认使用内置示例数据。若要接入外部 API，复制 `.env.example` 为 `.env`，填写 `QWEATHER_KEY` 和 `AMAP_KEY`，并设 `SAMPLE_MODE=false`。
- 初始化数据库：`python run.py --init-db`
- 运行一次采集并集成：`python run.py --collect-once`
- 启动 Web：`python run.py --serve`，访问 `http://127.0.0.1:5000`。

## 目录结构
- `crawlers/` 采集器与定时调度
- `data_integration/` 清洗、转换、合并、健康指数算法
- `database/` SQLAlchemy 模型与数据库管理
- `visualization/` pyecharts 与 folium 可视化封装
- `web/` Flask 应用、路由与模板
- `data/` 原始与处理后数据存档
- `utils/` 日志、校验等工具

## 主要功能
- 支持和风天气、高德地理信息采集（带重试与范围校验），缺省使用示例数据离线演示
- SQLite 持久化，ORM 模型覆盖城市、天气、空气质量、健康指数表
- 清洗去重、异常/缺失处理，统一时间与单位
- 健康指数计算：天气舒适度 + 空气质量加权评分，给出等级与建议
- Flask API：`/api/cities`、`/api/realtime/<city_id>`、`/api/health/<city_id>`
- 页面：实时监测大屏、城市详情、历史分析、预测与建议（内含占位图表与示例数据）

## 演示与扩展
- 运行 `python run.py --collect-once` 后，采集记录和健康指数会写入 `database/weather_monitor.db`。
- Web 页面默认展示示例数据，接入真实 API 后自动切换为实时数据。
- 可在 `data_integration/health_calculator.py` 调整权重与评分阈值以体现创新点。

## 注意
- 采集频率默认 1 小时，可在 `config.py` 中修改。
