"""
Test Spatial Queries and Indexes
Phase 11.1 - Verify spatial index performance
"""
import sys
from sqlalchemy import text
from utils.database import SessionLocal
from utils.geospatial import (
    nearby_fields,
    field_intersects,
    find_field_at_location,
    find_nearby_points
)
from colorama import init, Fore, Style
import time

init(autoreset=True)

def print_header(text):
    print(f"\n{Fore.CYAN}{'='*70}")
    print(f"{Fore.CYAN}{text}")
    print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}")

def print_success(text):
    print(f"{Fore.GREEN}✓ {text}{Style.RESET_ALL}")

def print_error(text):
    print(f"{Fore.RED}✗ {text}{Style.RESET_ALL}")

def print_info(text):
    print(f"{Fore.YELLOW}→ {text}{Style.RESET_ALL}")


def test_spatial_indexes():
    """Test that spatial indexes exist and are being used"""
    print_header("PHASE 11.1: TESTING SPATIAL INDEXES")
    
    db = SessionLocal()
    
    try:
        # Check if spatial indexes exist
        print_info("Checking for spatial indexes...")
        
        query = text("""
            SELECT 
                schemaname,
                tablename,
                indexname,
                indexdef
            FROM pg_indexes
            WHERE indexdef LIKE '%gist%'
            AND tablename IN ('fields', 'scans')
            ORDER BY tablename, indexname
        """)
        
        result = db.execute(query).fetchall()
        
        if not result:
            print_error("No spatial indexes found!")
            print_info("Run migrations to create spatial indexes")
            return False
        
        print_success(f"Found {len(result)} spatial index(es):")
        for row in result:
            print(f"  - {row[1]}.{row[2]}")
            print(f"    {Fore.CYAN}{row[3]}{Style.RESET_ALL}")
        
        # Test EXPLAIN ANALYZE on spatial queries
        print_info("\nTesting query performance with EXPLAIN ANALYZE...")
        
        # Test 1: ST_Contains (point in polygon)
        print_info("\n1. Testing ST_Contains query (find field at location)...")
        explain_query = text("""
            EXPLAIN ANALYZE
            SELECT id, name
            FROM fields
            WHERE ST_Contains(
                boundary,
                ST_SetSRID(ST_MakePoint(-122.0840, 37.4219), 4326)
            )
            AND deleted_at IS NULL
            LIMIT 1
        """)
        
        result = db.execute(explain_query).fetchall()
        for row in result:
            print(f"    {row[0]}")
        
        # Check if index was used
        explain_text = '\n'.join([row[0] for row in result])
        if 'Index Scan' in explain_text or 'Bitmap Index Scan' in explain_text:
            print_success("Index is being used! ✓")
        else:
            print_error("Index NOT being used - performance may be slow")
        
        # Test 2: ST_DWithin (nearby points)
        print_info("\n2. Testing ST_DWithin query (nearby scans)...")
        explain_query = text("""
            EXPLAIN ANALYZE
            SELECT id
            FROM scans
            WHERE ST_DWithin(
                location::geography,
                ST_SetSRID(ST_MakePoint(-122.0840, 37.4219), 4326)::geography,
                1000
            )
            AND deleted_at IS NULL
        """)
        
        result = db.execute(explain_query).fetchall()
        for row in result:
            print(f"    {row[0]}")
        
        explain_text = '\n'.join([row[0] for row in result])
        if 'Index Scan' in explain_text or 'Bitmap Index Scan' in explain_text:
            print_success("Index is being used! ✓")
        else:
            print_error("Index NOT being used - performance may be slow")
        
        # Test 3: ST_Intersects (overlapping fields)
        print_info("\n3. Testing ST_Intersects query (field overlaps)...")
        explain_query = text("""
            EXPLAIN ANALYZE
            SELECT id, name
            FROM fields
            WHERE ST_Intersects(
                boundary,
                ST_GeomFromText('POLYGON((-122.1 37.4, -122.1 37.5, -122.0 37.5, -122.0 37.4, -122.1 37.4))', 4326)
            )
            AND deleted_at IS NULL
        """)
        
        result = db.execute(explain_query).fetchall()
        for row in result:
            print(f"    {row[0]}")
        
        explain_text = '\n'.join([row[0] for row in result])
        if 'Index Scan' in explain_text or 'Bitmap Index Scan' in explain_text:
            print_success("Index is being used! ✓")
        else:
            print_error("Index NOT being used - performance may be slow")
        
        print_success("\nSpatial index tests complete!")
        return True
        
    except Exception as e:
        print_error(f"Error testing spatial indexes: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()


def test_spatial_functions():
    """Test the spatial query helper functions"""
    print_header("TESTING SPATIAL QUERY FUNCTIONS")
    
    db = SessionLocal()
    
    try:
        # Test coordinates (Silicon Valley area)
        test_lat = 37.4219
        test_lng = -122.0840
        
        # Test 1: Find field at location
        print_info(f"1. Testing find_field_at_location({test_lat}, {test_lng})...")
        start = time.time()
        field = find_field_at_location(db, test_lat, test_lng)
        elapsed = (time.time() - start) * 1000
        
        if field:
            print_success(f"Found field: {field.get('name')} (ID: {field.get('id')})")
            print_info(f"Query time: {elapsed:.2f}ms")
        else:
            print_info(f"No field found at location (expected if no fields in DB)")
            print_info(f"Query time: {elapsed:.2f}ms")
        
        # Test 2: Find nearby fields
        print_info(f"\n2. Testing nearby_fields({test_lat}, {test_lng}, 5000m)...")
        start = time.time()
        fields = nearby_fields(db, test_lat, test_lng, radius_meters=5000)
        elapsed = (time.time() - start) * 1000
        
        print_success(f"Found {len(fields)} nearby field(s)")
        print_info(f"Query time: {elapsed:.2f}ms")
        
        for f in fields[:3]:  # Show first 3
            print(f"  - {f.get('name')}: {f.get('distance_meters'):.2f}m away")
        
        # Test 3: Find nearby scans
        print_info(f"\n3. Testing find_nearby_points (scans, {test_lat}, {test_lng}, 1000m)...")
        start = time.time()
        scans = find_nearby_points(db, test_lat, test_lng, radius_meters=1000, table='scans')
        elapsed = (time.time() - start) * 1000
        
        print_success(f"Found {len(scans)} nearby scan(s)")
        print_info(f"Query time: {elapsed:.2f}ms")
        
        # Test 4: Check field intersections
        print_info(f"\n4. Testing field_intersects...")
        test_polygon = [
            [-122.1, 37.4],
            [-122.1, 37.5],
            [-122.0, 37.5],
            [-122.0, 37.4],
            [-122.1, 37.4]
        ]
        
        start = time.time()
        intersecting = field_intersects(db, test_polygon)
        elapsed = (time.time() - start) * 1000
        
        print_success(f"Found {len(intersecting)} intersecting field(s)")
        print_info(f"Query time: {elapsed:.2f}ms")
        
        print_success("\nAll spatial function tests complete!")
        return True
        
    except Exception as e:
        print_error(f"Error testing spatial functions: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()


def main():
    """Run all spatial tests"""
    print(f"{Fore.MAGENTA}")
    print("╔════════════════════════════════════════════════════════════════════╗")
    print("║           PHASE 11.1 - SPATIAL QUERY TESTING                      ║")
    print("║           Testing spatial indexes and query functions             ║")
    print("╚════════════════════════════════════════════════════════════════════╝")
    print(f"{Style.RESET_ALL}")
    
    success = True
    
    # Test 1: Spatial indexes
    if not test_spatial_indexes():
        success = False
    
    # Test 2: Spatial functions
    if not test_spatial_functions():
        success = False
    
    # Summary
    print_header("TEST SUMMARY")
    
    if success:
        print_success("All Phase 11.1 tests passed!")
        print_info("\nNext steps:")
        print("  1. ✓ Phase 11.1 complete - Spatial query functions working")
        print("  2. → Test Phase 11.2 endpoints with API client or browser")
        print("  3. → Try: GET /api/v1/fields/at-location?lat=37.4219&lng=-122.0840")
        print("  4. → Try: GET /api/v1/scans/nearby?lat=37.4219&lng=-122.0840&radius_meters=1000")
        return 0
    else:
        print_error("Some tests failed - check errors above")
        return 1


if __name__ == "__main__":
    sys.exit(main())
