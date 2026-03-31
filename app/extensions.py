from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from pymongo import MongoClient

db = SQLAlchemy()
jwt = JWTManager()
cors = CORS()

mongo_client: MongoClient = None
mongo_db = None

def init_mongo(app):
    global mongo_client, mongo_db
    mongo_client = MongoClient(app.config["MONGO_URI"])
    mongo_db = mongo_client[app.config["MONGO_DB_NAME"]]
    return mongo_db
