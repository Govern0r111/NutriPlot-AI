#!/usr/bin/env python3
"""
Weekly Maintenance Checklist Script
Performs comprehensive weekly database maintenance checks and generates a report.

Usage:
    # Run full weekly checklist
    python database/scripts/weekly_maintenance.py

    # Run with email report (configure SMTP settings first)
    python database/scripts/weekly_maintenance.py --email admin@example.com

    # Run specific checks only
    python database/scripts/weekly_maintenance.py --checks queries,backups,storage
"""
import sys
import os
import json
import psycopg2
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any
import subprocess

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import DatabaseConfig


class WeeklyMaintenanceChecker:
    """Weekly maintenance checker for database health"""
    
    def __init__(self):
        """Initialize maintenance checker"""
        self.conn = None
        self.report = {
            'timestamp': datetime.utcnow().isoformat(),
            'database': DatabaseConfig.SUPABASE_DB_HOST,
            'checks': {},
            'warnings': [],
            'errors': [],
            'recommendations': []
        }
    
    def connect(self):
        """Connect to database"""
        try:
            self.conn = psycopg2.connect(
                host=DatabaseConfig.SUPABASE_DB_HOST,
                port=DatabaseConfig.SUPABASE_DB_PORT,
                database=DatabaseConfig.SUPABASE_DB_NAME,
                user=DatabaseConfig.SUPABASE_DB_USER,
                password=DatabaseConfig.SUPABASE_DB_PASSWORD
            )
            self.conn.autocommit = True  # Prevent transaction issues
            return True
        except Exception as e:
            self.report['errors'].append(f"Database connection failed: {e}")
            return False
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    def check_slow_queries(self):
        """Review slow query log from past week"""
        print("\n📊 Checking Slow Queries (past 7 days)...")
        
        try:
            with self.conn.cursor() as cur:
                # Check if pg_stat_statements is available
                cur.execute("""
                    SELECT EXISTS (
                        SELECT 1 FROM pg_extension WHERE extname = 'pg_stat_statements'
                    )
                """)
                has_pg_stat = cur.fetchone()[0]
                
                if has_pg_stat:
                    # Get slow queries from pg_stat_statements
                    cur.execute("""
                        SELECT 
                            query,
                            calls,
                            ROUND(mean_exec_time::numeric, 2) as avg_time_ms,
                            ROUND(max_exec_time::numeric, 2) as max_time_ms,
                            ROUND((total_exec_time / 1000)::numeric, 2) as total_time_sec
                        FROM pg_stat_statements
                        WHERE mean_exec_time > 100
                        ORDER BY mean_exec_time DESC
                        LIMIT 10
                    """)
                    slow_queries = cur.fetchall()
                    
                    self.report['checks']['slow_queries'] = {
                        'status': 'checked',
                        'count': len(slow_queries),
                        'queries': []
                    }
                    
                    if slow_queries:
                        print(f"  ⚠️  Found {len(slow_queries)} slow queries (>100ms average)")
                        for query, calls, avg_time, max_time, total_time in slow_queries[:5]:
                            query_short = query[:80] + '...' if len(query) > 80 else query
                            print(f"    • {avg_time}ms avg, {calls} calls: {query_short}")
                            
                            self.report['checks']['slow_queries']['queries'].append({
                                'query': query[:200],
                                'calls': calls,
                                'avg_time_ms': float(avg_time),
                                'max_time_ms': float(max_time),
                                'total_time_sec': float(total_time)
                            })
                            
                            if avg_time > 500:
                                self.report['warnings'].append(
                                    f"Very slow query detected: {avg_time}ms average"
                                )
                        
                        self.report['recommendations'].append(
                            "Review slow queries and add indexes or optimize query patterns"
                        )
                    else:
                        print("  ✓ No slow queries detected (all queries <100ms)")
                else:
                    print("  ℹ️  pg_stat_statements not available, skipping detailed query analysis")
                    self.report['checks']['slow_queries'] = {
                        'status': 'unavailable',
                        'message': 'pg_stat_statements extension not installed'
                    }
        
        except Exception as e:
            print(f"  ✗ Error checking slow queries: {e}")
            self.report['errors'].append(f"Slow query check failed: {e}")
    
    def check_database_growth(self):
        """Monitor database size growth"""
        print("\n📈 Checking Database Size Growth...")
        
        try:
            with self.conn.cursor() as cur:
                # Current database size
                cur.execute("""
                    SELECT pg_database_size(current_database())
                """)
                current_size = cur.fetchone()[0]
                current_size_mb = current_size / (1024 * 1024)
                
                # Table sizes
                cur.execute("""
                    SELECT 
                        tablename,
                        pg_total_relation_size(schemaname||'.'||tablename) as total_size
                    FROM pg_tables
                    WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
                    ORDER BY total_size DESC
                    LIMIT 10
                """)
                table_sizes = cur.fetchall()
                
                # Index sizes
                cur.execute("""
                    SELECT 
                        indexname,
                        pg_relation_size(schemaname||'.'||indexname) as size
                    FROM pg_indexes
                    WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
                    ORDER BY size DESC
                    LIMIT 5
                """)
                index_sizes = cur.fetchall()
                
                print(f"  Current database size: {current_size_mb:.2f} MB")
                
                self.report['checks']['database_growth'] = {
                    'current_size_mb': round(current_size_mb, 2),
                    'tables': [],
                    'indexes': []
                }
                
                print("\n  Largest tables:")
                for table, size in table_sizes:
                    size_mb = size / (1024 * 1024)
                    print(f"    • {table}: {size_mb:.2f} MB")
                    self.report['checks']['database_growth']['tables'].append({
                        'name': table,
                        'size_mb': round(size_mb, 2)
                    })
                
                print("\n  Largest indexes:")
                for index, size in index_sizes:
                    size_mb = size / (1024 * 1024)
                    print(f"    • {index}: {size_mb:.2f} MB")
                    self.report['checks']['database_growth']['indexes'].append({
                        'name': index,
                        'size_mb': round(size_mb, 2)
                    })
                
                # Growth warning
                if current_size_mb > 1000:  # >1GB
                    self.report['warnings'].append(
                        f"Database size is {current_size_mb:.2f} MB - consider archiving old data"
                    )
                    self.report['recommendations'].append(
                        "Database growing large - review data retention policies"
                    )
                
        except Exception as e:
            print(f"  ✗ Error checking database growth: {e}")
            self.report['errors'].append(f"Database growth check failed: {e}")
    
    def check_schema_changes(self):
        """Check for recent schema changes"""
        print("\n🔧 Checking for Schema Changes...")
        
        try:
            with self.conn.cursor() as cur:
                # Check migration history (alembic_version table only has version_num)
                cur.execute("""
                    SELECT version_num
                    FROM alembic_version
                    LIMIT 1
                """)
                result = cur.fetchone()
                
                if result:
                    version = result[0]
                    
                    print(f"  Current migration: {version}")
                    print("  ℹ️  Migration timestamp not available in alembic_version")
                    
                    self.report['checks']['schema_changes'] = {
                        'current_migration': version,
                        'note': 'Migration timestamps not tracked in alembic_version'
                    }
                else:
                    print("  ℹ️  No migration history found")
                    self.report['checks']['schema_changes'] = {
                        'status': 'no_history'
                    }
        
        except Exception as e:
            print(f"  ✗ Error checking schema changes: {e}")
            self.report['errors'].append(f"Schema change check failed: {e}")
    
    def check_backup_status(self):
        """Check backup success/failure"""
        print("\n💾 Checking Backup Status...")
        
        backup_dir = Path("database/data/backups")
        
        if backup_dir.exists():
            # Find recent backups
            backups = sorted(backup_dir.glob("backup_*.sql"), key=lambda p: p.stat().st_mtime, reverse=True)
            
            if backups:
                latest_backup = backups[0]
                backup_time = datetime.fromtimestamp(latest_backup.stat().st_mtime)
                backup_age = datetime.utcnow() - backup_time
                backup_size = latest_backup.stat().st_size / (1024 * 1024)
                
                print(f"  Latest backup: {latest_backup.name}")
                print(f"  Created: {backup_age.days} days, {backup_age.seconds // 3600} hours ago")
                print(f"  Size: {backup_size:.2f} MB")
                
                self.report['checks']['backup_status'] = {
                    'latest_backup': latest_backup.name,
                    'backup_age_hours': round((backup_age.total_seconds() / 3600), 1),
                    'size_mb': round(backup_size, 2),
                    'backup_count': len(backups)
                }
                
                # Warning if backup is old
                if backup_age.days >= 2:
                    self.report['warnings'].append(
                        f"Latest backup is {backup_age.days} days old - create fresh backup"
                    )
                    self.report['recommendations'].append(
                        "Run backup script: python database/scripts/backup.py"
                    )
                else:
                    print("  ✓ Recent backup available")
            else:
                print("  ⚠️  No backups found")
                self.report['warnings'].append("No database backups found")
                self.report['recommendations'].append(
                    "Create backup: python database/scripts/backup.py"
                )
                self.report['checks']['backup_status'] = {
                    'status': 'no_backups'
                }
        else:
            print("  ⚠️  Backup directory not found")
            self.report['warnings'].append("Backup directory does not exist")
            self.report['checks']['backup_status'] = {
                'status': 'no_directory'
            }
    
    def check_storage_usage(self):
        """Check storage bucket usage"""
        print("\n📦 Checking Storage Usage...")
        
        # Note: This requires Supabase API access for storage stats
        # For now, we'll check database records
        
        try:
            with self.conn.cursor() as cur:
                # Count total scans (represents images in storage)
                cur.execute("""
                    SELECT COUNT(*), COUNT(CASE WHEN deleted_at IS NOT NULL THEN 1 END)
                    FROM scans
                """)
                total_scans, deleted_scans = cur.fetchone()
                
                # Estimate storage (assuming avg 2MB per image + 200KB thumbnail)
                estimated_storage_mb = (total_scans - deleted_scans) * 2.2
                
                print(f"  Total scans: {total_scans:,}")
                print(f"  Deleted scans: {deleted_scans:,}")
                print(f"  Active scans: {total_scans - deleted_scans:,}")
                print(f"  Estimated storage: ~{estimated_storage_mb:.0f} MB")
                
                self.report['checks']['storage_usage'] = {
                    'total_scans': total_scans,
                    'deleted_scans': deleted_scans,
                    'active_scans': total_scans - deleted_scans,
                    'estimated_storage_mb': round(estimated_storage_mb, 0)
                }
                
                # Cleanup recommendation if many deleted scans
                if deleted_scans > 100:
                    self.report['recommendations'].append(
                        f"Cleanup {deleted_scans} soft-deleted scans and storage files"
                    )
                
                # Storage warning
                if estimated_storage_mb > 10000:  # >10GB
                    self.report['warnings'].append(
                        f"Storage usage high: ~{estimated_storage_mb:.0f} MB"
                    )
                
        except Exception as e:
            print(f"  ✗ Error checking storage: {e}")
            self.report['errors'].append(f"Storage check failed: {e}")
    
    def check_query_performance(self):
        """Check query performance trends"""
        print("\n⚡ Checking Query Performance Trends...")
        
        try:
            with self.conn.cursor() as cur:
                # Check if we have recent benchmarks
                benchmark_dir = Path("database/data")
                benchmark_files = sorted(benchmark_dir.glob("benchmark_results_*.json"), reverse=True)
                
                if benchmark_files:
                    latest_benchmark = benchmark_files[0]
                    
                    with open(latest_benchmark, 'r') as f:
                        benchmark_data = json.load(f)
                    
                    benchmark_date = datetime.fromisoformat(benchmark_data['timestamp'])
                    days_ago = (datetime.utcnow() - benchmark_date).days
                    
                    print(f"  Latest benchmark: {days_ago} days ago")
                    
                    if 'queries' in benchmark_data.get('benchmarks', {}):
                        queries = benchmark_data['benchmarks']['queries']
                        avg_times = [q['avg_ms'] for q in queries]
                        overall_avg = sum(avg_times) / len(avg_times)
                        
                        print(f"  Average query time: {overall_avg:.2f}ms")
                        
                        self.report['checks']['query_performance'] = {
                            'benchmark_age_days': days_ago,
                            'average_query_time_ms': round(overall_avg, 2),
                            'query_count': len(queries)
                        }
                        
                        if overall_avg > 100:
                            self.report['warnings'].append(
                                f"Average query time ({overall_avg:.2f}ms) is high"
                            )
                            self.report['recommendations'].append(
                                "Review query optimization and consider adding indexes"
                            )
                        else:
                            print("  ✓ Query performance is good (<100ms avg)")
                        
                        if days_ago > 30:
                            self.report['recommendations'].append(
                                "Run fresh benchmark: python database/scripts/benchmark.py"
                            )
                else:
                    print("  ℹ️  No benchmark data available")
                    self.report['checks']['query_performance'] = {
                        'status': 'no_benchmarks'
                    }
                    self.report['recommendations'].append(
                        "Run performance benchmark: python database/scripts/benchmark.py"
                    )
        
        except Exception as e:
            print(f"  ✗ Error checking query performance: {e}")
            self.report['errors'].append(f"Query performance check failed: {e}")
    
    def check_connection_pool(self):
        """Check connection pool saturation"""
        print("\n🔌 Checking Connection Pool...")
        
        try:
            with self.conn.cursor() as cur:
                # Current connections
                cur.execute("""
                    SELECT 
                        COUNT(*) as total,
                        COUNT(CASE WHEN state = 'active' THEN 1 END) as active,
                        COUNT(CASE WHEN state = 'idle' THEN 1 END) as idle
                    FROM pg_stat_activity
                    WHERE datname = current_database()
                """)
                total, active, idle = cur.fetchone()
                
                # Max connections
                cur.execute("SHOW max_connections")
                max_connections = int(cur.fetchone()[0])
                
                utilization = (total / max_connections) * 100
                
                print(f"  Total connections: {total}/{max_connections} ({utilization:.1f}%)")
                print(f"  Active: {active}")
                print(f"  Idle: {idle}")
                
                self.report['checks']['connection_pool'] = {
                    'total_connections': total,
                    'active_connections': active,
                    'idle_connections': idle,
                    'max_connections': max_connections,
                    'utilization_percent': round(utilization, 1)
                }
                
                if utilization > 80:
                    self.report['warnings'].append(
                        f"Connection pool utilization high: {utilization:.1f}%"
                    )
                    self.report['recommendations'].append(
                        "Review connection pooling settings and close idle connections"
                    )
                elif utilization > 50:
                    print("  ⚠️  Moderate connection usage")
                else:
                    print("  ✓ Connection pool healthy")
        
        except Exception as e:
            print(f"  ✗ Error checking connections: {e}")
            self.report['errors'].append(f"Connection pool check failed: {e}")
    
    def generate_report(self, output_file: str = None):
        """Generate and save maintenance report"""
        if output_file is None:
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            output_file = f"database/data/maintenance_report_{timestamp}.json"
        
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(self.report, f, indent=2)
        
        print(f"\n📄 Report saved to: {output_file}")
        return output_file
    
    def print_summary(self):
        """Print summary of maintenance checks"""
        print("\n" + "="*70)
        print("WEEKLY MAINTENANCE SUMMARY")
        print("="*70)
        
        print(f"\nTimestamp: {self.report['timestamp']}")
        print(f"Database: {self.report['database']}")
        
        # Checks completed
        print(f"\n✓ Checks completed: {len(self.report['checks'])}")
        for check_name in self.report['checks'].keys():
            print(f"  • {check_name.replace('_', ' ').title()}")
        
        # Warnings
        if self.report['warnings']:
            print(f"\n⚠️  Warnings: {len(self.report['warnings'])}")
            for warning in self.report['warnings']:
                print(f"  • {warning}")
        else:
            print("\n✓ No warnings")
        
        # Errors
        if self.report['errors']:
            print(f"\n✗ Errors: {len(self.report['errors'])}")
            for error in self.report['errors']:
                print(f"  • {error}")
        else:
            print("\n✓ No errors")
        
        # Recommendations
        if self.report['recommendations']:
            print(f"\n💡 Recommendations: {len(self.report['recommendations'])}")
            for rec in self.report['recommendations']:
                print(f"  • {rec}")
        else:
            print("\n✓ No recommendations")
        
        print("\n" + "="*70)
    
    def run_all_checks(self):
        """Run all maintenance checks"""
        if not self.connect():
            print("✗ Failed to connect to database")
            return False
        
        try:
            print("\n" + "="*70)
            print("WEEKLY MAINTENANCE CHECK")
            print("="*70)
            print(f"Date: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}")
            print(f"Database: {DatabaseConfig.SUPABASE_DB_HOST}")
            
            # Run all checks
            self.check_slow_queries()
            self.check_database_growth()
            self.check_schema_changes()
            self.check_backup_status()
            self.check_storage_usage()
            self.check_query_performance()
            self.check_connection_pool()
            
            # Generate report
            self.generate_report()
            
            # Print summary
            self.print_summary()
            
            return True
        
        except Exception as e:
            print(f"\n✗ Maintenance check failed: {e}")
            return False
        
        finally:
            self.close()


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Weekly Database Maintenance Checks')
    parser.add_argument('--checks', type=str,
                       help='Comma-separated list of checks to run (queries,growth,schema,backups,storage,performance,connections)')
    parser.add_argument('--email', type=str,
                       help='Email address to send report to (requires SMTP configuration)')
    parser.add_argument('--output', type=str,
                       help='Output file for report (default: auto-generated)')
    
    args = parser.parse_args()
    
    checker = WeeklyMaintenanceChecker()
    
    # Run checks
    if args.checks:
        # Run specific checks (implement if needed)
        print("Running specific checks not yet implemented. Running all checks.")
    
    success = checker.run_all_checks()
    
    # Email report if requested
    if args.email and success:
        print(f"\n📧 Email reporting not yet configured. Report saved locally.")
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
