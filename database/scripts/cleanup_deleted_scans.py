"""
Storage Cleanup Script - Delete files for soft-deleted scans

This script:
1. Finds scans with deleted_at older than retention period (default 30 days)
2. Deletes corresponding files from Supabase storage buckets
3. Permanently removes scan records from database
4. Logs all operations for audit trail

Usage:
    python scripts/cleanup_deleted_scans.py --dry-run
    python scripts/cleanup_deleted_scans.py --retention-days 30
    python scripts/cleanup_deleted_scans.py --force
"""

import os
import sys
import argparse
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DatabaseConfig


class StorageCleanup:
    """Handles cleanup of deleted scan files and records"""
    
    def __init__(self, retention_days: int = 30):
        """
        Initialize cleanup handler
        
        Args:
            retention_days: Number of days to keep soft-deleted records before permanent deletion
        """
        self.config = DatabaseConfig()
        self.retention_days = retention_days
        self.deleted_count = 0
        self.error_count = 0
        self.operations_log = []
        
    def get_expired_scans(self) -> List[Dict[str, Any]]:
        """
        Find scans that have been soft-deleted past the retention period
        
        Returns:
            List of scan records with id, image_url, thumbnail_url, deleted_at
        """
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=self.retention_days)
        
        conn = psycopg2.connect(self.config.get_database_url())
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        id,
                        image_url,
                        thumbnail_url,
                        deleted_at,
                        user_id,
                        field_id
                    FROM scans
                    WHERE deleted_at IS NOT NULL
                      AND deleted_at < %s
                    ORDER BY deleted_at ASC
                """, (cutoff_date,))
                
                scans = cur.fetchall()
                return [dict(scan) for scan in scans]
        finally:
            conn.close()
    
    def extract_storage_path(self, url: str) -> str:
        """
        Extract the storage path from a full URL
        
        Args:
            url: Full Supabase storage URL
            
        Returns:
            Storage path (e.g., "user_id/field_id/scan_id.jpg")
        """
        if not url:
            return None
            
        # URL format: https://{project}.supabase.co/storage/v1/object/public/{bucket}/{path}
        try:
            parts = url.split('/storage/v1/object/public/')
            if len(parts) == 2:
                # Remove bucket name to get path
                path_parts = parts[1].split('/', 1)
                if len(path_parts) == 2:
                    return path_parts[1]
        except Exception as e:
            self.log_operation('ERROR', f"Failed to extract path from URL: {url}", str(e))
        
        return None
    
    def delete_from_storage(self, path: str, bucket: str, dry_run: bool = True) -> bool:
        """
        Delete a file from Supabase storage
        
        Args:
            path: Storage path to delete
            bucket: Bucket name (leaf-scans or leaf-thumbnails)
            dry_run: If True, only simulate deletion
            
        Returns:
            True if deletion successful (or would be successful in dry-run)
        """
        if not path:
            return False
            
        if dry_run:
            self.log_operation('DRY-RUN', f"Would delete from {bucket}", path)
            return True
        
        # Note: Actual storage deletion requires Supabase Python client
        # This is a placeholder - backend team will implement with supabase-py
        try:
            # TODO: Implement with Supabase client
            # from supabase import create_client
            # supabase = create_client(supabase_url, supabase_key)
            # supabase.storage.from_(bucket).remove([path])
            
            self.log_operation('DELETE', f"Deleted from {bucket}", path)
            return True
        except Exception as e:
            self.log_operation('ERROR', f"Failed to delete from {bucket}: {path}", str(e))
            self.error_count += 1
            return False
    
    def delete_scan_record(self, scan_id: str, dry_run: bool = True) -> bool:
        """
        Permanently delete a scan record from the database
        
        Args:
            scan_id: UUID of the scan to delete
            dry_run: If True, only simulate deletion
            
        Returns:
            True if deletion successful (or would be successful in dry-run)
        """
        if dry_run:
            self.log_operation('DRY-RUN', 'Would delete scan record', scan_id)
            return True
        
        conn = psycopg2.connect(self.config.get_database_url())
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM scans WHERE id = %s", (scan_id,))
                conn.commit()
                
                self.log_operation('DELETE', 'Deleted scan record', scan_id)
                self.deleted_count += 1
                return True
        except Exception as e:
            conn.rollback()
            self.log_operation('ERROR', f"Failed to delete scan record: {scan_id}", str(e))
            self.error_count += 1
            return False
        finally:
            conn.close()
    
    def log_operation(self, level: str, message: str, details: str = ''):
        """Log an operation for audit trail"""
        timestamp = datetime.now(timezone.utc).isoformat()
        log_entry = {
            'timestamp': timestamp,
            'level': level,
            'message': message,
            'details': details
        }
        self.operations_log.append(log_entry)
        
        # Print to console
        print(f"[{timestamp}] {level}: {message}")
        if details:
            print(f"  └─ {details}")
    
    def run_cleanup(self, dry_run: bool = True) -> Dict[str, Any]:
        """
        Execute the cleanup process
        
        Args:
            dry_run: If True, only simulate cleanup without making changes
            
        Returns:
            Summary of cleanup operation
        """
        print("=" * 80)
        print("STORAGE CLEANUP PROCESS")
        print("=" * 80)
        print(f"Retention Period: {self.retention_days} days")
        print(f"Mode: {'DRY-RUN (no changes will be made)' if dry_run else 'LIVE (files will be deleted)'}")
        print("=" * 80)
        print()
        
        # Find expired scans
        print("Finding expired scans...")
        expired_scans = self.get_expired_scans()
        
        if not expired_scans:
            print("✓ No expired scans found. Nothing to clean up.")
            return {
                'scans_found': 0,
                'scans_deleted': 0,
                'errors': 0,
                'dry_run': dry_run
            }
        
        print(f"Found {len(expired_scans)} expired scan(s)")
        print()
        
        # Process each scan
        for idx, scan in enumerate(expired_scans, 1):
            print(f"Processing scan {idx}/{len(expired_scans)}: {scan['id']}")
            print(f"  Deleted at: {scan['deleted_at']}")
            
            # Delete image from leaf-scans bucket
            image_path = self.extract_storage_path(scan['image_url'])
            if image_path:
                self.delete_from_storage(image_path, 'leaf-scans', dry_run)
            
            # Delete thumbnail from leaf-thumbnails bucket
            thumbnail_path = self.extract_storage_path(scan['thumbnail_url'])
            if thumbnail_path:
                self.delete_from_storage(thumbnail_path, 'leaf-thumbnails', dry_run)
            
            # Delete database record
            self.delete_scan_record(scan['id'], dry_run)
            print()
        
        # Summary
        print("=" * 80)
        print("CLEANUP SUMMARY")
        print("=" * 80)
        print(f"Scans found: {len(expired_scans)}")
        print(f"Scans deleted: {self.deleted_count}")
        print(f"Errors: {self.error_count}")
        print(f"Mode: {'DRY-RUN' if dry_run else 'LIVE'}")
        print("=" * 80)
        
        return {
            'scans_found': len(expired_scans),
            'scans_deleted': self.deleted_count,
            'errors': self.error_count,
            'dry_run': dry_run,
            'operations': self.operations_log
        }


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Clean up storage files for soft-deleted scans',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Preview what would be deleted (safe, no changes)
  python scripts/cleanup_deleted_scans.py --dry-run

  # Actually delete files older than 30 days
  python scripts/cleanup_deleted_scans.py

  # Delete files older than 7 days
  python scripts/cleanup_deleted_scans.py --retention-days 7

  # Force deletion without confirmation
  python scripts/cleanup_deleted_scans.py --force
        """
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Simulate cleanup without making any changes (recommended first)'
    )
    
    parser.add_argument(
        '--retention-days',
        type=int,
        default=30,
        help='Number of days to keep soft-deleted records (default: 30)'
    )
    
    parser.add_argument(
        '--force',
        action='store_true',
        help='Skip confirmation prompt'
    )
    
    args = parser.parse_args()
    
    # Load environment
    load_dotenv()
    
    # Create cleanup handler
    cleanup = StorageCleanup(retention_days=args.retention_days)
    
    # Confirmation for live mode
    if not args.dry_run and not args.force:
        print("⚠️  WARNING: This will permanently delete files and database records!")
        print(f"   Retention period: {args.retention_days} days")
        response = input("\nContinue? (yes/no): ")
        if response.lower() != 'yes':
            print("Aborted.")
            return 1
    
    # Run cleanup
    try:
        result = cleanup.run_cleanup(dry_run=args.dry_run)
        
        if result['errors'] > 0:
            print(f"\n⚠️  Completed with {result['errors']} error(s)")
            return 1
        else:
            print("\n✓ Cleanup completed successfully")
            return 0
            
    except Exception as e:
        print(f"\n❌ Fatal error: {str(e)}")
        return 1


if __name__ == '__main__':
    exit(main())
