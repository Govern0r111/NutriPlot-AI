"""
Database Restore Script

Restores a database backup created by backup_schema.py or backup_full.py

⚠️  WARNING: This will overwrite existing data! Use with caution.

Usage:
    python scripts/restore_backup.py --file backups/full/full_20260212_143000.sql
    python scripts/restore_backup.py --file backups/full/full_20260212_143000.dump
    python scripts/restore_backup.py --file backup.sql --dry-run
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DatabaseConfig


def restore_backup(backup_file: str, dry_run: bool = False) -> bool:
    """
    Restore a database backup
    
    Args:
        backup_file: Path to backup file (.sql or .dump)
        dry_run: If True, only validate without restoring
        
    Returns:
        True if restore successful
    """
    # Load environment
    load_dotenv()
    config = DatabaseConfig()
    
    # Validate backup file exists
    if not os.path.exists(backup_file):
        print(f"❌ Backup file not found: {backup_file}")
        return False
    
    file_size = os.path.getsize(backup_file)
    file_size_mb = file_size / (1024 * 1024)
    
    # Determine file type
    file_ext = Path(backup_file).suffix.lower()
    is_compressed = file_ext in ['.dump', '.backup']
    is_sql = file_ext == '.sql'
    
    if not is_compressed and not is_sql:
        print(f"❌ Unknown backup file format: {file_ext}")
        print("   Expected: .sql (plain SQL) or .dump (compressed)")
        return False
    
    # Extract connection details
    db_url = config.get_database_url()
    
    # Parse URL
    import re
    pattern = r'postgresql://([^:]+):([^@]+)@([^:]+):(\d+)/(.+)'
    match = re.match(pattern, db_url)
    
    if not match:
        raise ValueError("Could not parse database URL")
    
    user, password, host, port, database = match.groups()
    
    print("=" * 80)
    print("DATABASE RESTORE")
    print("=" * 80)
    print(f"Backup file: {backup_file}")
    print(f"File size: {file_size_mb:.2f} MB")
    print(f"File type: {'Compressed dump' if is_compressed else 'Plain SQL'}")
    print(f"Target database: {host}")
    print(f"Mode: {'DRY-RUN (validation only)' if dry_run else 'LIVE (will modify database)'}")
    print("=" * 80)
    print()
    
    if dry_run:
        print("✓ Dry-run mode: Backup file validated successfully")
        print("  To actually restore, run without --dry-run flag")
        return True
    
    # Warning
    print("⚠️  WARNING: This will OVERWRITE existing data in the database!")
    print()
    response = input("Are you sure you want to continue? (type 'yes' to proceed): ")
    
    if response.lower() != 'yes':
        print("Restore cancelled.")
        return False
    
    print()
    print("Starting restore...")
    print()
    
    # Set password environment variable
    env = os.environ.copy()
    env['PGPASSWORD'] = password
    
    try:
        if is_compressed:
            # Use pg_restore for compressed dumps
            cmd = [
                'pg_restore',
                '-h', host,
                '-p', port,
                '-U', user,
                '-d', database,
                '-v',           # Verbose
                '--clean',      # Drop objects before recreating
                '--if-exists',  # Use IF EXISTS when dropping
                backup_file
            ]
        else:
            # Use psql for SQL files
            cmd = [
                'psql',
                '-h', host,
                '-p', port,
                '-U', user,
                '-d', database,
                '-f', backup_file
            ]
        
        # Run restore command
        result = subprocess.run(
            cmd,
            env=env,
            capture_output=True,
            text=True
        )
        
        # Check result
        if result.returncode == 0:
            print()
            print("=" * 80)
            print("✓ Restore completed successfully")
            print("=" * 80)
            print()
            print("Recommended next steps:")
            print("  1. Run health check: python scripts/health_check.py")
            print("  2. Verify data integrity: python scripts/validate_database.py")
            print("  3. Check table counts match expected values")
            print("=" * 80)
            return True
        else:
            print()
            print("❌ Restore completed with warnings or errors")
            print()
            print("Output:")
            print(result.stdout)
            if result.stderr:
                print()
                print("Errors:")
                print(result.stderr)
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Restore failed: {e}")
        print(f"Error output: {e.stderr}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Restore a database backup',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Validate backup file (dry-run, safe)
  python scripts/restore_backup.py --file backups/full/full_20260212_143000.sql --dry-run

  # Restore from plain SQL backup
  python scripts/restore_backup.py --file backups/full/full_20260212_143000.sql

  # Restore from compressed backup
  python scripts/restore_backup.py --file backups/full/full_20260212_143000.dump

⚠️  WARNING: This will overwrite existing data!
        """
    )
    
    parser.add_argument(
        '--file',
        type=str,
        required=True,
        help='Path to backup file (.sql or .dump)'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Validate backup file without restoring (safe)'
    )
    
    args = parser.parse_args()
    
    success = restore_backup(
        backup_file=args.file,
        dry_run=args.dry_run
    )
    
    return 0 if success else 1


if __name__ == '__main__':
    exit(main())
