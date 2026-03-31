from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from ..extensions import db
from ..sql_models.ticket import Ticket
from ..sql_models.session import ChatSession

tickets_bp = Blueprint("tickets", __name__)

@tickets_bp.route("/escalate", methods=["POST"])
def create_ticket():
    data = request.json
    s_token = data.get("session_token")
    name = data.get("name")
    email = data.get("email")
    phone = data.get("phone")
    
    if not s_token:
        return jsonify({"error": "No active session"}), 401
        
    session = ChatSession.query.filter_by(session_token=s_token).first()
    
    ref_num = f"TKT-{session.id[:8].upper()}"
    
    tkt = Ticket(
        session_id=session.id,
        ref_number=ref_num,
        customer_name=name,
        email=email,
         phone=phone,
         # In a real app we'd attach the transcript here
         transcript=[] 
    )
    db.session.add(tkt)
    db.session.commit()
    
    return jsonify({"success": True, "ref_number": ref_num})

@tickets_bp.route("/<ref_number>", methods=["GET"])
def get_ticket(ref_number):
    tkt = Ticket.query.filter_by(ref_number=ref_number).first()
    if not tkt:
        return jsonify({"error": "Not found"}), 404
    return jsonify(tkt.to_dict())
