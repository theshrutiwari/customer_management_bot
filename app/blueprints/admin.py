from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from bson import ObjectId
from ..extensions import db, mongo_db
from ..mongo_collections.faqs import create_faq, update_faq, delete_faq

admin_bp = Blueprint("admin", __name__)

@admin_bp.route("/faqs", methods=["GET"])
@jwt_required()
def list_all_faqs():
    faqs = list(mongo_db["faqs"].find({}))
    for f in faqs:
        f["_id"] = str(f["_id"])
    return jsonify(faqs)

@admin_bp.route("/faqs", methods=["POST"])
@jwt_required()
def add_faq():
    data = request.json
    create_faq(data)
    return jsonify({"success": True}), 201

@admin_bp.route("/faqs/<faq_id>", methods=["PUT"])
@jwt_required()
def edit_faq(faq_id):
    data = request.json
    update_faq(faq_id, data)
    return jsonify({"success": True})

@admin_bp.route("/faqs/<faq_id>", methods=["DELETE"])
@jwt_required()
def rm_faq(faq_id):
    delete_faq(faq_id)
    return jsonify({"success": True})

@admin_bp.route("/tickets", methods=["GET"])
@jwt_required()
def get_tickets():
    from ..sql_models.ticket import Ticket
    tkts = Ticket.query.all()
    return jsonify([t.to_dict() for t in tkts])

@admin_bp.route("/tickets/<id>/notes", methods=["PATCH"])
@jwt_required()
def update_ticket_notes(id):
    from ..sql_models.ticket import Ticket
    tkt = Ticket.query.get(id)
    tkt.agent_notes = request.json.get("notes")
    db.session.commit()
    return jsonify({"success": True})

@admin_bp.route("/tickets/<id>/status", methods=["PATCH"])
@jwt_required()
def update_ticket_status(id):
    from ..sql_models.ticket import Ticket
    tkt = Ticket.query.get(id)
    tkt.status = request.json.get("status")
    db.session.commit()
    return jsonify({"success": True})

@admin_bp.route("/appointments", methods=["GET"])
@jwt_required()
def get_all_appointments():
    from ..sql_models.appointment import Appointment
    appts = Appointment.query.order_by(Appointment.slot_dt.desc()).all()
    return jsonify([a.to_dict() for a in appts])
