"""
Database Connection Test Script
Run this to verify your database connection is working correctly
"""
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from utils.database import test_db_connection, get_db_info, DatabaseSession
from config import settings
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    """Run database connection tests"""
    print("=" * 60)
    print("NutriPlot AI - Database Connection Test")
    print("=" * 60)
    print()
    
    # Check database URL configuration
    print(f"📍 Database URL: {settings.DATABASE_URL[:30]}..." if len(settings.DATABASE_URL) > 30 else settings.DATABASE_URL)
    print()
    
    # Test basic connection
    print("Testing database connection...")
    connection_ok = test_db_connection()
    print()
    
    if not connection_ok:
        print("❌ Database connection failed!")
        print()
        print("Troubleshooting steps:")
        print("1. Verify DATABASE_URL in .env file")
        print("2. Ensure PostgreSQL is running")
        print("3. Check database credentials")
        print("4. Verify network connectivity")
        print("5. Check if database exists")
        sys.exit(1)
    
    # Get detailed database info
    print("Fetching database information...")
    db_info = get_db_info()
    print()
    
    print("Database Information:")
    print("-" * 60)
    for key, value in db_info.items():
        print(f"  {key:20s}: {value}")
    print("-" * 60)
    print()
    
    # Test session creation
    print("Testing database session creation...")
    try:
        with DatabaseSession() as db:
            # Try a simple query
            result = db.execute("SELECT current_timestamp;")
            timestamp = result.fetchone()[0]
            print(f"✅ Session created successfully")
            print(f"   Server time: {timestamp}")
    except Exception as e:
        print(f"❌ Session creation failed: {e}")
        sys.exit(1)
    
    print()
    print("=" * 60)
    print("✅ All database tests passed!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Run the API server: python main.py")
    print("2. Check health endpoint: http://localhost:8000/api/v1/health")
    print("3. View API docs: http://localhost:8000/docs")
    print()


if __name__ == "__main__":
    main()
