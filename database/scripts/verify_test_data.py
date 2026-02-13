"""
Quick script to verify test data in development database
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

import psycopg2
from config import DatabaseConfig

def main():
    print("=" * 60)
    print("Development Database - Test Data Verification")
    print("=" * 60)
    
    # Connect
    db_url = DatabaseConfig.get_database_url().replace('postgresql+psycopg2://', 'postgresql://')
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()
    
    # Count records
    cur.execute('SELECT COUNT(*) FROM fields WHERE deleted_at IS NULL')
    field_count = cur.fetchone()[0]
    
    cur.execute('SELECT COUNT(*) FROM scans WHERE deleted_at IS NULL')
    scan_count = cur.fetchone()[0]
    
    print(f"\nTotal Records:")
    print(f"  Fields: {field_count}")
    print(f"  Scans: {scan_count}")
    
    # Field details
    print(f"\nField Details:")
    cur.execute("""
        SELECT name, crop_type, ROUND(area_acres::numeric, 2) as acres
        FROM fields 
        WHERE deleted_at IS NULL
        ORDER BY name
    """)
    for row in cur.fetchall():
        print(f"  • {row[0]}: {row[1]} ({row[2]} acres)")
    
    # Scan statistics
    print(f"\nScan Deficiency Distribution:")
    cur.execute("""
        SELECT deficiency_detected, COUNT(*) as count
        FROM scans 
        WHERE deleted_at IS NULL
        GROUP BY deficiency_detected 
        ORDER BY count DESC
    """)
    for row in cur.fetchall():
        percentage = (row[1] / scan_count * 100) if scan_count > 0 else 0
        print(f"  • {row[0]}: {row[1]} scans ({percentage:.1f}%)")
    
    # Severity distribution
    print(f"\nSeverity Distribution:")
    cur.execute("""
        SELECT 
            severity, 
            COUNT(*) as count
        FROM scans 
        WHERE deleted_at IS NULL AND severity IS NOT NULL
        GROUP BY severity 
        ORDER BY count DESC
    """)
    for row in cur.fetchall():
        print(f"  • {row[0]}: {row[1]} scans")
    
    # Date range
    cur.execute("""
        SELECT 
            MIN(created_at)::date as earliest,
            MAX(created_at)::date as latest
        FROM scans 
        WHERE deleted_at IS NULL
    """)
    earliest, latest = cur.fetchone()
    print(f"\nScan Date Range:")
    print(f"  From: {earliest}")
    print(f"  To: {latest}")
    
    conn.close()
    
    print("\n" + "=" * 60)
    print("✓ Development database ready for use!")
    print("=" * 60)

if __name__ == '__main__':
    main()
