"""
Database Backup Script
Creates SQL dumps of the database for disaster recovery

Usage:
    python scripts/backup.py --output backups/
    python scripts/backup.py --output backups/ --tables fields scans
    python scripts/backup.py --schema-only
    python scripts/backup.py --data-only
"""

import sys
import os
import argparse
import subprocess
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

sys.path.append(str(Path(__file__).parent.parent))

from config import DatabaseConfig


class DatabaseBackup:
    """Database backup operations"""
    
    def __init__(self):
        self.config = DatabaseConfig()
        self.db_url = self.config.get_database_url().replace('postgresql+psycopg2://', 'postgresql://')
        
        # Parse database URL
        parsed = urlparse(self.db_url)
        self.host = parsed.hostname
        self.port = parsed.port or 5432
        self.user = parsed.username
        self.password = parsed.password
        self.database = parsed.path.lstrip('/')
        
        # Set password environment variable for pg_dump
        os.environ['PGPASSWORD'] = self.password
    
    def create_backup(self, output_dir, schema_only=False, data_only=False, tables=None):
        """
        Create database backup
        
        Args:
            output_dir: Directory to save backup file
            schema_only: Only backup schema (no data)
            data_only: Only backup data (no schema)
            tables: List of specific tables to backup
        """
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if schema_only:
            filename = f'schema_{timestamp}.sql'
        elif data_only:
            filename = f'data_{timestamp}.sql'
        elif tables:
            filename = f'backup_{"-".join(tables)}_{timestamp}.sql'
        else:
            filename = f'backup_{timestamp}.sql'
        
        output_file = output_path / filename
        
        print(f"\n{'='*70}")
        print("DATABASE BACKUP")
        print(f"{'='*70}")
        print(f"Host: {self.host}")
        print(f"Database: {self.database}")
        print(f"Output: {output_file}")
        print(f"{'='*70}\n")
        
        # Build pg_dump command
        cmd = [
            'pg_dump',
            '-h', self.host,
            '-p', str(self.port),
            '-U', self.user,
            '-d', self.database,
            '-F', 'p',  # Plain text format
            '--no-owner',  # Don't include ownership commands
            '--no-privileges',  # Don't include privilege commands (we have RLS)
            '--clean',  # Include DROP commands
            '--if-exists',  # Use IF EXISTS with DROP commands
            '-f', str(output_file)
        ]
        
        # Add options
        if schema_only:
            cmd.append('--schema-only')
            print("Mode: Schema only (no data)")
        elif data_only:
            cmd.append('--data-only')
            print("Mode: Data only (no schema)")
        else:
            print("Mode: Full backup (schema + data)")
        
        # Add specific tables
        if tables:
            for table in tables:
                cmd.extend(['-t', table])
            print(f"Tables: {', '.join(tables)}")
        else:
            print("Tables: All tables")
        
        print(f"\nStarting backup...")
        start_time = datetime.now()
        
        try:
            # Run pg_dump
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            
            duration = (datetime.now() - start_time).total_seconds()
            file_size = output_file.stat().st_size
            
            print(f"\n✓ Backup completed successfully")
            print(f"  Duration: {duration:.2f}s")
            print(f"  File size: {self._format_size(file_size)}")
            print(f"  Location: {output_file}")
            
            # Show backup contents summary
            self._show_backup_summary(output_file)
            
            return str(output_file)
            
        except subprocess.CalledProcessError as e:
            print(f"\n✗ Backup failed")
            print(f"  Error: {e.stderr}")
            return None
        
        except FileNotFoundError:
            print(f"\n✗ pg_dump not found")
            print("  Please ensure PostgreSQL client tools are installed:")
            print("  - Windows: Download from https://www.postgresql.org/download/windows/")
            print("  - macOS: brew install postgresql")
            print("  - Linux: sudo apt-get install postgresql-client")
            return None
    
    def _format_size(self, size_bytes):
        """Format bytes to human readable size"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"
    
    def _show_backup_summary(self, backup_file):
        """Show summary of backup contents"""
        try:
            with open(backup_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Count key elements
            tables = content.count('CREATE TABLE')
            indexes = content.count('CREATE INDEX')
            functions = content.count('CREATE FUNCTION')
            policies = content.count('CREATE POLICY')
            inserts = content.count('INSERT INTO')
            
            print(f"\n  Backup contents:")
            print(f"    Tables: {tables}")
            print(f"    Indexes: {indexes}")
            print(f"    Functions: {functions}")
            print(f"    RLS Policies: {policies}")
            if inserts > 0:
                print(f"    Data rows: ~{inserts}")
            
        except Exception as e:
            print(f"\n  (Could not analyze backup file: {e})")
    
    def list_backups(self, backup_dir):
        """List available backups"""
        backup_path = Path(backup_dir)
        
        if not backup_path.exists():
            print(f"\n✗ Backup directory not found: {backup_dir}")
            return
        
        backups = sorted(backup_path.glob('*.sql'), key=lambda p: p.stat().st_mtime, reverse=True)
        
        if not backups:
            print(f"\n✗ No backups found in: {backup_dir}")
            return
        
        print(f"\n{'='*70}")
        print(f"AVAILABLE BACKUPS")
        print(f"{'='*70}")
        print(f"Directory: {backup_dir}\n")
        
        for backup in backups:
            stat = backup.stat()
            size = self._format_size(stat.st_size)
            mtime = datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
            
            print(f"  {backup.name}")
            print(f"    Size: {size}")
            print(f"    Created: {mtime}")
            print()
    
    def verify_backup(self, backup_file):
        """Verify backup file integrity"""
        print(f"\n{'='*70}")
        print("BACKUP VERIFICATION")
        print(f"{'='*70}")
        print(f"File: {backup_file}\n")
        
        try:
            with open(backup_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Check for required elements
            checks = {
                'Has CREATE TABLE': 'CREATE TABLE' in content,
                'Has CREATE INDEX': 'CREATE INDEX' in content,
                'Has RLS policies': 'CREATE POLICY' in content,
                'Has user_id column': 'user_id' in content,
                'Has deleted_at column': 'deleted_at' in content,
                'Has PostGIS': 'geometry' in content or 'geography' in content,
                'No syntax errors (basic)': content.count('(') == content.count(')'),
            }
            
            all_passed = True
            for check, passed in checks.items():
                status = '✓' if passed else '✗'
                print(f"  {status} {check}")
                if not passed:
                    all_passed = False
            
            if all_passed:
                print(f"\n✓ Backup verification passed")
            else:
                print(f"\n⚠ Backup verification had warnings")
            
            return all_passed
            
        except Exception as e:
            print(f"✗ Verification failed: {e}")
            return False
    
    def restore_info(self):
        """Show information about restoring backups"""
        print(f"\n{'='*70}")
        print("BACKUP RESTORE INFORMATION")
        print(f"{'='*70}\n")
        
        print("To restore a backup, use psql:")
        print()
        print("  # Restore full backup")
        print(f"  psql \"{self.db_url}\" < backups/backup_YYYYMMDD_HHMMSS.sql")
        print()
        print("  # Or with individual connection parameters")
        print(f"  psql -h {self.host} -p {self.port} -U {self.user} -d {self.database} < backup.sql")
        print()
        print("⚠️  WARNING:")
        print("  - Restore will DROP existing tables (if --clean was used)")
        print("  - Always test restore on a separate database first")
        print("  - Ensure you have a recent backup before restoring")
        print()
        print("For production restores, see: database/DISASTER_RECOVERY.md")
        print()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Database backup operations',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Full backup
  python scripts/backup.py --output backups/

  # Schema only
  python scripts/backup.py --output backups/ --schema-only

  # Data only
  python scripts/backup.py --output backups/ --data-only

  # Specific tables
  python scripts/backup.py --output backups/ --tables fields scans

  # List backups
  python scripts/backup.py --list backups/

  # Verify backup
  python scripts/backup.py --verify backups/backup_20260213_120000.sql

  # Show restore info
  python scripts/backup.py --restore-info
        """
    )
    
    parser.add_argument('--output', help='Output directory for backup files')
    parser.add_argument('--schema-only', action='store_true', help='Backup schema only (no data)')
    parser.add_argument('--data-only', action='store_true', help='Backup data only (no schema)')
    parser.add_argument('--tables', nargs='+', help='Specific tables to backup')
    parser.add_argument('--list', metavar='DIR', help='List available backups in directory')
    parser.add_argument('--verify', metavar='FILE', help='Verify backup file integrity')
    parser.add_argument('--restore-info', action='store_true', help='Show restore instructions')
    
    args = parser.parse_args()
    
    backup = DatabaseBackup()
    
    try:
        if args.list:
            backup.list_backups(args.list)
        
        elif args.verify:
            backup.verify_backup(args.verify)
        
        elif args.restore_info:
            backup.restore_info()
        
        elif args.output:
            result = backup.create_backup(
                output_dir=args.output,
                schema_only=args.schema_only,
                data_only=args.data_only,
                tables=args.tables
            )
            
            if result:
                print("\n" + "="*70)
                print("NEXT STEPS")
                print("="*70)
                print(f"1. Verify backup: python scripts/backup.py --verify {result}")
                print(f"2. Test restore on non-production database")
                print(f"3. Store backup securely")
                print(f"4. Document backup in disaster recovery log")
                return 0
            else:
                return 1
        
        else:
            parser.print_help()
        
        return 0
        
    except Exception as e:
        print(f"\n✗ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    exit(main())
