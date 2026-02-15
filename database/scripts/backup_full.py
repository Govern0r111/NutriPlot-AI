"""
Full Database Backup Script

Creates a complete backup of the database (schema + data).
Essential for disaster recovery and production backups.

Usage:
    python scripts/backup_full.py
    python scripts/backup_full.py --output-dir D:/backups
    python scripts/backup_full.py --compress
"""

import os
import sys
import subprocess
import argparse
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DatabaseConfig


def backup_full(output_dir: str = None, compress: bool = False) -> str:
    """
    Create a full database backup (schema + data)
    
    Args:
        output_dir: Directory to save backup file
        compress: Whether to compress the output
        
    Returns:
        Path to the created backup file
    """
    # Load environment
    load_dotenv()
    config = DatabaseConfig()
    
    # Create backups directory
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'backups', 'full')
    
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Generate filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    if compress:
        filename = f'full_{timestamp}.dump'  # Custom format (compressed)
    else:
        filename = f'full_{timestamp}.sql'   # Plain SQL
    
    filepath = os.path.join(output_dir, filename)
    
    # Extract connection details from database URL
    db_url = config.get_database_url()
    
    # Parse URL
    import re
    pattern = r'postgresql://([^:]+):([^@]+)@([^:]+):(\d+)/(.+)'
    match = re.match(pattern, db_url)
    
    if not match:
        raise ValueError("Could not parse database URL")
    
    user, password, host, port, database = match.groups()
    
    # Build pg_dump command
    cmd = [
        'pg_dump',
        '-h', host,
        '-p', port,
        '-U', user,
        '-d', database,
        '--no-owner',     # Don't output commands to set ownership
        '--no-acl',       # Don't output commands to set access privileges
        '-v',             # Verbose output
    ]
    
    if compress:
        cmd.extend(['-Fc', '-f', filepath])  # Custom compressed format
    else:
        cmd.extend(['-f', filepath])  # Plain SQL format
    
    # Set password environment variable
    env = os.environ.copy()
    env['PGPASSWORD'] = password
    
    print("=" * 80)
    print("FULL DATABASE BACKUP")
    print("=" * 80)
    print(f"Database: {host}")
    print(f"Output: {filepath}")
    print(f"Format: {'Compressed (custom)' if compress else 'Plain SQL'}")
    print("=" * 80)
    print()
    print("Creating backup (this may take a few minutes)...")
    print()
    
    try:
        # Run pg_dump
        result = subprocess.run(
            cmd,
            env=env,
            capture_output=True,
            text=True,
            check=True
        )
        
        # Check file was created
        if not os.path.exists(filepath):
            raise Exception("Backup file was not created")
        
        file_size = os.path.getsize(filepath)
        file_size_mb = file_size / (1024 * 1024)
        
        print()
        print("=" * 80)
        print("✓ Full backup created successfully")
        print("=" * 80)
        print(f"Location: {filepath}")
        print(f"Size: {file_size_mb:.2f} MB")
        print()
        print("Backup includes:")
        print("  • All tables (fields, scans)")
        print("  • All indexes")
        print("  • All functions and triggers")
        print("  • All RLS policies")
        print("  • PostGIS extension setup")
        print("  • All data")
        print()
        print("To restore this backup:")
        if compress:
            print(f"  pg_restore -h [host] -U postgres -d postgres -v {filepath}")
        else:
            print(f"  psql -h [host] -U postgres -d postgres -f {filepath}")
        print("=" * 80)
        
        return filepath
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Backup failed: {e}")
        print(f"Error output: {e.stderr}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Create a full backup of the database (schema + data)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage (saves to ./backups/full/)
  python scripts/backup_full.py

  # Custom output directory
  python scripts/backup_full.py --output-dir D:/backups

  # Compressed backup (recommended for production)
  python scripts/backup_full.py --compress
        """
    )
    
    parser.add_argument(
        '--output-dir',
        type=str,
        help='Directory to save backup file (default: ./backups/full/)'
    )
    
    parser.add_argument(
        '--compress',
        action='store_true',
        help='Compress the backup file (pg_dump custom format)'
    )
    
    args = parser.parse_args()
    
    try:
        backup_full(
            output_dir=args.output_dir,
            compress=args.compress
        )
        return 0
    except Exception as e:
        print(f"Fatal error: {e}")
        return 1


if __name__ == '__main__':
    exit(main())
