"""
Database Health Check Script
Verifies database connectivity, schema, and configuration
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import DatabaseConfig
import psycopg2


def check_connection():
    """Test database connectivity"""
    print("\n1. Checking database connection...")
    try:
        conn = psycopg2.connect(
            host=DatabaseConfig.SUPABASE_DB_HOST,
            port=DatabaseConfig.SUPABASE_DB_PORT,
            database=DatabaseConfig.SUPABASE_DB_NAME,
            user=DatabaseConfig.SUPABASE_DB_USER,
            password=DatabaseConfig.SUPABASE_DB_PASSWORD,
            sslmode='require'
        )
        print("   ✓ Database connection successful")
        return conn
    except Exception as e:
        print(f"   ✗ Connection failed: {e}")
        return None


def check_postgis(conn):
    """Verify PostGIS extension"""
    print("\n2. Checking PostGIS extension...")
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT PostGIS_Version();")
            version = cur.fetchone()[0]
            print(f"   ✓ PostGIS is installed: {version}")
            return True
    except Exception as e:
        print(f"   ✗ PostGIS check failed: {e}")
        return False


def check_tables(conn):
    """Verify required tables exist"""
    print("\n3. Checking required tables...")
    required_tables = ['fields', 'scans']
    
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_type = 'BASE TABLE'
            """)
            existing_tables = [row[0] for row in cur.fetchall()]
            
            all_exist = True
            for table in required_tables:
                if table in existing_tables:
                    print(f"   ✓ Table '{table}' exists")
                else:
                    print(f"   ✗ Table '{table}' missing")
                    all_exist = False
            
            return all_exist
    except Exception as e:
        print(f"   ✗ Table check failed: {e}")
        return False


def check_indexes(conn):
    """Verify spatial indexes exist"""
    print("\n4. Checking spatial indexes...")
    required_indexes = [
        'idx_fields_boundary',
        'idx_scans_location'
    ]
    
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT indexname 
                FROM pg_indexes 
                WHERE schemaname = 'public'
            """)
            existing_indexes = [row[0] for row in cur.fetchall()]
            
            all_exist = True
            for idx in required_indexes:
                if idx in existing_indexes:
                    print(f"   ✓ Index '{idx}' exists")
                else:
                    print(f"   ✗ Index '{idx}' missing")
                    all_exist = False
            
            return all_exist
    except Exception as e:
        print(f"   ✗ Index check failed: {e}")
        return False


def check_rls(conn):
    """Verify Row Level Security is enabled"""
    print("\n5. Checking Row Level Security...")
    
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT tablename, rowsecurity 
                FROM pg_tables 
                WHERE schemaname = 'public' 
                AND tablename IN ('fields', 'scans')
            """)
            
            all_enabled = True
            for table, enabled in cur.fetchall():
                if enabled:
                    print(f"   ✓ RLS enabled on '{table}'")
                else:
                    print(f"   ✗ RLS disabled on '{table}'")
                    all_enabled = False
            
            return all_enabled
    except Exception as e:
        print(f"   ✗ RLS check failed: {e}")
        return False


def check_functions(conn):
    """Verify custom functions exist"""
    print("\n6. Checking custom functions...")
    required_functions = [
        'calculate_area_sqm',
        'get_field_health_summary',
        'find_scans_within_radius'
    ]
    
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT routine_name 
                FROM information_schema.routines 
                WHERE routine_schema = 'public'
            """)
            existing_functions = [row[0] for row in cur.fetchall()]
            
            all_exist = True
            for func in required_functions:
                if func in existing_functions:
                    print(f"   ✓ Function '{func}' exists")
                else:
                    print(f"   ✗ Function '{func}' missing")
                    all_exist = False
            
            return all_exist
    except Exception as e:
        print(f"   ✗ Function check failed: {e}")
        return False


def main():
    """Run all health checks"""
    print("=" * 60)
    print("NutriPlot AI - Database Health Check")
    print("=" * 60)
    
    # Validate configuration
    try:
        DatabaseConfig.validate_config()
        print("✓ Configuration validated")
    except Exception as e:
        print(f"✗ Configuration error: {e}")
        sys.exit(1)
    
    # Run checks
    conn = check_connection()
    if not conn:
        sys.exit(1)
    
    results = {
        'PostGIS': check_postgis(conn),
        'Tables': check_tables(conn),
        'Indexes': check_indexes(conn),
        'RLS': check_rls(conn),
        'Functions': check_functions(conn)
    }
    
    conn.close()
    
    # Summary
    print("\n" + "=" * 60)
    print("Health Check Summary")
    print("=" * 60)
    
    all_passed = all(results.values())
    
    for check, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{check:.<40} {status}")
    
    print("=" * 60)
    
    if all_passed:
        print("\n✓ All checks passed! Database is healthy.")
        sys.exit(0)
    else:
        print("\n✗ Some checks failed. Please review the output above.")
        sys.exit(1)


if __name__ == '__main__':
    main()
