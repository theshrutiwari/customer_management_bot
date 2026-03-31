import uuid
from datetime import datetime
from ..extensions import db


def gen_uuid():
    return str(uuid.uuid4())


class Appointment(db.Model):
    __tablename__ = "appointments"

    id          = db.Column(db.Integer, primary_key=True, autoincrement=True)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id"), nullable=True)
    service_id  = db.Column(db.String(50), nullable=False)   # Reference to MongoDB service ID
    staff_id    = db.Column(db.String(50), nullable=True)    # Reference to MongoDB staff ID (optional)
    slot_dt     = db.Column(db.DateTime, nullable=False)
    status      = db.Column(db.String(20), default="booked") # 'booked', 'completed', 'cancelled'
    ref_code    = db.Column(db.String(20), unique=True, nullable=False, default=lambda: gen_uuid()[:8].upper())
    total_price = db.Column(db.Float, nullable=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Store snapshot of customer details if they don't have an account
    guest_name  = db.Column(db.String(100), nullable=True)
    guest_email = db.Column(db.String(120), nullable=True)
    guest_phone = db.Column(db.String(20), nullable=True)

    def to_dict(self):
        return {
            "id":          self.id,
            "customer_id": self.customer_id,
            "service_id":  self.service_id,
            "staff_id":    self.staff_id,
            "slot_dt":     self.slot_dt.isoformat(),
            "status":      self.status,
            "ref_code":    self.ref_code,
            "total_price": self.total_price,
            "created_at":  self.created_at.isoformat(),
            "guest_name":  self.guest_name,
            "guest_email": self.guest_email,
            "guest_phone": self.guest_phone,
        }


class SlotLock(db.Model):
    __tablename__ = "slot_locks"

    id           = db.Column(db.Integer, primary_key=True, autoincrement=True)
    service_id   = db.Column(db.String(50), nullable=False)
    staff_id     = db.Column(db.String(50), nullable=True)
    slot_dt      = db.Column(db.DateTime, nullable=False)
    locked_until = db.Column(db.DateTime, nullable=False)
    session_id   = db.Column(db.String(36), nullable=False) # Who locked it

    def is_locked(self):
        return self.locked_until > datetime.utcnow()
