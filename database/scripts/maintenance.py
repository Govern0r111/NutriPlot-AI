"""
Database Maintenance Script
Performs routine maintenance tasks for optimal database performance

Tasks:
- VACUUM and ANALYZE tables
- Reindex tables
- Update statistics
- Check for bloat
- Cleanup old deleted records

Usage:
    python scripts/maintenance.py --vacuum
    python scripts/maintenance.py --analyze
    python scripts/maintenance.py --reindex
    python scripts/maintenance.py --full
    python scripts/maintenance.py --cleanup --days 30
"""

import sys
import os
import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

import psycopg2
from psycopg2.extras import RealDictCursor
from config import DatabaseConfig


class DatabaseMaintenance:
    """Database maintenance operations"""
    
    def __init__(self):
        self.config = DatabaseConfig()
        
    def get_connection(self):
        """Get database connection"""
        db_url = self.config.get_database_url().replace('postgresql+psycopg2://', 'postgresql://')
        return psycopg2.connect(db_url)
    
    def vacuum_tables(self, full=False):
        """
        VACUUM tables to reclaim storage and update statistics
        
        Args:
            full: If True, do VACUUM FULL (locks table, slower but more thorough)
        """
        print(f"\n{'='*70}")
        print(f"VACUUM {'FULL ' if full else ''}TABLES")
        print(f"{'='*70}")
        
        if full:
            print("⚠️  VACUUM FULL will lock tables during operation")
            response = input("Continue? (yes/no): ")
            if response.lower() != 'yes':
                print("Cancelled")
                return
        
        conn = self.get_connection()
        # VACUUM requires autocommit
        conn.autocommit = True
        
        tables = ['fields', 'scans']
        
        try:
            with conn.cursor() as cur:
                for table in tables:
                    print(f"\nVACUUMing {table}...")
                    start = datetime.now()
                    
                    if full:
                        cur.execute(f"VACUUM FULL {table}")
                    else:
                        cur.execute(f"VACUUM {table}")
                    
                    duration = (datetime.now() - start).total_seconds()
                    print(f"  ✓ Completed in {duration:.2f}s")
            
            print(f"\n✓ All tables vacuumed successfully")
            
        except Exception as e:
            print(f"✗ Error: {e}")
        finally:
            conn.close()
    
    def analyze_tables(self):
        """
        ANALYZE tables to update query planner statistics
        """
        print(f"\n{'='*70}")
        print("ANALYZE TABLES")
        print(f"{'='*70}")
        
        conn = self.get_connection()
        conn.autocommit = True
        
        tables = ['fields', 'scans']
        
        try:
            with conn.cursor() as cur:
                for table in tables:
                    print(f"\nAnalyzing {table}...")
                    start = datetime.now()
                    
                    cur.execute(f"ANALYZE {table}")
                    
                    duration = (datetime.now() - start).total_seconds()
                    print(f"  ✓ Completed in {duration:.2f}s")
            
            print(f"\n✓ All tables analyzed successfully")
            
        except Exception as e:
            print(f"✗ Error: {e}")
        finally:
            conn.close()
    
    def reindex_tables(self):
        """
        REINDEX tables to rebuild indexes
        """
        print(f"\n{'='*70}")
        print("REINDEX TABLES")
        print(f"{'='*70}")
        print("⚠️  REINDEX will lock tables during operation")
        
        response = input("Continue? (yes/no): ")
        if response.lower() != 'yes':
            print("Cancelled")
            return
        
        conn = self.get_connection()
        conn.autocommit = True
        
        tables = ['fields', 'scans']
        
        try:
            with conn.cursor() as cur:
                for table in tables:
                    print(f"\nReindexing {table}...")
                    start = datetime.now()
                    
                    cur.execute(f"REINDEX TABLE {table}")
                    
                    duration = (datetime.now() - start).total_seconds()
                    print(f"  ✓ Completed in {duration:.2f}s")
            
            print(f"\n✓ All tables reindexed successfully")
            
        except Exception as e:
            print(f"✗ Error: {e}")
        finally:
            conn.close()
    
    def check_table_bloat(self):
        """
        Check for table and index bloat
        """
        print(f"\n{'='*70}")
        print("TABLE BLOAT ANALYSIS")
        print(f"{'='*70}")
        
        conn = self.get_connection()
        
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                # Table sizes
                cur.execute("""
                    SELECT 
                        schemaname,
                        tablename,
                        pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size,
                        pg_size_pretty(pg_relation_size(schemaname||'.'||tablename)) AS table_size,
                        pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename) - pg_relation_size(schemaname||'.'||tablename)) AS index_size
                    FROM pg_tables
                    WHERE schemaname = 'public'
                    ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
                """)
                
                print("\nTable Sizes:")
                for row in cur.fetchall():
                    print(f"  {row['tablename']}")
                    print(f"    Total: {row['size']}")
                    print(f"    Table: {row['table_size']}")
                    print(f"    Indexes: {row['index_size']}")
                
                # Dead tuples
                cur.execute("""
                    SELECT 
                        schemaname,
                        relname,
                        n_live_tup AS live_tuples,
                        n_dead_tup AS dead_tuples,
                        ROUND(100.0 * n_dead_tup / NULLIF(n_live_tup + n_dead_tup, 0), 2) AS dead_percent
                    FROM pg_stat_user_tables
                    WHERE schemaname = 'public'
                    ORDER BY n_dead_tup DESC
                """)
                
                print("\nDead Tuple Analysis:")
                has_bloat = False
                for row in cur.fetchall():
                    dead_pct = row['dead_percent'] or 0
                    status = "⚠️" if dead_pct > 10 else "✓"
                    print(f"  {status} {row['relname']}: {row['live_tuples']} live, {row['dead_tuples']} dead ({dead_pct}%)")
                    if dead_pct > 10:
                        has_bloat = True
                
                if has_bloat:
                    print("\n⚠️  Consider running VACUUM to reclaim space")
                else:
                    print("\n✓ No significant bloat detected")
            
        except Exception as e:
            print(f"✗ Error: {e}")
        finally:
            conn.close()
    
    def cleanup_deleted_records(self, days=30, dry_run=True):
        """
        Permanently delete soft-deleted records older than specified days
        
        Args:
            days: Age threshold in days
            dry_run: If True, only show what would be deleted
        """
        print(f"\n{'='*70}")
        print(f"CLEANUP DELETED RECORDS")
        print(f"{'='*70}")
        print(f"Retention period: {days} days")
        print(f"Mode: {'DRY-RUN (no changes)' if dry_run else 'LIVE (will delete)'}")
        print(f"{'='*70}")
        
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
        
        conn = self.get_connection()
        
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                # Count records to be deleted
                cur.execute("""
                    SELECT 
                        'fields' as table_name,
                        COUNT(*) as count
                    FROM fields
                    WHERE deleted_at IS NOT NULL
                    AND deleted_at < %s
                    UNION ALL
                    SELECT 
                        'scans' as table_name,
                        COUNT(*) as count
                    FROM scans
                    WHERE deleted_at IS NOT NULL
                    AND deleted_at < %s
                """, (cutoff_date, cutoff_date))
                
                results = cur.fetchall()
                total = sum(row['count'] for row in results)
                
                print(f"\nRecords to delete:")
                for row in results:
                    print(f"  {row['table_name']}: {row['count']}")
                print(f"  Total: {total}")
                
                if total == 0:
                    print("\n✓ No records to cleanup")
                    return
                
                if dry_run:
                    print("\n✓ Dry-run complete (no changes made)")
                    print("  Run with --no-dry-run to actually delete records")
                else:
                    print("\n⚠️  This will permanently delete records!")
                    response = input("Continue? (yes/no): ")
                    if response.lower() != 'yes':
                        print("Cancelled")
                        return
                    
                    # Delete fields
                    cur.execute("""
                        DELETE FROM fields
                        WHERE deleted_at IS NOT NULL
                        AND deleted_at < %s
                    """, (cutoff_date,))
                    fields_deleted = cur.rowcount
                    
                    # Delete scans
                    cur.execute("""
                        DELETE FROM scans
                        WHERE deleted_at IS NOT NULL
                        AND deleted_at < %s
                    """, (cutoff_date,))
                    scans_deleted = cur.rowcount
                    
                    conn.commit()
                    
                    print(f"\n✓ Cleanup complete:")
                    print(f"  Fields deleted: {fields_deleted}")
                    print(f"  Scans deleted: {scans_deleted}")
                    print(f"  Total: {fields_deleted + scans_deleted}")
            
        except Exception as e:
            conn.rollback()
            print(f"✗ Error: {e}")
        finally:
            conn.close()
    
    def get_database_stats(self):
        """
        Show database statistics
        """
        print(f"\n{'='*70}")
        print("DATABASE STATISTICS")
        print(f"{'='*70}")
        
        conn = self.get_connection()
        
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                # Database size
                cur.execute("""
                    SELECT pg_size_pretty(pg_database_size(current_database())) as size
                """)
                db_size = cur.fetchone()['size']
                
                # Table counts
                cur.execute("""
                    SELECT 
                        (SELECT COUNT(*) FROM fields WHERE deleted_at IS NULL) as active_fields,
                        (SELECT COUNT(*) FROM fields WHERE deleted_at IS NOT NULL) as deleted_fields,
                        (SELECT COUNT(*) FROM scans WHERE deleted_at IS NULL) as active_scans,
                        (SELECT COUNT(*) FROM scans WHERE deleted_at IS NOT NULL) as deleted_scans
                """)
                counts = cur.fetchone()
                
                # Connection stats
                cur.execute("""
                    SELECT 
                        COUNT(*) as total_connections,
                        COUNT(*) FILTER (WHERE state = 'active') as active_connections,
                        COUNT(*) FILTER (WHERE state = 'idle') as idle_connections
                    FROM pg_stat_activity
                    WHERE datname = current_database()
                """)
                conns = cur.fetchone()
                
                print(f"\nDatabase Size: {db_size}")
                print(f"\nTable Counts:")
                print(f"  Active fields: {counts['active_fields']}")
                print(f"  Deleted fields: {counts['deleted_fields']}")
                print(f"  Active scans: {counts['active_scans']}")
                print(f"  Deleted scans: {counts['deleted_scans']}")
                print(f"\nConnections:")
                print(f"  Total: {conns['total_connections']}")
                print(f"  Active: {conns['active_connections']}")
                print(f"  Idle: {conns['idle_connections']}")
            
        except Exception as e:
            print(f"✗ Error: {e}")
        finally:
            conn.close()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Database maintenance operations',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Routine maintenance (safe, fast)
  python scripts/maintenance.py --vacuum --analyze

  # Full maintenance (locks tables, slower)
  python scripts/maintenance.py --full

  # Check for bloat
  python scripts/maintenance.py --bloat

  # Cleanup old deleted records (dry-run)
  python scripts/maintenance.py --cleanup --days 30

  # Actually cleanup (removes data!)
  python scripts/maintenance.py --cleanup --days 30 --no-dry-run

  # Rebuild indexes
  python scripts/maintenance.py --reindex

  # Show database stats
  python scripts/maintenance.py --stats
        """
    )
    
    parser.add_argument('--vacuum', action='store_true', help='VACUUM tables')
    parser.add_argument('--analyze', action='store_true', help='ANALYZE tables')
    parser.add_argument('--reindex', action='store_true', help='REINDEX tables')
    parser.add_argument('--full', action='store_true', help='Full maintenance (VACUUM FULL + ANALYZE + REINDEX)')
    parser.add_argument('--bloat', action='store_true', help='Check table bloat')
    parser.add_argument('--cleanup', action='store_true', help='Cleanup deleted records')
    parser.add_argument('--days', type=int, default=30, help='Retention period for cleanup (default: 30)')
    parser.add_argument('--no-dry-run', action='store_true', help='Actually delete records (default is dry-run)')
    parser.add_argument('--stats', action='store_true', help='Show database statistics')
    
    args = parser.parse_args()
    
    maintenance = DatabaseMaintenance()
    
    try:
        if args.full:
            maintenance.vacuum_tables(full=True)
            maintenance.analyze_tables()
            maintenance.reindex_tables()
        else:
            if args.vacuum:
                maintenance.vacuum_tables(full=False)
            
            if args.analyze:
                maintenance.analyze_tables()
            
            if args.reindex:
                maintenance.reindex_tables()
            
            if args.bloat:
                maintenance.check_table_bloat()
            
            if args.cleanup:
                maintenance.cleanup_deleted_records(
                    days=args.days,
                    dry_run=not args.no_dry_run
                )
            
            if args.stats:
                maintenance.get_database_stats()
            
            if not any([args.vacuum, args.analyze, args.reindex, args.bloat, args.cleanup, args.stats]):
                parser.print_help()
        
        return 0
        
    except Exception as e:
        print(f"\n✗ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    exit(main())
