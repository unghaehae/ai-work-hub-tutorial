import os

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import URL

db = SQLAlchemy()


def database_url():
    required = ("POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD")
    missing = [key for key in required if not os.environ.get(key)]
    if missing:
        raise RuntimeError("데이터베이스 환경변수를 설정하세요: " + ", ".join(missing))
    return URL.create(
        "postgresql+psycopg2",
        username=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.getenv("POSTGRES_HOST", "postgres"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        database=os.environ["POSTGRES_DB"],
    )


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(SQLALCHEMY_TRACK_MODIFICATIONS=False, SEED_DEMO_DATA=True)
    if test_config:
        app.config.update(test_config)
    if "SQLALCHEMY_DATABASE_URI" not in app.config:
        app.config["SQLALCHEMY_DATABASE_URI"] = database_url()

    db.init_app(app)

    from .routes import bp
    from .seed import seed_demo_data

    app.register_blueprint(bp)

    with app.app_context():
        db.create_all()
        if app.config["SEED_DEMO_DATA"]:
            seed_demo_data()
    return app
