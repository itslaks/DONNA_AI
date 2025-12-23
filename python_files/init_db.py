"""
init_db.py
Database initialization script.
Run this to create database tables and initial admin user.
"""

import sys
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s :: %(message)s"
)
logger = logging.getLogger(__name__)

from app import create_app
from python_files.config import Config
from python_files.database import db, init_db
from python_files.auth import create_user, User

def init_database():
    """Initialize database with tables and default admin user."""
    app = create_app(Config)
    
    with app.app_context():
        # Initialize database
        init_db(app)
        
        # Create default admin user if it doesn't exist
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            try:
                admin = create_user(
                    username='admin',
                    email='admin@donna.ai',
                    password='admin123',  # Change this in production!
                    role='admin',
                    full_name='System Administrator'
                )
                logger.info("✅ Default admin user created:")
                logger.info("   Username: admin")
                logger.info("   Password: admin123")
                logger.warning("   ⚠️  Please change the password after first login!")
            except Exception as e:
                logger.error(f"❌ Error creating admin user: {e}")
        else:
            logger.info("ℹ️  Admin user already exists")
        
        logger.info("✅ Database initialization complete!")

if __name__ == '__main__':
    init_database()

