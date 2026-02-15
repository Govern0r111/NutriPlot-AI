"""
Data Export Script
Export database data to CSV/JSON files for backup or migration

Supports:
- Fields export to CSV/JSON
- Scans export to CSV/JSON
- Filtered exports (by user, date range)
- GeoJSON export for spatial data

Usage:
    python scripts/export_data.py --type fields --format csv --output data/fields.csv
    python scripts/export_data.py --type scans --format json --output data/scans.json
    python scripts/export_data.py --type fields --format geojson --output data/fields.geojson
    python scripts/export_data.py --type scans --user-id UUID --output data/my_scans.csv
"""

import sys
import os
import csv
import json
import argparse
from datetime import datetime, timezone
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

import psycopg2
from psycopg2.extras import RealDictCursor
from config import DatabaseConfig


class DataExporter:
    """Export data to CSV/JSON files"""
    
    def __init__(self):
        self.config = DatabaseConfig()
        
    def get_connection(self):
        """Get database connection"""
        db_url = self.config.get_database_url().replace('postgresql+psycopg2://', 'postgresql://')
        return psycopg2.connect(db_url)
    
    def export_fields_csv(self, output_file, user_id=None):
        """Export fields to CSV"""
        print(f"\n{'='*70}")
        print(f"EXPORTING FIELDS TO CSV")
        print(f"{'='*70}")
        
        conn = self.get_connection()
        
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                query = """
                    SELECT 
                        id,
                        user_id,
                        name,
                        crop_type,
                        soil_type,
                        ST_AsText(boundary) as boundary_wkt,
                        area_acres,
                        area_hectares,
                        created_at,
                        updated_at
                    FROM fields
                    WHERE deleted_at IS NULL
                """
                
                if user_id:
                    query += " AND user_id = %s"
                    cur.execute(query, (user_id,))
                else:
                    cur.execute(query)
                
                fields = cur.fetchall()
                
                if not fields:
                    print("✗ No fields found to export")
                    return 0
                
                # Write to CSV
                with open(output_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=fields[0].keys())
                    writer.writeheader()
                    writer.writerows(fields)
                
                print(f"✓ Exported {len(fields)} fields to {output_file}")
                return len(fields)
                
        except Exception as e:
            print(f"✗ Error exporting fields: {e}")
            return 0
        finally:
            conn.close()
    
    def export_fields_json(self, output_file, user_id=None):
        """Export fields to JSON"""
        print(f"\n{'='*70}")
        print(f"EXPORTING FIELDS TO JSON")
        print(f"{'='*70}")
        
        conn = self.get_connection()
        
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                query = """
                    SELECT 
                        id,
                        user_id,
                        name,
                        crop_type,
                        soil_type,
                        ST_AsGeoJSON(boundary)::json as boundary,
                        area_acres,
                        area_hectares,
                        created_at,
                        updated_at
                    FROM fields
                    WHERE deleted_at IS NULL
                """
                
                if user_id:
                    query += " AND user_id = %s"
                    cur.execute(query, (user_id,))
                else:
                    cur.execute(query)
                
                fields = cur.fetchall()
                
                if not fields:
                    print("✗ No fields found to export")
                    return 0
                
                # Convert to JSON-serializable format
                output = []
                for field in fields:
                    output.append({
                        'id': field['id'],
                        'user_id': field['user_id'],
                        'name': field['name'],
                        'crop_type': field['crop_type'],
                        'soil_type': field['soil_type'],
                        'boundary': field['boundary'],
                        'area_acres': float(field['area_acres']) if field['area_acres'] else None,
                        'area_hectares': float(field['area_hectares']) if field['area_hectares'] else None,
                        'created_at': field['created_at'].isoformat() if field['created_at'] else None,
                        'updated_at': field['updated_at'].isoformat() if field['updated_at'] else None
                    })
                
                # Write to JSON
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(output, f, indent=2)
                
                print(f"✓ Exported {len(fields)} fields to {output_file}")
                return len(fields)
                
        except Exception as e:
            print(f"✗ Error exporting fields: {e}")
            return 0
        finally:
            conn.close()
    
    def export_fields_geojson(self, output_file, user_id=None):
        """Export fields to GeoJSON FeatureCollection"""
        print(f"\n{'='*70}")
        print(f"EXPORTING FIELDS TO GEOJSON")
        print(f"{'='*70}")
        
        conn = self.get_connection()
        
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                query = """
                    SELECT 
                        id,
                        user_id,
                        name,
                        crop_type,
                        soil_type,
                        ST_AsGeoJSON(boundary)::json as geometry,
                        area_acres,
                        area_hectares,
                        created_at,
                        updated_at
                    FROM fields
                    WHERE deleted_at IS NULL
                """
                
                if user_id:
                    query += " AND user_id = %s"
                    cur.execute(query, (user_id,))
                else:
                    cur.execute(query)
                
                fields = cur.fetchall()
                
                if not fields:
                    print("✗ No fields found to export")
                    return 0
                
                # Build GeoJSON FeatureCollection
                features = []
                for field in fields:
                    features.append({
                        'type': 'Feature',
                        'id': field['id'],
                        'geometry': field['geometry'],
                        'properties': {
                            'user_id': field['user_id'],
                            'name': field['name'],
                            'crop_type': field['crop_type'],
                            'soil_type': field['soil_type'],
                            'area_acres': float(field['area_acres']) if field['area_acres'] else None,
                            'area_hectares': float(field['area_hectares']) if field['area_hectares'] else None,
                            'created_at': field['created_at'].isoformat() if field['created_at'] else None,
                            'updated_at': field['updated_at'].isoformat() if field['updated_at'] else None
                        }
                    })
                
                geojson = {
                    'type': 'FeatureCollection',
                    'features': features
                }
                
                # Write to file
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(geojson, f, indent=2)
                
                print(f"✓ Exported {len(fields)} fields to {output_file}")
                return len(fields)
                
        except Exception as e:
            print(f"✗ Error exporting fields: {e}")
            return 0
        finally:
            conn.close()
    
    def export_scans_csv(self, output_file, user_id=None, field_id=None):
        """Export scans to CSV"""
        print(f"\n{'='*70}")
        print(f"EXPORTING SCANS TO CSV")
        print(f"{'='*70}")
        
        conn = self.get_connection()
        
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                query = """
                    SELECT 
                        id,
                        field_id,
                        user_id,
                        image_url,
                        thumbnail_url,
                        ST_AsText(location) as location_wkt,
                        deficiency_detected,
                        confidence_score,
                        severity,
                        model_version,
                        processing_time_ms,
                        created_at
                    FROM scans
                    WHERE deleted_at IS NULL
                """
                
                params = []
                if user_id:
                    query += " AND user_id = %s"
                    params.append(user_id)
                if field_id:
                    query += " AND field_id = %s"
                    params.append(field_id)
                
                query += " ORDER BY created_at DESC"
                
                cur.execute(query, params)
                scans = cur.fetchall()
                
                if not scans:
                    print("✗ No scans found to export")
                    return 0
                
                # Write to CSV
                with open(output_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=scans[0].keys())
                    writer.writeheader()
                    writer.writerows(scans)
                
                print(f"✓ Exported {len(scans)} scans to {output_file}")
                return len(scans)
                
        except Exception as e:
            print(f"✗ Error exporting scans: {e}")
            return 0
        finally:
            conn.close()
    
    def export_scans_json(self, output_file, user_id=None, field_id=None):
        """Export scans to JSON"""
        print(f"\n{'='*70}")
        print(f"EXPORTING SCANS TO JSON")
        print(f"{'='*70}")
        
        conn = self.get_connection()
        
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                query = """
                    SELECT 
                        id,
                        field_id,
                        user_id,
                        image_url,
                        thumbnail_url,
                        ST_AsGeoJSON(location)::json as location,
                        deficiency_detected,
                        confidence_score,
                        severity,
                        model_version,
                        processing_time_ms,
                        created_at
                    FROM scans
                    WHERE deleted_at IS NULL
                """
                
                params = []
                if user_id:
                    query += " AND user_id = %s"
                    params.append(user_id)
                if field_id:
                    query += " AND field_id = %s"
                    params.append(field_id)
                
                query += " ORDER BY created_at DESC"
                
                cur.execute(query, params)
                scans = cur.fetchall()
                
                if not scans:
                    print("✗ No scans found to export")
                    return 0
                
                # Convert to JSON-serializable format
                output = []
                for scan in scans:
                    output.append({
                        'id': scan['id'],
                        'field_id': scan['field_id'],
                        'user_id': scan['user_id'],
                        'image_url': scan['image_url'],
                        'thumbnail_url': scan['thumbnail_url'],
                        'location': scan['location'],
                        'deficiency_detected': scan['deficiency_detected'],
                        'confidence_score': float(scan['confidence_score']) if scan['confidence_score'] else None,
                        'severity': scan['severity'],
                        'model_version': scan['model_version'],
                        'processing_time_ms': scan['processing_time_ms'],
                        'created_at': scan['created_at'].isoformat() if scan['created_at'] else None
                    })
                
                # Write to JSON
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(output, f, indent=2)
                
                print(f"✓ Exported {len(scans)} scans to {output_file}")
                return len(scans)
                
        except Exception as e:
            print(f"✗ Error exporting scans: {e}")
            return 0
        finally:
            conn.close()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Export database data to CSV/JSON files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Export all fields to CSV
  python scripts/export_data.py --type fields --format csv --output data/fields.csv

  # Export fields to JSON
  python scripts/export_data.py --type fields --format json --output data/fields.json

  # Export fields to GeoJSON
  python scripts/export_data.py --type fields --format geojson --output data/fields.geojson

  # Export scans for specific user
  python scripts/export_data.py --type scans --format csv --user-id UUID --output data/scans.csv

  # Export scans for specific field
  python scripts/export_data.py --type scans --format json --field-id UUID --output data/field_scans.json
        """
    )
    
    parser.add_argument('--type', required=True, choices=['fields', 'scans'], 
                       help='Type of data to export')
    parser.add_argument('--format', required=True, choices=['csv', 'json', 'geojson'], 
                       help='Output format')
    parser.add_argument('--output', required=True, help='Output file path')
    parser.add_argument('--user-id', help='Filter by user ID')
    parser.add_argument('--field-id', help='Filter scans by field ID')
    
    args = parser.parse_args()
    
    # Validate format for type
    if args.type == 'scans' and args.format == 'geojson':
        print("✗ GeoJSON format is only supported for fields")
        return 1
    
    if args.field_id and args.type != 'scans':
        print("✗ --field-id can only be used with --type scans")
        return 1
    
    # Create output directory if needed
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    exporter = DataExporter()
    
    try:
        if args.type == 'fields':
            if args.format == 'csv':
                count = exporter.export_fields_csv(args.output, args.user_id)
            elif args.format == 'json':
                count = exporter.export_fields_json(args.output, args.user_id)
            elif args.format == 'geojson':
                count = exporter.export_fields_geojson(args.output, args.user_id)
        
        elif args.type == 'scans':
            if args.format == 'csv':
                count = exporter.export_scans_csv(args.output, args.user_id, args.field_id)
            elif args.format == 'json':
                count = exporter.export_scans_json(args.output, args.user_id, args.field_id)
        
        if count > 0:
            print(f"\n{'='*70}")
            print(f"EXPORT COMPLETE")
            print(f"{'='*70}")
            print(f"Records exported: {count}")
            print(f"Output file: {args.output}")
            print()
            return 0
        else:
            return 1
            
    except Exception as e:
        print(f"\n✗ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    exit(main())
