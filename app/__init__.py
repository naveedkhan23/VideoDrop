import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config

# ── Extensions (created here, bound in create_app) ───────────
db = SQLAlchemy()

def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    cfg = Config()
    app.config.from_object(cfg)

    # ── Logging ───────────────────────────────────────────────
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    app.logger.setLevel(logging.INFO)

    # ── DB ────────────────────────────────────────────────────
    db.init_app(app)

    # ── Blueprints ────────────────────────────────────────────
    from app.routes.main    import main_bp
    from app.routes.api     import api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    # ── Create tables ─────────────────────────────────────────
    with app.app_context():
        db.create_all()
        app.logger.info("Database ready.")

    return app
