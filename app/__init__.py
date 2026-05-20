import os
from functools import wraps
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, Response, request

from app.config import Config
from app.models import db

load_dotenv()


def check_auth(username: str, password: str, app_password: str) -> bool:
    return bool(app_password) and username == "admin" and password == app_password


def requires_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        app_password = Config.APP_PASSWORD
        if not app_password:
            return f(*args, **kwargs)
        auth = request.authorization
        if not auth or not check_auth(auth.username, auth.password, app_password):
            return Response(
                "Authentication required",
                401,
                {"WWW-Authenticate": 'Basic realm="AW Client Report Portal"'},
            )
        return f(*args, **kwargs)

    return decorated


def create_app(config_class=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    Path(app.config["PDF_OUTPUT_DIR"]).mkdir(parents=True, exist_ok=True)

    db.init_app(app)

    from app.routes import clients, exports, reports

    app.register_blueprint(clients.bp)
    app.register_blueprint(reports.bp)
    app.register_blueprint(exports.bp)

    @app.before_request
    def _auth():
        if Config.APP_PASSWORD and request.endpoint:
            public = {"static"}
            if request.endpoint not in public:
                auth = request.authorization
                if not auth or not check_auth(auth.username, auth.password, Config.APP_PASSWORD):
                    return Response(
                        "Authentication required",
                        401,
                        {"WWW-Authenticate": 'Basic realm="AW Client Report Portal"'},
                    )

    with app.app_context():
        db.create_all()

    return app
