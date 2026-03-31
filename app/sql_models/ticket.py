from datetime import datetime
from ..extensions import db


class Ticket(db.Model):
    __tablename__ = "tickets"

    id            = db.Column(db.Integer, primary_key=True, autoincrement=True)
    session_id    = db.Column(db.String(36), db.ForeignKey("chat_sessions.id"), nullable=False)
    ref_number    = db.Column(db.String(20), unique=True, nullable=False)
    transcript    = db.Column(db.JSON, nullable=True) # Store chat history up to escalation
    customer_name = db.Column(db.String(100), nullable=True)
    email         = db.Column(db.String(120), nullable=True)
    phone         = db.Column(db.String(20), nullable=True)
    status        = db.Column(db.String(20), default="open") # 'open', 'in_progress', 'resolved'
    priority      = db.Column(db.String(10), default="normal") # 'low', 'normal', 'high'
    agent_notes   = db.Column(db.Text, nullable=True)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    resolved_at   = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        return {
            "id":            self.id,
            "session_id":    self.session_id,
            "ref_number":    self.ref_number,
            "customer_name": self.customer_name,
            "email":         self.email,
            "phone":         self.phone,
            "status":        self.status,
            "priority":      self.priority,
            "agent_notes":   self.agent_notes,
            "created_at":    self.created_at.isoformat() if self.created_at else None,
            "resolved_at":   self.resolved_at.isoformat() if self.resolved_at else None,
        }
