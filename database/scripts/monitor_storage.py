"""
Storage Monitoring Script

Monitors Supabase storage buckets:
- Bucket sizes
- File counts  
- Storage quota usage
- Cost estimation

Note: This is a placeholder. Full implementation requires Supabase Python client.

Usage:
    python scripts/monitor_storage.py
    python scripts/monitor_storage.py --bucket-sizes
    python scripts/monitor_storage.py --costs
"""

import os
import sys
import argparse
from datetime import datetime
from typing import Dict, Any
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DatabaseConfig


class StorageMonitor:
    """Monitor Supabase storage buckets"""
    
    def __init__(self):
        """Initialize monitor"""
        self.config = DatabaseConfig()
        
    def get_connection(self):
        """Get database connection"""
        db_url = self.config.get_database_url().replace('postgresql+psycopg2://', 'postgresql://')
        return psycopg2.connect(db_url)
    
    def get_file_counts(self) -> Dict[str, int]:
        """
        Get count of files referenced in database
        
        Returns:
            File counts by type
        """
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        COUNT(*) as total_scans,
                        COUNT(image_url) as images,
                        COUNT(thumbnail_url) as thumbnails,
                        COUNT(*) FILTER (WHERE deleted_at IS NOT NULL) as deleted
                    FROM scans
                """)
                
                return dict(cur.fetchone())
        finally:
            conn.close()
    
    def estimate_storage_size(self, file_counts: Dict[str, int]) -> Dict[str, Any]:
        """
        Estimate storage usage based on file counts
        
        Args:
            file_counts: File count statistics
            
        Returns:
            Storage size estimates
        """
        # Average file sizes (in MB)
        AVG_IMAGE_SIZE_MB = 3.5
        AVG_THUMBNAIL_SIZE_MB = 0.3
        
        images_mb = file_counts['images'] * AVG_IMAGE_SIZE_MB
        thumbnails_mb = file_counts['thumbnails'] * AVG_THUMBNAIL_SIZE_MB
        total_mb = images_mb + thumbnails_mb
        
        return {
            'leaf_scans': {
                'count': file_counts['images'],
                'size_mb': round(images_mb, 2),
                'size_gb': round(images_mb / 1024, 2)
            },
            'leaf_thumbnails': {
                'count': file_counts['thumbnails'],
                'size_mb': round(thumbnails_mb, 2),
                'size_gb': round(thumbnails_mb / 1024, 2)
            },
            'total': {
                'size_mb': round(total_mb, 2),
                'size_gb': round(total_mb / 1024, 2)
            }
        }
    
    def estimate_costs(self, storage_gb: float, bandwidth_gb: float = 0) -> Dict[str, Any]:
        """
        Estimate monthly storage costs
        
        Args:
            storage_gb: Total storage in GB
            bandwidth_gb: Monthly bandwidth in GB
            
        Returns:
            Cost breakdown
        """
        # Pro tier pricing
        BASE_COST = 25.00  # Includes 100 GB storage, 200 GB bandwidth
        STORAGE_COST_PER_GB = 0.021
        BANDWIDTH_COST_PER_GB = 0.09
        
        INCLUDED_STORAGE = 100
        INCLUDED_BANDWIDTH = 200
        
        # Calculate overages
        storage_overage = max(0, storage_gb - INCLUDED_STORAGE)
        bandwidth_overage = max(0, bandwidth_gb - INCLUDED_BANDWIDTH)
        
        storage_cost = BASE_COST + (storage_overage * STORAGE_COST_PER_GB)
        bandwidth_cost = bandwidth_overage * BANDWIDTH_COST_PER_GB
        total_cost = storage_cost + bandwidth_cost
        
        return {
            'base_cost': BASE_COST,
            'storage_gb': storage_gb,
            'storage_overage_gb': round(storage_overage, 2),
            'storage_cost': round(storage_cost, 2),
            'bandwidth_gb': bandwidth_gb,
            'bandwidth_overage_gb': round(bandwidth_overage, 2),
            'bandwidth_cost': round(bandwidth_cost, 2),
            'total_monthly_cost': round(total_cost, 2)
        }
    
    def print_report(self):
        """Print storage monitoring report"""
        print("=" * 80)
        print("STORAGE MONITORING REPORT")
        print("=" * 80)
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)
        print()
        
        # File counts
        print("FILE COUNTS")
        print("-" * 80)
        try:
            counts = self.get_file_counts()
            print(f"Total scans: {counts['total_scans']}")
            print(f"  Active: {counts['total_scans'] - counts['deleted']}")
            print(f"  Deleted: {counts['deleted']}")
            print(f"Images: {counts['images']}")
            print(f"Thumbnails: {counts['thumbnails']}")
        except Exception as e:
            print(f"❌ Error getting file counts: {e}")
            counts = {'images': 0, 'thumbnails': 0}
        print()
        
        # Storage estimates
        print("STORAGE SIZE ESTIMATES")
        print("-" * 80)
        print("Note: Estimates based on average file sizes")
        print()
        
        try:
            sizes = self.estimate_storage_size(counts)
            
            print(f"leaf-scans bucket:")
            print(f"  Files: {sizes['leaf_scans']['count']:,}")
            print(f"  Size: {sizes['leaf_scans']['size_gb']:.2f} GB")
            print()
            
            print(f"leaf-thumbnails bucket:")
            print(f"  Files: {sizes['leaf_thumbnails']['count']:,}")
            print(f"  Size: {sizes['leaf_thumbnails']['size_gb']:.2f} GB")
            print()
            
            print(f"Total storage: {sizes['total']['size_gb']:.2f} GB")
            
            # Warning thresholds
            if sizes['total']['size_gb'] > 80:
                print("⚠️  WARNING: Storage approaching 100 GB (Pro tier base limit)")
            elif sizes['total']['size_gb'] > 0.8:  # 800 MB
                print("⚠️  WARNING: Storage approaching 1 GB (Free tier limit)")
            else:
                print("✓ Storage usage healthy")
        except Exception as e:
            print(f"❌ Error estimating storage: {e}")
            sizes = {'total': {'size_gb': 0}}
        print()
        
        # Cost estimates
        print("COST ESTIMATES (Pro Tier)")
        print("-" * 80)
        try:
            costs = self.estimate_costs(
                storage_gb=sizes['total']['size_gb'],
                bandwidth_gb=50  # Estimated monthly bandwidth
            )
            
            print(f"Base cost: ${costs['base_cost']:.2f}/month")
            print(f"  (Includes 100 GB storage, 200 GB bandwidth)")
            print()
            
            print(f"Storage:")
            print(f"  Used: {costs['storage_gb']:.2f} GB")
            if costs['storage_overage_gb'] > 0:
                print(f"  Overage: {costs['storage_overage_gb']:.2f} GB × $0.021 = ${costs['storage_overage_gb'] * 0.021:.2f}")
            print(f"  Cost: ${costs['storage_cost']:.2f}")
            print()
            
            print(f"Bandwidth:")
            print(f"  Used: {costs['bandwidth_gb']:.2f} GB")
            if costs['bandwidth_overage_gb'] > 0:
                print(f"  Overage: {costs['bandwidth_overage_gb']:.2f} GB × $0.09 = ${costs['bandwidth_cost']:.2f}")
            print(f"  Cost: ${costs['bandwidth_cost']:.2f}")
            print()
            
            print(f"Total estimated cost: ${costs['total_monthly_cost']:.2f}/month")
        except Exception as e:
            print(f"❌ Error calculating costs: {e}")
        print()
        
        # Recommendations
        print("RECOMMENDATIONS")
        print("-" * 80)
        print("• Monitor storage growth weekly")
        print("• Run cleanup script for deleted scans")
        print("• Review Supabase dashboard for actual usage")
        print("• Consider image compression for large files")
        print("• Enable PITR backups for production (Pro tier)")
        print()
        
        print("=" * 80)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Monitor Supabase storage buckets',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Full storage report
  python scripts/monitor_storage.py

  # Quick file count check
  python scripts/monitor_storage.py --bucket-sizes

  # Cost estimates
  python scripts/monitor_storage.py --costs

Note: For accurate storage metrics, check Supabase Dashboard → Storage
      This script provides estimates based on database records.
        """
    )
    
    parser.add_argument(
        '--bucket-sizes',
        action='store_true',
        help='Show bucket sizes only'
    )
    
    parser.add_argument(
        '--costs',
        action='store_true',
        help='Show cost estimates only'
    )
    
    args = parser.parse_args()
    
    # Load environment
    load_dotenv()
    
    # Create monitor
    monitor = StorageMonitor()
    
    try:
        if args.bucket_sizes or args.costs:
            counts = monitor.get_file_counts()
            sizes = monitor.estimate_storage_size(counts)
            
            if args.bucket_sizes:
                print(f"leaf-scans: {sizes['leaf_scans']['size_gb']:.2f} GB ({sizes['leaf_scans']['count']} files)")
                print(f"leaf-thumbnails: {sizes['leaf_thumbnails']['size_gb']:.2f} GB ({sizes['leaf_thumbnails']['count']} files)")
                print(f"Total: {sizes['total']['size_gb']:.2f} GB")
            
            if args.costs:
                costs = monitor.estimate_costs(sizes['total']['size_gb'], bandwidth_gb=50)
                print(f"Estimated monthly cost: ${costs['total_monthly_cost']:.2f}")
        else:
            monitor.print_report()
        
        return 0
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1


if __name__ == '__main__':
    exit(main())
