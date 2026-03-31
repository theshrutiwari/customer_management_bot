from ..extensions import mongo_db
from bson import ObjectId


def get_products_collection():
    return mongo_db["products"]

def get_all_products():
    products = get_products_collection().find({})
    result = []
    for p in products:
        p["_id"] = str(p["_id"])
        result.append(p)
    return result

def search_products(query_str):
    # Basic regex search
    products = get_products_collection().find({"name": {"$regex": query_str, "$options": "i"}})
    result = []
    for p in products:
        p["_id"] = str(p["_id"])
        result.append(p)
    return result
