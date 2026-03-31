from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from ..extensions import db
from ..sql_models.session import ChatSession, ChatMessage
from ..sql_models.appointment import Appointment
from ..sql_models.ticket import Ticket
from sqlalchemy import func

analytics_bp = Blueprint("analytics", __name__)

@analytics_bp.route("/kpis", methods=["GET"])
@jwt_required()
def get_kpis():
    total_sessions = ChatSession.query.count()
    total_messages = ChatMessage.query.count()
    
    # Intent distribution
    intent_counts = db.session.query(
        ChatMessage.intent, func.count(ChatMessage.id)
    ).filter(ChatMessage.intent.isnot(None), ChatMessage.role == 'user').group_by(ChatMessage.intent).all()
    
    # Bookings
    total_bookings = Appointment.query.count()
    
    # Tickets
    open_tickets = Ticket.query.filter_by(status="open").count()
    
    return jsonify({
        "total_sessions": total_sessions,
        "total_messages": total_messages,
        "intents": dict(intent_counts),
        "total_bookings": total_bookings,
        "open_tickets": open_tickets
    })
