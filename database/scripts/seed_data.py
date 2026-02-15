"""
Database Seed Script
Inserts sample data for testing and development
"""
import sys
from pathlib import Path
import uuid
from datetime import datetime, timedelta
import random

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import DatabaseConfig
import psycopg2


def create_sample_fields(conn, user_id):
    """Create sample fields with different sizes"""
    print("\nCreating sample fields...")
    
    fields = [
        {
            'name': 'North Field',
            'boundary': 'POLYGON((74.0 40.0, 74.01 40.0, 74.01 40.01, 74.0 40.01, 74.0 40.0))',
            'crop_type': 'Corn',
            'soil_type': 'Loamy'
        },
        {
            'name': 'South Field',
            'boundary': 'POLYGON((74.0 39.99, 74.01 39.99, 74.01 40.0, 74.0 40.0, 74.0 39.99))',
            'crop_type': 'Wheat',
            'soil_type': 'Clay'
        },
        {
            'name': 'East Field',
            'boundary': 'POLYGON((74.01 40.0, 74.02 40.0, 74.02 40.01, 74.01 40.01, 74.01 40.0))',
            'crop_type': 'Soybeans',
            'soil_type': 'Sandy'
        }
    ]
    
    field_ids = []
    
    try:
        with conn.cursor() as cur:
            for field in fields:
                # Calculate areas
                boundary_geom = f"ST_GeomFromText('{field['boundary']}', 4326)"
                area_sqm_query = f"SELECT ST_Area({boundary_geom}::geography)"
                cur.execute(area_sqm_query)
                area_sqm = cur.fetchone()[0]
                
                area_acres = area_sqm / 4046.86
                area_hectares = area_sqm / 10000.0
                
                # Insert field
                field_id = str(uuid.uuid4())
                cur.execute("""
                    INSERT INTO fields 
                    (id, user_id, name, boundary, area_acres, area_hectares, crop_type, soil_type)
                    VALUES (%s, %s, %s, ST_GeomFromText(%s, 4326), %s, %s, %s, %s)
                """, (
                    field_id,
                    user_id,
                    field['name'],
                    field['boundary'],
                    area_acres,
                    area_hectares,
                    field['crop_type'],
                    field['soil_type']
                ))
                
                field_ids.append(field_id)
                print(f"  ✓ Created field: {field['name']} ({area_acres:.2f} acres)")
        
        conn.commit()
        return field_ids
    except Exception as e:
        print(f"  ✗ Error creating fields: {e}")
        conn.rollback()
        return []


def create_sample_scans(conn, user_id, field_ids):
    """Create sample scans for each field"""
    print("\nCreating sample scans...")
    
    deficiency_types = ['healthy', 'nitrogen', 'phosphorus', 'potassium']
    severity_levels = ['low', 'medium', 'high']
    
    scan_count = 0
    
    try:
        with conn.cursor() as cur:
            for field_id in field_ids:
                # Create 10-15 scans per field
                num_scans = random.randint(10, 15)
                
                for i in range(num_scans):
                    # Random location within field bounds
                    lat = 40.0 + random.uniform(-0.005, 0.005)
                    lon = 74.0 + random.uniform(0, 0.015)
                    
                    # Random deficiency
                    deficiency = random.choice(deficiency_types)
                    confidence = random.uniform(0.7, 0.99)
                    severity = random.choice(severity_levels) if deficiency != 'healthy' else None
                    
                    # Random date in last 30 days
                    days_ago = random.randint(0, 30)
                    scan_date = datetime.now() - timedelta(days=days_ago)
                    
                    scan_id = str(uuid.uuid4())
                    
                    cur.execute("""
                        INSERT INTO scans 
                        (id, field_id, user_id, image_url, location, 
                         deficiency_detected, confidence_score, severity, 
                         model_version, processing_time_ms, created_at)
                        VALUES 
                        (%s, %s, %s, %s, ST_GeomFromText(%s, 4326),
                         %s, %s, %s, %s, %s, %s)
                    """, (
                        scan_id,
                        field_id,
                        user_id,
                        f'storage/leaf-scans/{user_id}/{field_id}/{scan_id}.jpg',
                        f'POINT({lon} {lat})',
                        deficiency,
                        confidence,
                        severity,
                        'v1.0.0',
                        random.randint(100, 500),
                        scan_date
                    ))
                    
                    scan_count += 1
        
        conn.commit()
        print(f"  ✓ Created {scan_count} sample scans")
        return True
    except Exception as e:
        print(f"  ✗ Error creating scans: {e}")
        conn.rollback()
        return False


def main():
    """Seed database with sample data"""
    print("=" * 60)
    print("NutriPlot AI - Database Seed Script")
    print("=" * 60)
    
    # You'll need to replace this with an actual user ID from auth.users
    print("\nNote: You need to provide a valid user_id from auth.users table")
    print("Please create a user through Supabase Auth first, then update this script")
    user_id = input("\nEnter user_id (UUID) or press Enter to use test UUID: ").strip()
    
    if not user_id:
        user_id = str(uuid.uuid4())
        print(f"Using test UUID: {user_id}")
        print("WARNING: This won't work with real auth unless you update auth.users")
    
    # Connect to database
    print("\nConnecting to database...")
    try:
        DatabaseConfig.validate_config()
        conn = psycopg2.connect(
            host=DatabaseConfig.SUPABASE_DB_HOST,
            port=DatabaseConfig.SUPABASE_DB_PORT,
            database=DatabaseConfig.SUPABASE_DB_NAME,
            user=DatabaseConfig.SUPABASE_DB_USER,
            password=DatabaseConfig.SUPABASE_DB_PASSWORD,
            sslmode='require'
        )
        print("✓ Connected successfully")
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        sys.exit(1)
    
    # Create sample data
    field_ids = create_sample_fields(conn, user_id)
    
    if field_ids:
        create_sample_scans(conn, user_id, field_ids)
    
    conn.close()
    
    print("\n" + "=" * 60)
    print("✓ Database seeding completed!")
    print("=" * 60)


if __name__ == '__main__':
    main()
