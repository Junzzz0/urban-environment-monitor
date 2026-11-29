"""
Flask 应用入口。
"""
from flask import Flask
from web.routes import bp
from config import BASE_DIR


def create_app():
    app = Flask(
        __name__,
        template_folder=str(BASE_DIR / "web" / "templates"),
        static_folder=str(BASE_DIR / "web" / "static"),
    )
    app.register_blueprint(bp)
    return app


app = create_app()


if __name__ == "__main__":  # pragma: no cover
    app.run(debug=True)
