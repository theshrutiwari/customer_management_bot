import os
import sys
from datetime import datetime

# Add root dir to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.extensions import db
from app.sql_models.user import AdminUser
from app.sql_models.customer import Customer

def seed_sql_db():
    app = create_app()
    with app.app_context():
        # Clean existing
        db.drop_all()
        db.create_all()

        # Add default admin
        print("Creating default admin user...")
        admin = AdminUser(email="admin@glambot.com", role="admin")
        admin.set_password("admin123")
        db.session.add(admin)

        # Add a test customer
        cust = Customer(name="Jane Doe", email="jane@example.com", phone="555-0100")
        db.session.add(cust)

        db.session.commit()
        print("SQL Seed complete!")

if __name__ == "__main__":
    seed_sql_db()
