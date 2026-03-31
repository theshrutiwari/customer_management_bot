from datetime import datetime
from ..extensions import db


class Customer(db.Model):
    __tablename__ = "customers"

    id         = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name       = db.Column(db.String(100), nullable=True)
    email      = db.Column(db.String(120), unique=True, nullable=True)
    phone      = db.Column(db.String(20), unique=True, nullable=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    visit_count = db.Column(db.Integer, default=0)

    appointments = db.relationship("Appointment", backref="customer", lazy=True)

    def to_dict(self):
        return {
            "id":          self.id,
            "name":        self.name,
            "email":       self.email,
            "phone":       self.phone,
            "created_at":  self.created_at.isoformat(),
            "visit_count": self.visit_count,
        }
