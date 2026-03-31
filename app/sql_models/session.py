import uuid
from datetime import datetime
from ..extensions import db


def gen_uuid():
    return str(uuid.uuid4())


class ChatSession(db.Model):
    __tablename__ = "chat_sessions"

    id             = db.Column(db.String(36), primary_key=True, default=gen_uuid)
    session_token  = db.Column(db.String(64), unique=True, nullable=False)
    customer_id    = db.Column(db.Integer, db.ForeignKey("customers.id"), nullable=True)
    started_at     = db.Column(db.DateTime, default=datetime.utcnow)
    last_active    = db.Column(db.DateTime, default=datetime.utcnow)
    is_active      = db.Column(db.Boolean, default=True)

    messages  = db.relationship("ChatMessage", backref="session", lazy=True, cascade="all, delete-orphan")
    tickets   = db.relationship("Ticket",      backref="session", lazy=True)
    feedbacks = db.relationship("Feedback",    backref="session", lazy=True)

    def touch(self):
        self.last_active = datetime.utcnow()

    def to_dict(self):
        return {
            "id":           self.id,
            "session_token": self.session_token,
            "customer_id":  self.customer_id,
            "started_at":   self.started_at.isoformat(),
            "last_active":  self.last_active.isoformat(),
            "is_active":    self.is_active,
        }


class ChatMessage(db.Model):
    __tablename__ = "chat_messages"

    id             = db.Column(db.Integer, primary_key=True, autoincrement=True)
    session_id     = db.Column(db.String(36), db.ForeignKey("chat_sessions.id"), nullable=False)
    role           = db.Column(db.String(10), nullable=False)   # 'user' | 'bot'
    content        = db.Column(db.Text, nullable=False)
    masked_content = db.Column(db.Text, nullable=True)          # PII-masked version
    intent         = db.Column(db.String(50), nullable=True)
    confidence     = db.Column(db.Float, nullable=True)
    latency_ms     = db.Column(db.Integer, nullable=True)
    timestamp      = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id":         self.id,
            "session_id": self.session_id,
            "role":       self.role,
            "content":    self.content,
            "intent":     self.intent,
            "confidence": self.confidence,
            "latency_ms": self.latency_ms,
            "timestamp":  self.timestamp.isoformat(),
        }
