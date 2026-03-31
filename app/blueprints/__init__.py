from .auth import auth_bp
from .chat import chat_bp
from .services import services_bp
from .appointments import appointments_bp
from .tickets import tickets_bp
from .analytics import analytics_bp
from .admin import admin_bp

__all__ = [
    "auth_bp",
    "chat_bp",
    "services_bp",
    "appointments_bp",
    "tickets_bp",
    "analytics_bp",
    "admin_bp"
]
