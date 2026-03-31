import uuid
from flask import Blueprint, request, jsonify, current_app
from datetime import datetime
from ..extensions import db
from ..sql_models.session import ChatSession, ChatMessage
from ..services.ai_service import AIService
from ..services.masking_service import mask_pii

chat_bp = Blueprint("chat", __name__)

@chat_bp.route("/start", methods=["POST"])
def start_session():
    # US-01: Anonymous session
    token = str(uuid.uuid4())
    session = ChatSession(session_token=token)
    db.session.add(session)
    db.session.commit()
    
    greeting = {
        "id": "welcome_1",
        "role": "bot",
        "content": "Hi! I'm GlamBot, your virtual salon assistant. How can I pamper you today?",
        "timestamp": datetime.utcnow().isoformat(),
        "suggested_actions": ["💆‍♀️ Browse Services", "📅 Book Appointment", "ℹ️ FAQs"]
    }
    
    return jsonify({
        "session_token": session.session_token,
        "session_id": session.id,
        "message": greeting
    }), 201

@chat_bp.route("/message", methods=["POST"])
def send_message():
    data = request.json
    s_token = data.get("session_token")
    content = data.get("content")
    
    if not s_token or not content:
        return jsonify({"error": "Missing session_token or content"}), 400
        
    session = ChatSession.query.filter_by(session_token=s_token, is_active=True).first()
    
    if not session:
         return jsonify({"error": "Invalid or expired session. Please start a new chat."}), 404
         
    # Update last active
    session.touch()
    
    start_time = datetime.utcnow()
    
    # Save user message
    user_msg = ChatMessage(
        session_id=session.id,
        role="user",
        content=content,
        masked_content=mask_pii(content)
    )
    db.session.add(user_msg)
    
    # AI Processing
    ai = AIService(current_app.config["GEMINI_API_KEY"])
    
    # Simple history retrieval
    history = ChatMessage.query.filter_by(session_id=session.id).order_by(ChatMessage.timestamp.asc()).all()
    history_dicts = [{"role": h.role, "content": h.content} for h in history]
    
    intent, confidence = ai.classify_intent(content, history_dicts)
    
    response_text, context_data = ai.generate_response(content, intent, history_dicts, session.id)
    
    end_time = datetime.utcnow()
    latency_ms = int((end_time - start_time).total_seconds() * 1000)
    
    bot_msg = ChatMessage(
        session_id=session.id,
        role="bot",
        content=response_text,
        intent=intent,
        confidence=confidence,
        latency_ms=latency_ms
    )
    db.session.add(bot_msg)
    db.session.commit()
    
    return jsonify({
        "message": bot_msg.to_dict(),
        "context_data": context_data, # Data for UI rendering (e.g. FAQ list, products)
    })
    
@chat_bp.route("/history/<session_token>", methods=["GET"])
def get_history(session_token):
    session = ChatSession.query.filter_by(session_token=session_token).first()
    if not session:
        return jsonify([]), 404
        
    messages = ChatMessage.query.filter_by(session_id=session.id).order_by(ChatMessage.timestamp.asc()).all()
    return jsonify([m.to_dict() for m in messages])
