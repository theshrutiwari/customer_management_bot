from ..extensions import mongo_db
from bson import ObjectId
from datetime import datetime


def get_faqs_collection():
    return mongo_db["faqs"]

def get_published_faqs():
    faqs = get_faqs_collection().find({"published": True})
    result = []
    for f in faqs:
        f["_id"] = str(f["_id"])
        result.append(f)
    return result

def get_all_faqs():
    faqs = get_faqs_collection().find({})
    result = []
    for f in faqs:
        f["_id"] = str(f["_id"])
        result.append(f)
    return result

def create_faq(data):
    data["created_at"] = datetime.utcnow()
    get_faqs_collection().insert_one(data)

def update_faq(faq_id, data):
    try:
        get_faqs_collection().update_one({"_id": ObjectId(faq_id)}, {"$set": data})
    except:
        pass

def delete_faq(faq_id):
    try:
        get_faqs_collection().delete_one({"_id": ObjectId(faq_id)})
    except:
        pass
