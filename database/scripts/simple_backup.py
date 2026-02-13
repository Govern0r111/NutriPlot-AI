"""
Simple Python-Only Backup Script

Creates SQL backup without requiring pg_dump installation.
Uses Python to query database and generate SQL statements.

Usage:
    python scripts/simple_backup.py
    python scripts/simple_backup.py --schema-only
    python scripts/simple_backup.py --output backups/my_backup.sql
"""

import os
import sys
import argparse
from datetime import datetime
from pathlib import Path
import psycopg2
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DatabaseConfig


def backup_schema(conn, f):
    """Backup schema (tables, indexes, functions)"""
    with conn.cursor() as cur:
        # Get all table definitions
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)
        
        tables = [row[0] for row in cur.fetchall()]
        
        f.write("-- Schema Backup\n")
        f.write(f"-- Generated: {datetime.now().isoformat()}\n")
        f.write("-- Database: NutriPlot AI\n\n")
        
        f.write("-- Enable PostGIS\n")
        f.write("CREATE EXTENSION IF NOT EXISTS postgis;\n\n")
        
        # For each table, get CREATE statement
        for table in tables:
            f.write(f"-- Table: {table}\n")
            
            # Get columns
            cur.execute("""
                SELECT 
                    column_name,
                    data_type,
                    character_maximum_length,
                    column_default,
                    is_nullable
                FROM information_schema.columns
                WHERE table_schema = 'public' AND table_name = %s
                ORDER BY ordinal_position
            """, (table,))
            
            columns = cur.fetchall()
            
            f.write(f"CREATE TABLE IF NOT EXISTS {table} (\n")
            
            col_defs = []
            for col in columns:
                col_name, data_type, max_len, default, nullable = col
                
                # Build column definition
                if data_type == 'USER-DEFINED':
                    # Geometry type
                    col_def = f"    {col_name} GEOMETRY"
                elif data_type == 'character varying' and max_len:
                    col_def = f"    {col_name} VARCHAR({max_len})"
                elif data_type == 'timestamp with time zone':
                    col_def = f"    {col_name} TIMESTAMP WITH TIME ZONE"
                else:
                    col_def = f"    {col_name} {data_type.upper()}"
                
                if default:
                    col_def += f" DEFAULT {default}"
                
                if nullable == 'NO':
                    col_def += " NOT NULL"
                
                col_defs.append(col_def)
            
            f.write(",\n".join(col_defs))
            f.write("\n);\n\n")
        
        # Get indexes
        f.write("-- Indexes\n")
        cur.execute("""
            SELECT indexname, indexdef
            FROM pg_indexes
            WHERE schemaname = 'public'
            ORDER BY indexname
        """)
        
        for idx_name, idx_def in cur.fetchall():
            if not idx_name.endswith('_pkey'):  # Skip primary keys
                f.write(f"{idx_def};\n")
        
        f.write("\n")


def backup_data(conn, f, tables):
    """Backup data as INSERT statements"""
    f.write("-- Data Backup\n\n")
    
    with conn.cursor() as cur:
        for table in tables:
            # Get row count
            cur.execute(f"SELECT COUNT(*) FROM {table}")
            count = cur.fetchone()[0]
            
            if count == 0:
                f.write(f"-- Table {table}: No data\n\n")
                continue
            
            f.write(f"-- Table {table}: {count} rows\n")
            
            # Get column names
            cur.execute(f"""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_schema = 'public' AND table_name = %s
                ORDER BY ordinal_position
            """, (table,))
            
            columns = [row[0] for row in cur.fetchall()]
            col_list = ", ".join(columns)
            
            # Get data
            cur.execute(f"SELECT * FROM {table}")
            
            for row in cur.fetchall():
                values = []
                for val in row:
                    if val is None:
                        values.append("NULL")
                    elif isinstance(val, str):
                        # Escape single quotes
                        escaped = val.replace("'", "''")
                        values.append(f"'{escaped}'")
                    elif isinstance(val, (int, float)):
                        values.append(str(val))
                    else:
                        values.append(f"'{str(val)}'")
                
                value_list = ", ".join(values)
                f.write(f"INSERT INTO {table} ({col_list}) VALUES ({value_list});\n")
            
            f.write("\n")


def create_backup(schema_only=False, output_file=None):
    """Create database backup"""
    # Load environment
    load_dotenv()
    config = DatabaseConfig()
    
    # Create output directory
    if output_file is None:
        backup_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'backups')
        Path(backup_dir).mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_type = 'schema' if schema_only else 'full'
        output_file = os.path.join(backup_dir, f'{backup_type}_{timestamp}.sql')
    
    print("=" * 80)
    print("PYTHON BACKUP (No pg_dump required)")
    print("=" * 80)
    print(f"Type: {'Schema only' if schema_only else 'Full (schema + data)'}")
    print(f"Output: {output_file}")
    print("=" * 80)
    print()
    print("Creating backup...")
    
    # Connect to database (convert SQLAlchemy URL to psycopg2 format)
    db_url = config.get_database_url().replace('postgresql+psycopg2://', 'postgresql://')
    conn = psycopg2.connect(db_url)
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            # Always backup schema
            backup_schema(conn, f)
            
            # Backup data if not schema-only
            if not schema_only:
                tables = ['fields', 'scans']
                backup_data(conn, f, tables)
        
        # Check file size
        file_size = os.path.getsize(output_file)
        file_size_kb = file_size / 1024
        
        print()
        print("=" * 80)
        print("✓ Backup created successfully")
        print("=" * 80)
        print(f"Location: {output_file}")
        print(f"Size: {file_size_kb:.2f} KB")
        print()
        print("To restore:")
        print(f"  psql -h [host] -U postgres -d postgres -f {output_file}")
        print("  OR")
        print(f"  python scripts/restore_backup.py --file {output_file}")
        print("=" * 80)
        
        return output_file
        
    finally:
        conn.close()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Create database backup using Python (no pg_dump required)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Full backup (schema + data)
  python scripts/simple_backup.py

  # Schema only
  python scripts/simple_backup.py --schema-only

  # Custom output location
  python scripts/simple_backup.py --output D:/my_backup.sql
        """
    )
    
    parser.add_argument(
        '--schema-only',
        action='store_true',
        help='Backup schema only (no data)'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        help='Output file path (default: backups/TIMESTAMP.sql)'
    )
    
    args = parser.parse_args()
    
    try:
        create_backup(
            schema_only=args.schema_only,
            output_file=args.output
        )
        return 0
    except Exception as e:
        print(f"\n❌ Backup failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    exit(main())
