"""
Database Performance Monitor

Monitors database performance metrics including:
- Slow queries (>1000ms)
- Connection count
- Database size
- Query performance benchmarks

Usage:
    python scripts/monitor_performance.py
    python scripts/monitor_performance.py --slow-queries
    python scripts/monitor_performance.py --connections
    python scripts/monitor_performance.py --database-size
    python scripts/monitor_performance.py --continuous --interval 300
"""

import os
import sys
import time
import argparse
from datetime import datetime
from typing import Dict, List, Any
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DatabaseConfig


class PerformanceMonitor:
    """Monitor database performance metrics"""
    
    def __init__(self):
        """Initialize monitor"""
        self.config = DatabaseConfig()
        
    def get_connection(self):
        """Get database connection"""
        db_url = self.config.get_database_url().replace('postgresql+psycopg2://', 'postgresql://')
        return psycopg2.connect(db_url)
    
    def check_slow_queries(self, threshold_ms: int = 1000) -> List[Dict[str, Any]]:
        """
        Find slow queries from pg_stat_statements
        
        Args:
            threshold_ms: Threshold in milliseconds
            
        Returns:
            List of slow queries
        """
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                # Check if pg_stat_statements is enabled
                cur.execute("""
                    SELECT COUNT(*) as count
                    FROM pg_extension
                    WHERE extname = 'pg_stat_statements'
                """)
                
                if cur.fetchone()['count'] == 0:
                    print("⚠️  pg_stat_statements extension not enabled")
                    print("   Enable it in Supabase Dashboard → Database → Extensions")
                    return []
                
                # Get slow queries
                cur.execute("""
                    SELECT 
                        queryid,
                        LEFT(query, 100) as query_preview,
                        calls,
                        ROUND(total_exec_time::numeric, 2) as total_time_ms,
                        ROUND(mean_exec_time::numeric, 2) as avg_time_ms,
                        ROUND(max_exec_time::numeric, 2) as max_time_ms,
                        rows
                    FROM pg_stat_statements
                    WHERE mean_exec_time > %s
                    ORDER BY mean_exec_time DESC
                    LIMIT 20
                """, (threshold_ms,))
                
                return [dict(row) for row in cur.fetchall()]
        finally:
            conn.close()
    
    def check_connections(self) -> Dict[str, Any]:
        """
        Check current connection count and status
        
        Returns:
            Connection statistics
        """
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        COUNT(*) as total,
                        COUNT(*) FILTER (WHERE state = 'active') as active,
                        COUNT(*) FILTER (WHERE state = 'idle') as idle,
                        COUNT(*) FILTER (WHERE state = 'idle in transaction') as idle_in_transaction,
                        MAX(CASE WHEN setting = 'max_connections' THEN setting::int END) as max_connections
                    FROM pg_stat_activity, pg_settings
                    WHERE datname = current_database()
                       OR name = 'max_connections'
                    GROUP BY ()
                """)
                
                result = dict(cur.fetchone())
                
                # Calculate percentage
                if result['max_connections']:
                    result['usage_percent'] = round((result['total'] / result['max_connections']) * 100, 1)
                else:
                    result['usage_percent'] = 0
                
                return result
        finally:
            conn.close()
    
    def check_database_size(self) -> Dict[str, Any]:
        """
        Check database and table sizes
        
        Returns:
            Size statistics
        """
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                # Total database size
                cur.execute("""
                    SELECT 
                        pg_database_size(current_database()) as size_bytes,
                        pg_size_pretty(pg_database_size(current_database())) as size_pretty
                """)
                db_size = dict(cur.fetchone())
                
                # Table sizes
                cur.execute("""
                    SELECT 
                        tablename,
                        pg_total_relation_size(schemaname||'.'||tablename) as size_bytes,
                        pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size_pretty,
                        (SELECT COUNT(*) FROM fields) as fields_count,
                        (SELECT COUNT(*) FROM scans) as scans_count
                    FROM pg_tables
                    WHERE schemaname = 'public'
                    ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
                """)
                tables = [dict(row) for row in cur.fetchall()]
                
                return {
                    'database': db_size,
                    'tables': tables
                }
        finally:
            conn.close()
    
    def benchmark_queries(self) -> Dict[str, Any]:
        """
        Run benchmark queries to test performance
        
        Returns:
            Benchmark results
        """
        conn = self.get_connection()
        results = {}
        
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                # Test 1: Simple count query
                start = time.time()
                cur.execute("SELECT COUNT(*) FROM fields")
                cur.fetchone()
                results['count_fields'] = round((time.time() - start) * 1000, 2)
                
                # Test 2: Spatial query
                start = time.time()
                cur.execute("""
                    SELECT ST_Area(boundary::geography) 
                    FROM fields 
                    LIMIT 1
                """)
                cur.fetchone()
                results['spatial_query'] = round((time.time() - start) * 1000, 2)
                
                # Test 3: Join query
                start = time.time()
                cur.execute("""
                    SELECT f.name, COUNT(s.id) 
                    FROM fields f 
                    LEFT JOIN scans s ON f.id = s.field_id 
                    GROUP BY f.id, f.name 
                    LIMIT 10
                """)
                cur.fetchall()
                results['join_query'] = round((time.time() - start) * 1000, 2)
                
                return results
        finally:
            conn.close()
    
    def print_report(self, full: bool = True):
        """Print monitoring report"""
        print("=" * 80)
        print("DATABASE PERFORMANCE MONITOR")
        print("=" * 80)
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)
        print()
        
        # Connection stats
        print("CONNECTION STATUS")
        print("-" * 80)
        try:
            conn_stats = self.check_connections()
            print(f"Total connections: {conn_stats['total']}/{conn_stats['max_connections']} ({conn_stats['usage_percent']}%)")
            print(f"  Active: {conn_stats['active']}")
            print(f"  Idle: {conn_stats['idle']}")
            print(f"  Idle in transaction: {conn_stats['idle_in_transaction']}")
            
            if conn_stats['usage_percent'] > 80:
                print("⚠️  WARNING: Connection usage >80%")
            else:
                print("✓ Connection usage healthy")
        except Exception as e:
            print(f"❌ Error checking connections: {e}")
        print()
        
        # Database size
        print("DATABASE SIZE")
        print("-" * 80)
        try:
            size_stats = self.check_database_size()
            print(f"Total size: {size_stats['database']['size_pretty']}")
            print()
            print("Table sizes:")
            for table in size_stats['tables']:
                print(f"  {table['tablename']}: {table['size_pretty']}")
                if table['tablename'] == 'fields':
                    print(f"    Records: {table['fields_count']}")
                elif table['tablename'] == 'scans':
                    print(f"    Records: {table['scans_count']}")
        except Exception as e:
            print(f"❌ Error checking database size: {e}")
        print()
        
        if full:
            # Slow queries
            print("SLOW QUERIES (>1000ms)")
            print("-" * 80)
            try:
                slow_queries = self.check_slow_queries(threshold_ms=1000)
                if slow_queries:
                    for i, query in enumerate(slow_queries[:5], 1):
                        print(f"{i}. Avg: {query['avg_time_ms']}ms, Max: {query['max_time_ms']}ms, Calls: {query['calls']}")
                        print(f"   {query['query_preview']}...")
                        print()
                else:
                    print("✓ No slow queries detected")
            except Exception as e:
                print(f"⚠️  Could not check slow queries: {e}")
            print()
            
            # Benchmarks
            print("QUERY BENCHMARKS")
            print("-" * 80)
            try:
                benchmarks = self.benchmark_queries()
                print(f"Count query: {benchmarks['count_fields']}ms")
                print(f"Spatial query: {benchmarks['spatial_query']}ms")
                print(f"Join query: {benchmarks['join_query']}ms")
                print()
                
                # Check against targets
                warnings = []
                if benchmarks['count_fields'] > 100:
                    warnings.append(f"Count query slow ({benchmarks['count_fields']}ms)")
                if benchmarks['spatial_query'] > 500:
                    warnings.append(f"Spatial query slow ({benchmarks['spatial_query']}ms)")
                if benchmarks['join_query'] > 500:
                    warnings.append(f"Join query slow ({benchmarks['join_query']}ms)")
                
                if warnings:
                    print("⚠️  Performance warnings:")
                    for warning in warnings:
                        print(f"   - {warning}")
                else:
                    print("✓ All benchmarks within targets")
            except Exception as e:
                print(f"❌ Error running benchmarks: {e}")
            print()
        
        print("=" * 80)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Monitor database performance',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Full performance report
  python scripts/monitor_performance.py

  # Check slow queries only
  python scripts/monitor_performance.py --slow-queries

  # Check connections only
  python scripts/monitor_performance.py --connections

  # Continuous monitoring (every 5 minutes)
  python scripts/monitor_performance.py --continuous --interval 300
        """
    )
    
    parser.add_argument(
        '--slow-queries',
        action='store_true',
        help='Check for slow queries only'
    )
    
    parser.add_argument(
        '--connections',
        action='store_true',
        help='Check connection count only'
    )
    
    parser.add_argument(
        '--database-size',
        action='store_true',
        help='Check database size only'
    )
    
    parser.add_argument(
        '--benchmark',
        action='store_true',
        help='Run query benchmarks only'
    )
    
    parser.add_argument(
        '--continuous',
        action='store_true',
        help='Run continuously'
    )
    
    parser.add_argument(
        '--interval',
        type=int,
        default=300,
        help='Interval for continuous monitoring (seconds, default: 300)'
    )
    
    args = parser.parse_args()
    
    # Load environment
    load_dotenv()
    
    # Create monitor
    monitor = PerformanceMonitor()
    
    # Run specific check or full report
    try:
        if args.continuous:
            print(f"Starting continuous monitoring (interval: {args.interval}s)")
            print("Press Ctrl+C to stop")
            print()
            
            while True:
                monitor.print_report(full=True)
                print(f"\nNext check in {args.interval} seconds...")
                print()
                time.sleep(args.interval)
        
        elif args.slow_queries:
            queries = monitor.check_slow_queries()
            if queries:
                for i, q in enumerate(queries, 1):
                    print(f"{i}. {q['query_preview']}...")
                    print(f"   Avg: {q['avg_time_ms']}ms, Calls: {q['calls']}")
            else:
                print("No slow queries found")
        
        elif args.connections:
            stats = monitor.check_connections()
            print(f"Connections: {stats['total']}/{stats['max_connections']} ({stats['usage_percent']}%)")
            print(f"Active: {stats['active']}, Idle: {stats['idle']}")
        
        elif args.database_size:
            stats = monitor.check_database_size()
            print(f"Database: {stats['database']['size_pretty']}")
            for table in stats['tables']:
                print(f"  {table['tablename']}: {table['size_pretty']}")
        
        elif args.benchmark:
            results = monitor.benchmark_queries()
            for name, time_ms in results.items():
                print(f"{name}: {time_ms}ms")
        
        else:
            monitor.print_report(full=True)
        
        return 0
        
    except KeyboardInterrupt:
        print("\n\nMonitoring stopped by user")
        return 0
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return 1


if __name__ == '__main__':
    exit(main())
