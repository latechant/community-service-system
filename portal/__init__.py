import os
from datetime import timedelta
from pathlib import Path
import click
from flask import Flask, request, session
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from .models import User, db


def create_app(config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(SECRET_KEY=os.environ.get("PORTAL_SECRET"),
        SQLALCHEMY_DATABASE_URI=os.environ.get("PORTAL_DB", "sqlite:///portal.sqlite"),
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=30))
    app.config.update(config or {})
    if not app.secret_key:
        raise RuntimeError("请先设置 PORTAL_SECRET")
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    CSRFProtect(app)
    login = LoginManager(app)
    login.login_view = "site.login"
    login.login_message = "请先登录"
    login.user_loader(lambda value: db.session.get(User, int(value)))
    @app.before_request
    def remember_booking():
        from flask_login import current_user
        if request.method == "GET" and request.endpoint == "site.book" and not current_user.is_authenticated:
            session["pending_service"] = request.view_args["id"]

    from .web import site
    app.register_blueprint(site)

    @app.cli.command("init-db")
    def initialize():
        from .data import seed
        db.create_all()
        seed()
        click.echo("数据库已就绪")

    @app.cli.command("make-admin")
    @click.argument("username")
    def make_admin(username):
        user = User.query.filter_by(username=username).one()
        user.admin = True
        db.session.commit()
    return app
