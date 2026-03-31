from datetime import datetime, timedelta
from ..extensions import db
from ..sql_models.appointment import Appointment, SlotLock
from ..mongo_collections.services import get_service_by_id
from ..mongo_collections.settings import get_working_hours, get_blackout_dates
from .notification_service import send_booking_confirmation

# Business rules limits
MAX_ADVANCE_BOOKING_DAYS = 30
SLOT_LOCK_MINUTES = 5

def generate_slots(date_str, service_id):
    """
    Generate available time slots for a specific date and service.
    """
    try:
        target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return {"error": "Invalid date format. Use YYYY-MM-DD."}
        
    if target_date < datetime.utcnow().date() or target_date > datetime.utcnow().date() + timedelta(days=MAX_ADVANCE_BOOKING_DAYS):
        return {"error": f"Can only book between today and {MAX_ADVANCE_BOOKING_DAYS} days in advance."}

    # Check blackout dates
    blackouts = get_blackout_dates()
    if date_str in blackouts:
        return {"error": "This date is unavailable."}

    service = get_service_by_id(service_id)
    if not service or not service.get("is_active"):
        return {"error": "Service not found or inactive."}

    duration = service.get("duration_min", 30)
    
    # Get working hours for the day
    day_mapping = {0: "monday", 1: "tuesday", 2: "wednesday", 3: "thursday", 4: "friday", 5: "saturday", 6: "sunday"}
    day_name = day_mapping[target_date.weekday()]
    
    hours = get_working_hours()
    day_hours = hours.get(day_name)
    if not day_hours or day_hours.get("closed"):
        return {"error": "Salon is closed on this day."}

    open_time = datetime.strptime(day_hours["open"], "%H:%M").time()
    close_time = datetime.strptime(day_hours["close"], "%H:%M").time()

    # Generate all possible slots
    current_dt = datetime.combine(target_date, open_time)
    end_dt = datetime.combine(target_date, close_time)
    
    # Avoid booking past slots today
    if target_date == datetime.utcnow().date():
        now = datetime.utcnow()
        if current_dt < now:
             # Round to next 30 min interval roughly
             current_dt = now + timedelta(minutes=(30 - now.minute % 30))

    slots = []
    while current_dt + timedelta(minutes=duration) <= end_dt:
        slots.append(current_dt)
        # Advance by 30 minute blocks generally
        current_dt += timedelta(minutes=30)
        
    # Check SQL DB for booked or locked slots
    booked = Appointment.query.filter(
        db.cast(Appointment.slot_dt, db.Date) == target_date,
        Appointment.status.in_(["booked"])
    ).all()
    
    locked = SlotLock.query.filter(
        db.cast(SlotLock.slot_dt, db.Date) == target_date,
        SlotLock.locked_until > datetime.utcnow()
    ).all()
    
    unavailable_times = set([b.slot_dt for b in booked] + [l.slot_dt for l in locked])
    
    available_slots = [
        s.strftime("%H:%M") for s in slots if s not in unavailable_times
    ]
    
    return {"available_slots": available_slots}

def lock_slot(service_id, slot_dt_str, session_id):
    """
    Lock a slot temporarily during the booking flow.
    """
    try:
        slot_dt = datetime.strptime(slot_dt_str, "%Y-%m-%dT%H:%M:%S")
    except ValueError:
        return {"error": "Invalid datetime format."}
        
    # Check if already booked or locked
    booked = Appointment.query.filter_by(slot_dt=slot_dt, status="booked").first()
    if booked:
        return {"error": "Slot already booked."}
        
    locked = SlotLock.query.filter(
        SlotLock.slot_dt == slot_dt,
        SlotLock.locked_until > datetime.utcnow()
    ).first()
    
    if locked and locked.session_id != session_id:
        return {"error": "Slot is currently locked by another user."}
        
    # Create or update lock
    if locked:
        locked.locked_until = datetime.utcnow() + timedelta(minutes=SLOT_LOCK_MINUTES)
    else:
        new_lock = SlotLock(
            service_id=service_id,
            slot_dt=slot_dt,
            locked_until=datetime.utcnow() + timedelta(minutes=SLOT_LOCK_MINUTES),
            session_id=session_id
        )
        db.session.add(new_lock)
        
    db.session.commit()
    return {"success": True, "locked_until": (datetime.utcnow() + timedelta(minutes=SLOT_LOCK_MINUTES)).isoformat()}

def confirm_booking(service_id, slot_dt_str, name, email, phone, session_id):
    """
    Finalize booking and release lock.
    """
    try:
        slot_dt = datetime.strptime(slot_dt_str, "%Y-%m-%dT%H:%M:%S")
    except ValueError:
        return {"error": "Invalid datetime format."}
        
    # Verify lock exists for this session (optional, but good practice)
    # Re-check availability just in case
    booked = Appointment.query.filter_by(slot_dt=slot_dt, status="booked").first()
    if booked:
         return {"error": "Slot is no longer available."}
         
    service = get_service_by_id(service_id)
    if not service:
         return {"error": "Service not found."}

    appt = Appointment(
        service_id=service_id,
        slot_dt=slot_dt,
        total_price=service.get("price", 0.0),
        guest_name=name,
        guest_email=email,
        guest_phone=phone
    )
    
    db.session.add(appt)
    
    # Release any lock for this slot
    SlotLock.query.filter_by(slot_dt=slot_dt).delete()
    
    db.session.commit()
    
    # Trigger notification
    send_booking_confirmation(appt.to_dict(), email, phone)
    
    return {"success": True, "appointment": appt.to_dict()}
