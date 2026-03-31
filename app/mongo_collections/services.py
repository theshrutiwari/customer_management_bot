from ..extensions import mongo_db
from bson import ObjectId


def get_services_collection():
    return mongo_db["services"]

def get_all_services(active_only=True):
    query = {"is_active": True} if active_only else {}
    services = get_services_collection().find(query)
    result = []
    for s in services:
        s["_id"] = str(s["_id"])
        result.append(s)
    return result

def get_service_by_id(service_id):
    try:
        service = get_services_collection().find_one({"_id": ObjectId(service_id)})
        if service:
            service["_id"] = str(service["_id"])
        return service
    except:
        return None
