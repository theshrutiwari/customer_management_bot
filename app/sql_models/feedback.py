from datetime import datetime
from ..extensions import db


class Feedback(db.Model):
    __tablename__ = "feedback"

    id               = db.Column(db.Integer, primary_key=True, autoincrement=True)
    session_id       = db.Column(db.String(36), db.ForeignKey("chat_sessions.id"), nullable=False)
    message_id       = db.Column(db.Integer, db.ForeignKey("chat_messages.id"), nullable=False)
    rating           = db.Column(db.Integer, nullable=False) # e.g., 1 (bad), 5 (good)
    comment          = db.Column(db.Text, nullable=True)
    auto_flagged     = db.Column(db.Boolean, default=False)
    created_at       = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            "id":           self.id,
            "session_id":   self.session_id,
            "message_id":   self.message_id,
            "rating":       self.rating,
            "comment":      self.comment,
            "auto_flagged": self.auto_flagged,
            "created_at":   self.created_at.isoformat() if self.created_at else None,
        }
