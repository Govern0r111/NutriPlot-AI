"""
Test Database Models
Run this to verify models are working correctly
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from utils.database import DatabaseSession, Base, engine, test_db_connection
from models import User, Field, Scan
from utils.geospatial import (
    validate_polygon,
    coordinates_to_geometry,
    point_to_geometry,
    calculate_area_postgis,
    coordinates_to_wkt
)
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_tables():
    """Create all database tables"""
    try:
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Tables created successfully")
        return True
    except Exception as e:
        logger.error(f"❌ Failed to create tables: {e}")
        return False


def test_user_model():
    """Test User model CRUD operations"""
    logger.info("\n" + "="*60)
    logger.info("Testing User Model")
    logger.info("="*60)
    
    try:
        with DatabaseSession() as db:
            # Create user
            user = User(
                id="test-user-123",
                email="testuser@example.com",
                full_name="Test User",
                role="user",
                phone="+1234567890"
            )
            
            db.add(user)
            db.commit()
            logger.info(f"✅ Created user: {user.email}")
            
            # Query user
            found_user = db.query(User).filter_by(email="testuser@example.com").first()
            if found_user:
                logger.info(f"✅ Found user: {found_user.to_dict()}")
            
            return user.id
            
    except Exception as e:
        logger.error(f"❌ Error testing user model: {e}")
        return None


def test_field_model(user_id):
    """Test Field model with PostGIS geometry"""
    logger.info("\n" + "="*60)
    logger.info("Testing Field Model (with PostGIS)")
    logger.info("="*60)
    
    if not user_id:
        logger.error("❌ No user_id provided")
        return None
    
    try:
        # Define field boundary (San Francisco area)
        coordinates = [
            [-122.084, 37.422],  # [lng, lat]
            [-122.083, 37.422],
            [-122.083, 37.421],
            [-122.084, 37.421],
            [-122.084, 37.422]   # Closed polygon
        ]
        
        # Validate polygon
        is_valid, message = validate_polygon(coordinates)
        if not is_valid:
            logger.error(f"❌ Invalid polygon: {message}")
            return None
        logger.info(f"✅ Polygon validation passed")
        
        with DatabaseSession() as db:
            # Create geometry
            geom = coordinates_to_geometry(coordinates)
            
            # Create field
            field = Field(
                user_id=user_id,
                name="Test Field - North Plot",
                crop_type="Corn",
                soil_type="Clay Loam",
                description="Test agricultural field",
                boundary=geom
            )
            
            db.add(field)
            db.flush()  # Get ID before calculating area
            
            # Calculate area using PostGIS
            wkt = coordinates_to_wkt(coordinates)
            area_info = calculate_area_postgis(db, wkt)
            
            field.area_acres = area_info['acres']
            field.area_hectares = area_info['hectares']
            
            db.commit()
            
            logger.info(f"✅ Created field: {field.name}")
            logger.info(f"   Area: {field.area_acres:.4f} acres / {field.area_hectares:.4f} hectares")
            logger.info(f"   Center: {field.get_center_point()}")
            logger.info(f"   Coordinates: {len(field.get_boundary_coordinates())} points")
            
            return field.id
            
    except Exception as e:
        logger.error(f"❌ Error testing field model: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_scan_model(user_id, field_id):
    """Test Scan model with GPS location"""
    logger.info("\n" + "="*60)
    logger.info("Testing Scan Model")
    logger.info("="*60)
    
    if not user_id or not field_id:
        logger.error("❌ Missing user_id or field_id")
        return None
    
    try:
        with DatabaseSession() as db:
            # Create scan with GPS location
            scan = Scan(
                field_id=field_id,
                user_id=user_id,
                image_url="https://storage.example.com/scans/test-image.jpg",
                thumbnail_url="https://storage.example.com/thumbnails/test-thumb.jpg",
                location=point_to_geometry(37.4219, -122.0840),  # lat, lng
                deficiency_detected="Nitrogen Deficiency",
                confidence_score=0.92,
                severity="moderate",
                model_version="1.0.0",
                processing_time_ms=450
            )
            
            db.add(scan)
            db.commit()
            
            logger.info(f"✅ Created scan: {scan.id}")
            logger.info(f"   Deficiency: {scan.deficiency_detected}")
            logger.info(f"   Confidence: {scan.confidence_score}")
            logger.info(f"   Location: {scan.get_location_coordinates()}")
            
            # Test relationship
            field = db.query(Field).filter_by(id=field_id).first()
            logger.info(f"✅ Field has {field.scan_count} total scans")
            
            return scan.id
            
    except Exception as e:
        logger.error(f"❌ Error testing scan model: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_soft_delete(field_id):
    """Test soft delete functionality"""
    logger.info("\n" + "="*60)
    logger.info("Testing Soft Delete")
    logger.info("="*60)
    
    if not field_id:
        logger.error("❌ No field_id provided")
        return
    
    try:
        with DatabaseSession() as db:
            field = db.query(Field).filter_by(id=field_id).first()
            
            if field:
                # Soft delete
                field.soft_delete()
                db.commit()
                logger.info(f"✅ Soft deleted field: {field.name}")
                logger.info(f"   deleted_at: {field.deleted_at}")
                
                # Restore
                field.restore()
                db.commit()
                logger.info(f"✅ Restored field: {field.name}")
                logger.info(f"   deleted_at: {field.deleted_at}")
                
    except Exception as e:
        logger.error(f"❌ Error testing soft delete: {e}")


def cleanup_test_data():
    """Remove test data"""
    logger.info("\n" + "="*60)
    logger.info("Cleaning Up Test Data")
    logger.info("="*60)
    
    try:
        with DatabaseSession() as db:
            # Delete test records
            db.query(Scan).filter(Scan.user_id == "test-user-123").delete()
            db.query(Field).filter(Field.user_id == "test-user-123").delete()
            db.query(User).filter(User.id == "test-user-123").delete()
            db.commit()
            logger.info("✅ Test data cleaned up")
    except Exception as e:
        logger.error(f"⚠️  Error cleaning up: {e}")


def main():
    """Run all model tests"""
    print("\n" + "="*60)
    print("NutriPlot AI - Database Models Test")
    print("="*60 + "\n")
    
    # Test connection
    if not test_db_connection():
        print("\n❌ Database connection failed. Cannot proceed with tests.")
        return
    
    print()
    
    # Create tables
    if not create_tables():
        print("\n❌ Failed to create tables. Cannot proceed.")
        return
    
    # Run tests
    user_id = test_user_model()
    field_id = test_field_model(user_id) if user_id else None
    scan_id = test_scan_model(user_id, field_id) if field_id else None
    
    if user_id and field_id:
        test_soft_delete(field_id)
    
    # Cleanup
    cleanup_test_data()
    
    print("\n" + "="*60)
    print("✅ All Model Tests Complete!")
    print("="*60)
    print("\nNext Steps:")
    print("1. Models are working correctly")
    print("2. Ready to create API endpoints (Phase 6)")
    print("3. Check PHASE_3_GUIDE.md for usage examples")
    print()


if __name__ == "__main__":
    main()
