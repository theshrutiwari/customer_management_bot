from ..extensions import mongo_db


def get_settings_collection():
    return mongo_db["settings"]

def get_salon_settings():
    settings = get_settings_collection().find_one({"type": "general"})
    if settings:
        settings["_id"] = str(settings["_id"])
    return settings

def get_working_hours():
    settings = get_salon_settings()
    if settings and "working_hours" in settings:
        return settings["working_hours"]
    return {}

def get_blackout_dates():
    settings = get_salon_settings()
    if settings and "blackout_dates" in settings:
        return settings["blackout_dates"]
    return []
