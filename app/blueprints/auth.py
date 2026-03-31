import json
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from ..extensions import db
from ..sql_models.user import AdminUser

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")
    
    user = AdminUser.query.filter_by(email=email).first()
    
    if user and user.check_password(password):
        access_token = create_access_token(identity={"id": user.id, "role": user.role, "email": user.email})
        return jsonify(access_token=access_token, user={"email": user.email, "role": user.role}), 200
        
    return jsonify({"error": "Bad username or password"}), 401
