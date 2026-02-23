"""
Database Health Monitor
Automated monitoring of database health and performance

Usage:
    python scripts/monitor.py
    python scripts/monitor.py --alert
    python scripts/monitor.py --json
"""

import sys
import json
import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

import psycopg2
from psycopg2.extras import RealDictCursor
from config import DatabaseConfig


class DatabaseMonitor:
    """Database health monitoring"""
    
    # Thresholds
    MAX_CONNECTIONS = 20  # Alert if connections exceed this
    MAX_DEAD_TUPLE_PERCENT = 15  # Alert if dead tuples exceed this
    MAX_QUERY_TIME_SECONDS = 10  # Alert if queries run longer than this
    MIN_CACHE_HIT_RATE = 0.90  # Alert if cache hit rate below this
    
    def __init__(self):
        self.config = DatabaseConfig()
        self.alerts = []
    
    def get_connection(self):
        """Get database connection"""
        db_url = self.config.get_database_url().replace('postgresql+psycopg2://', 'postgresql://')
        return psycopg2.connect(db_url)
    
    def check_connections(self):
        """Check database connections"""
        conn = self.get_connection()
        
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        COUNT(*) as total,
                        COUNT(*) FILTER (WHERE state = 'active') as active,
                        COUNT(*) FILTER (WHERE state = 'idle') as idle,
                        COUNT(*) FILTER (WHERE state = 'idle in transaction') as idle_in_transaction
                    FROM pg_stat_activity
                    WHERE datname = current_database()
                """)
                
                stats = cur.fetchone()
                
                status = {
                    'check': 'connections',
                    'status': 'ok',
                    'total': stats['total'],
                    'active': stats['active'],
                    'idle': stats['idle'],
                    'idle_in_transaction': stats['idle_in_transaction']
                }
                
                # Check thresholds
                if stats['total'] > self.MAX_CONNECTIONS:
                    status['status'] = 'warning'
                    self.alerts.append(f"High connection count: {stats['total']} (max: {self.MAX_CONNECTIONS})")
                
                if stats['idle_in_transaction'] > 5:
                    status['status'] = 'warning'
                    self.alerts.append(f"Idle in transaction: {stats['idle_in_transaction']}")
                
                return status
                
        finally:
            conn.close()
    
    def check_table_health(self):
        """Check table health (bloat, dead tuples)"""
        conn = self.get_connection()
        
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        schemaname,
                        relname as table_name,
                        n_live_tup as live_tuples,
                        n_dead_tup as dead_tuples,
                        ROUND(100.0 * n_dead_tup / NULLIF(n_live_tup + n_dead_tup, 0), 2) as dead_percent,
                        last_vacuum,
                        last_autovacuum,
                        last_analyze,
                        last_autoanalyze
                    FROM pg_stat_user_tables
                    WHERE schemaname = 'public'
                    ORDER BY n_dead_tup DESC
                """)
                
                tables = cur.fetchall()
                
                status = {
                    'check': 'table_health',
                    'status': 'ok',
                    'tables': []
                }
                
                for table in tables:
                    dead_pct = table['dead_percent'] or 0
                    
                    table_status = {
                        'name': table['table_name'],
                        'live_tuples': table['live_tuples'],
                        'dead_tuples': table['dead_tuples'],
                        'dead_percent': dead_pct,
                        'last_vacuum': table['last_vacuum'].isoformat() if table['last_vacuum'] else None,
                        'last_analyze': table['last_analyze'].isoformat() if table['last_analyze'] else None
                    }
                    
                    if dead_pct > self.MAX_DEAD_TUPLE_PERCENT:
                        status['status'] = 'warning'
                        self.alerts.append(f"Table {table['table_name']} has {dead_pct}% dead tuples (max: {self.MAX_DEAD_TUPLE_PERCENT}%)")
                        table_status['status'] = 'warning'
                    else:
                        table_status['status'] = 'ok'
                    
                    status['tables'].append(table_status)
                
                return status
                
        finally:
            conn.close()
    
    def check_slow_queries(self):
        """Check for slow running queries"""
        conn = self.get_connection()
        
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        pid,
                        usename,
                        application_name,
                        state,
                        query,
                        EXTRACT(EPOCH FROM (now() - query_start)) as duration_seconds
                    FROM pg_stat_activity
                    WHERE datname = current_database()
                    AND state = 'active'
                    AND query NOT LIKE '%pg_stat_activity%'
                    ORDER BY query_start
                """)
                
                queries = cur.fetchall()
                
                status = {
                    'check': 'slow_queries',
                    'status': 'ok',
                    'queries': []
                }
                
                for query in queries:
                    duration = query['duration_seconds']
                    
                    query_status = {
                        'pid': query['pid'],
                        'user': query['usename'],
                        'duration_seconds': round(duration, 2),
                        'query': query['query'][:100] + '...' if len(query['query']) > 100 else query['query']
                    }
                    
                    if duration > self.MAX_QUERY_TIME_SECONDS:
                        status['status'] = 'warning'
                        self.alerts.append(f"Slow query detected: {duration:.1f}s (max: {self.MAX_QUERY_TIME_SECONDS}s)")
                        query_status['status'] = 'warning'
                    else:
                        query_status['status'] = 'ok'
                    
                    status['queries'].append(query_status)
                
                return status
                
        finally:
            conn.close()
    
    def check_cache_hit_rate(self):
        """Check cache hit rate"""
        conn = self.get_connection()
        
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                # Overall cache hit rate
                cur.execute("""
                    SELECT 
                        sum(heap_blks_read) as heap_read,
                        sum(heap_blks_hit) as heap_hit,
                        CASE 
                            WHEN sum(heap_blks_hit) + sum(heap_blks_read) = 0 THEN 1.0
                            ELSE sum(heap_blks_hit)::float / (sum(heap_blks_hit) + sum(heap_blks_read))
                        END as cache_hit_rate
                    FROM pg_statio_user_tables
                """)
                
                cache_stats = cur.fetchone()
                cache_hit_rate = cache_stats['cache_hit_rate']
                
                status = {
                    'check': 'cache_hit_rate',
                    'status': 'ok',
                    'rate': round(cache_hit_rate, 4),
                    'percent': round(cache_hit_rate * 100, 2)
                }
                
                if cache_hit_rate < self.MIN_CACHE_HIT_RATE:
                    status['status'] = 'warning'
                    self.alerts.append(f"Low cache hit rate: {cache_hit_rate*100:.1f}% (min: {self.MIN_CACHE_HIT_RATE*100}%)")
                
                return status
                
        finally:
            conn.close()
    
    def check_database_size(self):
        """Check database size and growth"""
        conn = self.get_connection()
        
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        pg_database_size(current_database()) as size_bytes,
                        pg_size_pretty(pg_database_size(current_database())) as size_pretty
                """)
                
                size_stats = cur.fetchone()
                
                # Table sizes
                cur.execute("""
                    SELECT 
                        tablename,
                        pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size
                    FROM pg_tables
                    WHERE schemaname = 'public'
                    ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
                """)
                
                tables = cur.fetchall()
                
                status = {
                    'check': 'database_size',
                    'status': 'ok',
                    'total_size': size_stats['size_pretty'],
                    'total_bytes': size_stats['size_bytes'],
                    'tables': [{'name': t['tablename'], 'size': t['size']} for t in tables]
                }
                
                return status
                
        finally:
            conn.close()
    
    def check_indexes(self):
        """Check index usage"""
        conn = self.get_connection()
        
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        schemaname,
                        relname as tablename,
                        indexrelname as indexname,
                        idx_scan,
                        idx_tup_read,
                        idx_tup_fetch,
                        pg_size_pretty(pg_relation_size(indexrelid)) as size
                    FROM pg_stat_user_indexes
                    WHERE schemaname = 'public'
                    ORDER BY idx_scan
                """)
                
                indexes = cur.fetchall()
                
                status = {
                    'check': 'indexes',
                    'status': 'ok',
                    'indexes': []
                }
                
                for idx in indexes:
                    idx_status = {
                        'name': idx['indexname'],
                        'table': idx['tablename'],
                        'scans': idx['idx_scan'],
                        'size': idx['size']
                    }
                    
                    # Unused indexes (never scanned)
                    if idx['idx_scan'] == 0:
                        idx_status['warning'] = 'Unused index'
                    
                    status['indexes'].append(idx_status)
                
                return status
                
        finally:
            conn.close()
    
    def check_replication_lag(self):
        """Check replication lag (if applicable)"""
        # Supabase handles replication internally
        # This is mostly for documentation
        return {
            'check': 'replication',
            'status': 'ok',
            'note': 'Managed by Supabase'
        }
    
    def run_all_checks(self):
        """Run all health checks"""
        checks = [
            self.check_connections(),
            self.check_table_health(),
            self.check_slow_queries(),
            self.check_cache_hit_rate(),
            self.check_database_size(),
            self.check_indexes(),
            self.check_replication_lag()
        ]
        
        # Overall status
        overall_status = 'ok'
        for check in checks:
            if check['status'] == 'warning':
                overall_status = 'warning'
            elif check['status'] == 'error':
                overall_status = 'error'
                break
        
        return {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'overall_status': overall_status,
            'checks': checks,
            'alerts': self.alerts
        }
    
    def print_report(self, results, show_details=True):
        """Print human-readable report"""
        print(f"\n{'='*70}")
        print("DATABASE HEALTH MONITOR")
        print(f"{'='*70}")
        print(f"Time: {results['timestamp']}")
        print(f"Status: {results['overall_status'].upper()}")
        print(f"{'='*70}\n")
        
        for check in results['checks']:
            status_symbol = {
                'ok': '✓',
                'warning': '⚠',
                'error': '✗'
            }.get(check['status'], '?')
            
            print(f"{status_symbol} {check['check'].replace('_', ' ').title()}: {check['status'].upper()}")
            
            if show_details:
                # Show relevant details based on check type
                if check['check'] == 'connections':
                    print(f"  Total: {check['total']}, Active: {check['active']}, Idle: {check['idle']}")
                
                elif check['check'] == 'table_health':
                    for table in check['tables']:
                        symbol = '⚠' if table.get('status') == 'warning' else '✓'
                        print(f"  {symbol} {table['name']}: {table['live_tuples']} live, {table['dead_tuples']} dead ({table['dead_percent']}%)")
                
                elif check['check'] == 'slow_queries':
                    if check['queries']:
                        for query in check['queries']:
                            symbol = '⚠' if query.get('status') == 'warning' else '✓'
                            print(f"  {symbol} PID {query['pid']}: {query['duration_seconds']}s")
                    else:
                        print(f"  No active queries")
                
                elif check['check'] == 'cache_hit_rate':
                    print(f"  Rate: {check['percent']}%")
                
                elif check['check'] == 'database_size':
                    print(f"  Total: {check['total_size']}")
                    for table in check['tables']:
                        print(f"    {table['name']}: {table['size']}")
                
                elif check['check'] == 'indexes':
                    for idx in check['indexes'][:5]:  # Show top 5
                        warning = f" ({idx['warning']})" if 'warning' in idx else ''
                        print(f"  {idx['name']}: {idx['scans']} scans{warning}")
            
            print()
        
        if results['alerts']:
            print(f"{'='*70}")
            print("ALERTS")
            print(f"{'='*70}")
            for alert in results['alerts']:
                print(f"⚠ {alert}")
            print()
        
        if results['overall_status'] == 'ok':
            print("✓ All checks passed - database healthy")
        elif results['overall_status'] == 'warning':
            print(f"⚠ {len(results['alerts'])} warning(s) detected - review recommended")
        else:
            print("✗ Critical issues detected - immediate attention required")
        
        print()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Database health monitoring',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument('--json', action='store_true', help='Output as JSON')
    parser.add_argument('--alert', action='store_true', help='Only show alerts')
    parser.add_argument('--brief', action='store_true', help='Brief output (no details)')
    
    args = parser.parse_args()
    
    monitor = DatabaseMonitor()
    
    try:
        results = monitor.run_all_checks()
        
        if args.json:
            print(json.dumps(results, indent=2))
        elif args.alert:
            if results['alerts']:
                print(f"\n⚠ {len(results['alerts'])} alert(s):")
                for alert in results['alerts']:
                    print(f"  - {alert}")
            else:
                print("\n✓ No alerts")
        else:
            monitor.print_report(results, show_details=not args.brief)
        
        # Exit code based on status
        if results['overall_status'] == 'error':
            return 2
        elif results['overall_status'] == 'warning':
            return 1
        else:
            return 0
        
    except Exception as e:
        print(f"\n✗ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    exit(main())
