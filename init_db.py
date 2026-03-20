"""
Database Initialization Script
Run this once to create all tables and seed initial data
"""

from app import app, db
from models import Parameter, MessageDay, MessageProbability, Reference

def init_db():
    """Initialize database with tables"""
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✓ Database tables created successfully")
        
        # Add sample parameter data if doesn't exist
        param_exists = Parameter.query.first()
        if not param_exists:
            param = Parameter(scenario_id=1, age_restriction=18)
            db.session.add(param)
            print("✓ Added default parameters")
        
        # Add sample reference data
        ref_exists = Reference.query.first()
        if not ref_exists:
            for day in range(1, 11):
                ref = Reference(day=day, p_temporal=0.5 + (day * 0.02))
                db.session.add(ref)
            print("✓ Added reference probability data")
        
        db.session.commit()
        print("✓ Database initialized successfully!")

if __name__ == '__main__':
    init_db()
