"""
Database Setup Script
Runs all necessary SQL to set up the complete database schema
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import DatabaseConfig
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT


def connect_to_database():
    """Create a database connection"""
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
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        return conn
    except Exception as e:
        print(f"Error connecting to database: {e}")
        sys.exit(1)


def execute_sql_file(conn, filepath, description):
    """Execute SQL from a Python file containing SQL strings"""
    print(f"\n{description}...")
    try:
        # Import the module and get the SQL
        module_path = Path(filepath)
        module_name = module_path.stem
        
        import importlib.util
        spec = importlib.util.spec_from_file_location(module_name, filepath)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        # Execute each SQL statement in the module
        with conn.cursor() as cur:
            for attr_name in dir(module):
                if attr_name.isupper() and not attr_name.startswith('_'):
                    sql = getattr(module, attr_name)
                    if isinstance(sql, str) and sql.strip():
                        print(f"  Executing {attr_name}...")
                        cur.execute(sql)
        
        print(f"  ✓ {description} completed successfully")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        raise


def main():
    """Main setup function"""
    print("=" * 60)
    print("NutriPlot AI - Database Setup")
    print("=" * 60)
    
    # Connect to database
    print("\nConnecting to database...")
    conn = connect_to_database()
    print("✓ Connected successfully")
    
    try:
        # Get the database directory
        db_dir = Path(__file__).parent.parent
        
        # 1. Enable PostGIS
        execute_sql_file(
            conn,
            db_dir / 'schemas' / 'postgis_setup.py',
            "Enabling PostGIS extension"
        )
        
        # 2. Create spatial functions
        execute_sql_file(
            conn,
            db_dir / 'functions' / 'spatial_functions.py',
            "Creating spatial functions"
        )
        
        # 3. Create aggregation functions
        execute_sql_file(
            conn,
            db_dir / 'functions' / 'aggregation_functions.py',
            "Creating aggregation functions"
        )
        
        # 4. Apply RLS policies for fields
        execute_sql_file(
            conn,
            db_dir / 'policies' / 'fields_rls.py',
            "Applying RLS policies for fields"
        )
        
        # 5. Apply RLS policies for scans
        execute_sql_file(
            conn,
            db_dir / 'policies' / 'scans_rls.py',
            "Applying RLS policies for scans"
        )
        
        print("\n" + "=" * 60)
        print("✓ Database setup completed successfully!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Run Alembic migrations: alembic upgrade head")
        print("2. Set up storage buckets in Supabase Dashboard")
        print("3. Apply storage policies from policies/storage_rls.py")
        
    except Exception as e:
        print(f"\n✗ Setup failed: {e}")
        sys.exit(1)
    finally:
        conn.close()
        print("\nDatabase connection closed.")


if __name__ == '__main__':
    main()
