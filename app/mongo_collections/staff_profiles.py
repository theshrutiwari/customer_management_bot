from ..extensions import mongo_db
from bson import ObjectId


def get_staff_collection():
    return mongo_db["staff_profiles"]

def get_all_staff():
    staff = get_staff_collection().find({})
    result = []
    for s in staff:
        s["_id"] = str(s["_id"])
        result.append(s)
    return result

def get_staff_by_id(staff_id):
    try:
        staff = get_staff_collection().find_one({"_id": ObjectId(staff_id)})
        if staff:
            staff["_id"] = str(staff["_id"])
        return staff
    except:
        return None
