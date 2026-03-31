from flask import Flask
from .config import get_config
from .extensions import db, jwt, cors, init_mongo


def create_app():
    app = Flask(__name__, static_folder="../frontend", static_url_path="")
    app.config.from_object(get_config())

    # ── Extensions ──────────────────────────────────────
    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})
    init_mongo(app)

    # ── Blueprints ──────────────────────────────────────
    from .blueprints.auth import auth_bp
    from .blueprints.chat import chat_bp
    from .blueprints.services import services_bp
    from .blueprints.appointments import appointments_bp
    from .blueprints.tickets import tickets_bp
    from .blueprints.analytics import analytics_bp
    from .blueprints.admin import admin_bp

    app.register_blueprint(auth_bp,         url_prefix="/api/auth")
    app.register_blueprint(chat_bp,         url_prefix="/api/chat")
    app.register_blueprint(services_bp,     url_prefix="/api")
    app.register_blueprint(appointments_bp, url_prefix="/api/appointments")
    app.register_blueprint(tickets_bp,      url_prefix="/api/tickets")
    app.register_blueprint(analytics_bp,    url_prefix="/api/admin/analytics")
    app.register_blueprint(admin_bp,        url_prefix="/api/admin")

    # ── Create SQL tables ────────────────────────────────
    with app.app_context():
        db.create_all()

    # ── Serve frontend ───────────────────────────────────
    from flask import send_from_directory
    import os

    @app.route("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    @app.route("/admin")
    def admin_ui():
        return send_from_directory(
            os.path.join(app.static_folder, "admin"), "index.html"
        )

    return app
