from flask import Blueprint, request, jsonify
from ..services.booking_service import generate_slots, lock_slot, confirm_booking
from ..sql_models.appointment import Appointment
from ..sql_models.session import ChatSession

appointments_bp = Blueprint("appointments", __name__)

@appointments_bp.route("/slots", methods=["GET"])
def get_slots():
    date_str = request.args.get("date")
    service_id = request.args.get("service_id")
    
    if not date_str or not service_id:
        return jsonify({"error": "Missing parameters"}), 400
        
    res = generate_slots(date_str, service_id)
    if "error" in res:
        return jsonify(res), 400
    
    return jsonify(res)

@appointments_bp.route("/lock", methods=["POST"])
def lock():
    data = request.json
    service_id = data.get("service_id")
    slot_dt_str = data.get("slot_dt")
    s_token = data.get("session_token")
    
    if not s_token:
         return jsonify({"error": "No active session"}), 401
         
    session = ChatSession.query.filter_by(session_token=s_token).first()
    
    res = lock_slot(service_id, slot_dt_str, session.id)
    if "error" in res:
         return jsonify(res), 409
    return jsonify(res)

@appointments_bp.route("/book", methods=["POST"])
def book():
    data = request.json
    res = confirm_booking(
        data.get("service_id"),
        data.get("slot_dt"),
        data.get("name"),
        data.get("email"),
        data.get("phone"),
        data.get("session_id", "guest")
    )
    
    if "error" in res:
        return jsonify(res), 400
    return jsonify(res)

@appointments_bp.route("/check", methods=["GET"])
def check():
    ref = request.args.get("ref_code")
    if not ref:
        return jsonify({"error": "ref_code required"}), 400
    appt = Appointment.query.filter_by(ref_code=ref).first()
    if not appt:
        return jsonify({"error": "Not found"}), 404
        
    # Get service name from mongo
    from ..mongo_collections.services import get_service_by_id
    svc = get_service_by_id(appt.service_id)
    
    data = appt.to_dict()
    data["service_name"] = svc.get("name") if svc else "Unknown Service"
    
    return jsonify(data)
