from flask import Blueprint, jsonify
from ..mongo_collections.services import get_all_services, get_service_by_id
from ..mongo_collections.products import get_all_products
from ..mongo_collections.faqs import get_published_faqs
from ..mongo_collections.staff_profiles import get_all_staff

services_bp = Blueprint("services", __name__)

@services_bp.route("/services", methods=["GET"])
def list_services():
    data = get_all_services(active_only=True)
    return jsonify({"services": data})

@services_bp.route("/services/<service_id>", methods=["GET"])
def get_service(service_id):
    svc = get_service_by_id(service_id)
    if not svc:
         return jsonify({"error": "Not found"}), 404
    return jsonify(svc)

@services_bp.route("/products", methods=["GET"])
def list_products():
    data = get_all_products()
    return jsonify({"products": data})

@services_bp.route("/faqs", methods=["GET"])
def list_faqs():
    data = get_published_faqs()
    return jsonify({"faqs": data})

@services_bp.route("/staff", methods=["GET"])
def list_staff():
    data = get_all_staff()
    return jsonify({"staff": data})
