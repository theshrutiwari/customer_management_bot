import os
import sys
from datetime import datetime

# Add root dir to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from bson import ObjectId

def seed_mongo_db():
    app = create_app()
    from app.extensions import mongo_db
    with app.app_context():
        print("Clearing existing MongoDB collections...")
        mongo_db["services"].drop()
        mongo_db["products"].drop()
        mongo_db["staff_profiles"].drop()
        mongo_db["faqs"].drop()
        mongo_db["settings"].drop()

        print("Seeding Services...")
        services = [
            {"name": "Women's Haircut", "category": "Hair", "description": "Includes wash, cut, and blow-dry.", "duration_min": 60, "price": 80.0, "is_active": True},
            {"name": "Men's Haircut", "category": "Hair", "description": "Scissor or clipper cut.", "duration_min": 30, "price": 40.0, "is_active": True},
            {"name": "Full Color", "category": "Hair", "description": "Single process all-over color.", "duration_min": 120, "price": 120.0, "is_active": True},
            {"name": "Keratin Treatment", "category": "Treatment", "description": "Smoothing hair treatment.", "duration_min": 150, "price": 250.0, "is_active": True},
            {"name": "Classic Facial", "category": "Face", "description": "Deep cleansing and hydration.", "duration_min": 60, "price": 95.0, "is_active": True},
            {"name": "Gel Manicure", "category": "Nails", "description": "Long lasting gel polish.", "duration_min": 45, "price": 50.0, "is_active": True}
        ]
        service_ids = mongo_db["services"].insert_many(services).inserted_ids

        print("Seeding Products...")
        products = [
            {"name": "Glam Hydrating Shampoo", "category": "Haircare", "price": 25.0, "stock": 50},
            {"name": "Glam Reconstructing Mask", "category": "Treatment", "price": 45.0, "stock": 20},
            {"name": "Nourishing Face Serum", "category": "Skincare", "price": 60.0, "stock": 15}
        ]
        mongo_db["products"].insert_many(products)

        print("Seeding FAQs...")
        faqs = [
            {"question": "What are your opening hours?", "answer": "We are open Tuesday to Sunday from 10:00 AM to 7:00 PM. We are closed on Mondays.", "category": "General", "keywords": ["hours", "open", "time"], "published": True, "created_at": datetime.utcnow()},
            {"question": "Do you accept walk-ins?", "answer": "Yes, we accept walk-ins, but we highly recommend booking an appointment to guarantee your spot.", "category": "Appointments", "keywords": ["walk-in", "booking"], "published": True, "created_at": datetime.utcnow()},
            {"question": "What is your cancellation policy?", "answer": "We require 24 hours notice for cancellations. Late cancellations may incur a 50% fee.", "category": "Policies", "keywords": ["cancel", "fee"], "published": True, "created_at": datetime.utcnow()},
            {"question": "Is parking available?", "answer": "Yes, there is free parking available behind the salon.", "category": "General", "keywords": ["parking", "car"], "published": True, "created_at": datetime.utcnow()}
        ]
        mongo_db["faqs"].insert_many(faqs)

        print("Seeding Settings...")
        settings = {
            "type": "general",
            "salon_name": "GlamStudio",
            "working_hours": {
                "monday": {"closed": True},
                "tuesday": {"open": "10:00", "close": "19:00", "closed": False},
                "wednesday": {"open": "10:00", "close": "19:00", "closed": False},
                "thursday": {"open": "10:00", "close": "19:00", "closed": False},
                "friday": {"open": "10:00", "close": "20:00", "closed": False},
                "saturday": {"open": "09:00", "close": "18:00", "closed": False},
                "sunday": {"open": "10:00", "close": "16:00", "closed": False}
            },
            "blackout_dates": ["2026-12-25", "2026-01-01"] # Formatting YYYY-MM-DD
        }
        mongo_db["settings"].insert_one(settings)

        print("MongoDB Seed complete!")

if __name__ == "__main__":
    seed_mongo_db()
