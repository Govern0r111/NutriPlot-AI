"""
Data Import Script
Import bulk data from CSV/JSON files into the database

Supports:
- Fields import from CSV/JSON
- Scans import from CSV/JSON
- Batch processing for large datasets
- Validation and error handling
- Progress tracking

Usage:
    python scripts/import_data.py --type fields --file data/fields.csv
    python scripts/import_data.py --type scans --file data/scans.json
    python scripts/import_data.py --type fields --file data/fields.csv --batch-size 100
    python scripts/import_data.py --type fields --file data/fields.csv --dry-run
"""

import sys
import os
import csv
import json
import argparse
from datetime import datetime, timezone
from pathlib import Path
from decimal import Decimal
from typing import List, Dict, Any

sys.path.append(str(Path(__file__).parent.parent))

import psycopg2
from psycopg2.extras import execute_batch, RealDictCursor
from config import DatabaseConfig


class DataImporter:
    """Import data from CSV/JSON files"""
    
    def __init__(self, batch_size=100):
        self.config = DatabaseConfig()
        self.batch_size = batch_size
        self.errors = []
        self.warnings = []
        
    def get_connection(self):
        """Get database connection"""
        db_url = self.config.get_database_url().replace('postgresql+psycopg2://', 'postgresql://')
        return psycopg2.connect(db_url)
    
    def import_fields_csv(self, file_path, user_id, dry_run=False):
        """
        Import fields from CSV file
        
        CSV format:
        name,crop_type,soil_type,boundary_wkt
        North Field,Corn,Loamy,"POLYGON((-122.4 37.8, ...))"
        """
        print(f"\n{'='*70}")
        print(f"IMPORTING FIELDS FROM CSV")
        print(f"{'='*70}")
        print(f"File: {file_path}")
        print(f"User ID: {user_id}")
        print(f"Mode: {'DRY-RUN' if dry_run else 'LIVE'}")
        print(f"{'='*70}\n")
        
        fields = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                for row_num, row in enumerate(reader, start=2):
                    try:
                        field = self._validate_field_row(row, user_id, row_num)
                        fields.append(field)
                    except ValueError as e:
                        self.errors.append(f"Row {row_num}: {e}")
        
        except FileNotFoundError:
            print(f"✗ File not found: {file_path}")
            return 0
        except Exception as e:
            print(f"✗ Error reading CSV: {e}")
            return 0
        
        if self.errors:
            print(f"✗ Found {len(self.errors)} validation errors:")
            for error in self.errors[:10]:  # Show first 10
                print(f"  - {error}")
            if len(self.errors) > 10:
                print(f"  ... and {len(self.errors) - 10} more")
            return 0
        
        print(f"✓ Validated {len(fields)} fields")
        
        if dry_run:
            print("\n✓ Dry-run complete (no changes made)")
            return len(fields)
        
        # Import to database
        return self._insert_fields_batch(fields)
    
    def import_fields_json(self, file_path, user_id, dry_run=False):
        """
        Import fields from JSON file
        
        JSON format:
        [
          {
            "name": "North Field",
            "crop_type": "Corn",
            "soil_type": "Loamy",
            "boundary": {
              "type": "Polygon",
              "coordinates": [[[-122.4, 37.8], ...]]
            }
          }
        ]
        """
        print(f"\n{'='*70}")
        print(f"IMPORTING FIELDS FROM JSON")
        print(f"{'='*70}")
        print(f"File: {file_path}")
        print(f"User ID: {user_id}")
        print(f"Mode: {'DRY-RUN' if dry_run else 'LIVE'}")
        print(f"{'='*70}\n")
        
        fields = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if not isinstance(data, list):
                print(f"✗ JSON must be an array of field objects")
                return 0
            
            for idx, item in enumerate(data, start=1):
                try:
                    field = self._validate_field_json(item, user_id, idx)
                    fields.append(field)
                except ValueError as e:
                    self.errors.append(f"Item {idx}: {e}")
        
        except FileNotFoundError:
            print(f"✗ File not found: {file_path}")
            return 0
        except json.JSONDecodeError as e:
            print(f"✗ Invalid JSON: {e}")
            return 0
        except Exception as e:
            print(f"✗ Error reading JSON: {e}")
            return 0
        
        if self.errors:
            print(f"✗ Found {len(self.errors)} validation errors:")
            for error in self.errors[:10]:
                print(f"  - {error}")
            if len(self.errors) > 10:
                print(f"  ... and {len(self.errors) - 10} more")
            return 0
        
        print(f"✓ Validated {len(fields)} fields")
        
        if dry_run:
            print("\n✓ Dry-run complete (no changes made)")
            return len(fields)
        
        return self._insert_fields_batch(fields)
    
    def import_scans_csv(self, file_path, user_id, dry_run=False):
        """
        Import scans from CSV file
        
        CSV format:
        field_id,image_url,location_wkt,deficiency_detected,confidence_score,severity,model_version
        uuid,https://...,POINT(-122.4 37.8),nitrogen,0.95,high,v1.0.0
        """
        print(f"\n{'='*70}")
        print(f"IMPORTING SCANS FROM CSV")
        print(f"{'='*70}")
        print(f"File: {file_path}")
        print(f"User ID: {user_id}")
        print(f"Mode: {'DRY-RUN' if dry_run else 'LIVE'}")
        print(f"{'='*70}\n")
        
        scans = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                for row_num, row in enumerate(reader, start=2):
                    try:
                        scan = self._validate_scan_row(row, user_id, row_num)
                        scans.append(scan)
                    except ValueError as e:
                        self.errors.append(f"Row {row_num}: {e}")
        
        except FileNotFoundError:
            print(f"✗ File not found: {file_path}")
            return 0
        except Exception as e:
            print(f"✗ Error reading CSV: {e}")
            return 0
        
        if self.errors:
            print(f"✗ Found {len(self.errors)} validation errors:")
            for error in self.errors[:10]:
                print(f"  - {error}")
            if len(self.errors) > 10:
                print(f"  ... and {len(self.errors) - 10} more")
            return 0
        
        print(f"✓ Validated {len(scans)} scans")
        
        if dry_run:
            print("\n✓ Dry-run complete (no changes made)")
            return len(scans)
        
        return self._insert_scans_batch(scans)
    
    def import_scans_json(self, file_path, user_id, dry_run=False):
        """
        Import scans from JSON file
        
        JSON format:
        [
          {
            "field_id": "uuid",
            "image_url": "https://...",
            "thumbnail_url": "https://...",
            "location": {"type": "Point", "coordinates": [-122.4, 37.8]},
            "deficiency_detected": "nitrogen",
            "confidence_score": 0.95,
            "severity": "high",
            "model_version": "v1.0.0"
          }
        ]
        """
        print(f"\n{'='*70}")
        print(f"IMPORTING SCANS FROM JSON")
        print(f"{'='*70}")
        print(f"File: {file_path}")
        print(f"User ID: {user_id}")
        print(f"Mode: {'DRY-RUN' if dry_run else 'LIVE'}")
        print(f"{'='*70}\n")
        
        scans = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if not isinstance(data, list):
                print(f"✗ JSON must be an array of scan objects")
                return 0
            
            for idx, item in enumerate(data, start=1):
                try:
                    scan = self._validate_scan_json(item, user_id, idx)
                    scans.append(scan)
                except ValueError as e:
                    self.errors.append(f"Item {idx}: {e}")
        
        except FileNotFoundError:
            print(f"✗ File not found: {file_path}")
            return 0
        except json.JSONDecodeError as e:
            print(f"✗ Invalid JSON: {e}")
            return 0
        except Exception as e:
            print(f"✗ Error reading JSON: {e}")
            return 0
        
        if self.errors:
            print(f"✗ Found {len(self.errors)} validation errors:")
            for error in self.errors[:10]:
                print(f"  - {error}")
            if len(self.errors) > 10:
                print(f"  ... and {len(self.errors) - 10} more")
            return 0
        
        print(f"✓ Validated {len(scans)} scans")
        
        if dry_run:
            print("\n✓ Dry-run complete (no changes made)")
            return len(scans)
        
        return self._insert_scans_batch(scans)
    
    def _validate_field_row(self, row: Dict[str, str], user_id: str, row_num: int) -> Dict[str, Any]:
        """Validate and prepare field data from CSV row"""
        if not row.get('name'):
            raise ValueError("Missing required field: name")
        
        if not row.get('boundary_wkt'):
            raise ValueError("Missing required field: boundary_wkt")
        
        return {
            'user_id': user_id,
            'name': row['name'].strip(),
            'crop_type': row.get('crop_type', '').strip() or None,
            'soil_type': row.get('soil_type', '').strip() or None,
            'boundary_wkt': row['boundary_wkt'].strip()
        }
    
    def _validate_field_json(self, item: Dict[str, Any], user_id: str, idx: int) -> Dict[str, Any]:
        """Validate and prepare field data from JSON object"""
        if not item.get('name'):
            raise ValueError("Missing required field: name")
        
        if not item.get('boundary'):
            raise ValueError("Missing required field: boundary")
        
        # Convert GeoJSON to WKT
        boundary = item['boundary']
        if boundary.get('type') == 'Polygon':
            coords = boundary['coordinates'][0]  # Exterior ring
            wkt_coords = ', '.join([f"{lon} {lat}" for lon, lat in coords])
            boundary_wkt = f"POLYGON(({wkt_coords}))"
        else:
            raise ValueError(f"Unsupported geometry type: {boundary.get('type')}")
        
        return {
            'user_id': user_id,
            'name': item['name'].strip(),
            'crop_type': item.get('crop_type', '').strip() or None,
            'soil_type': item.get('soil_type', '').strip() or None,
            'boundary_wkt': boundary_wkt
        }
    
    def _validate_scan_row(self, row: Dict[str, str], user_id: str, row_num: int) -> Dict[str, Any]:
        """Validate and prepare scan data from CSV row"""
        required = ['field_id', 'image_url', 'location_wkt', 'deficiency_detected', 
                   'confidence_score', 'model_version']
        
        for field in required:
            if not row.get(field):
                raise ValueError(f"Missing required field: {field}")
        
        # Validate confidence score
        try:
            confidence = float(row['confidence_score'])
            if not 0 <= confidence <= 1:
                raise ValueError(f"confidence_score must be between 0 and 1, got {confidence}")
        except ValueError as e:
            raise ValueError(f"Invalid confidence_score: {e}")
        
        # Validate deficiency
        valid_deficiencies = ['healthy', 'nitrogen', 'phosphorus', 'potassium']
        deficiency = row['deficiency_detected'].strip().lower()
        if deficiency not in valid_deficiencies:
            raise ValueError(f"Invalid deficiency_detected: {deficiency}. Must be one of {valid_deficiencies}")
        
        # Validate severity if provided
        severity = row.get('severity', '').strip().lower() or None
        if severity:
            valid_severities = ['low', 'medium', 'high']
            if severity not in valid_severities:
                raise ValueError(f"Invalid severity: {severity}. Must be one of {valid_severities}")
        
        return {
            'user_id': user_id,
            'field_id': row['field_id'].strip(),
            'image_url': row['image_url'].strip(),
            'thumbnail_url': row.get('thumbnail_url', '').strip() or None,
            'location_wkt': row['location_wkt'].strip(),
            'deficiency_detected': deficiency,
            'confidence_score': confidence,
            'severity': severity,
            'model_version': row['model_version'].strip(),
            'processing_time_ms': int(row['processing_time_ms']) if row.get('processing_time_ms') else None
        }
    
    def _validate_scan_json(self, item: Dict[str, Any], user_id: str, idx: int) -> Dict[str, Any]:
        """Validate and prepare scan data from JSON object"""
        required = ['field_id', 'image_url', 'location', 'deficiency_detected', 
                   'confidence_score', 'model_version']
        
        for field in required:
            if field not in item:
                raise ValueError(f"Missing required field: {field}")
        
        # Validate confidence score
        confidence = item['confidence_score']
        if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
            raise ValueError(f"confidence_score must be between 0 and 1")
        
        # Validate deficiency
        valid_deficiencies = ['healthy', 'nitrogen', 'phosphorus', 'potassium']
        deficiency = item['deficiency_detected'].strip().lower()
        if deficiency not in valid_deficiencies:
            raise ValueError(f"Invalid deficiency_detected: {deficiency}")
        
        # Validate severity if provided
        severity = item.get('severity', '').strip().lower() or None
        if severity:
            valid_severities = ['low', 'medium', 'high']
            if severity not in valid_severities:
                raise ValueError(f"Invalid severity: {severity}")
        
        # Convert GeoJSON to WKT
        location = item['location']
        if location.get('type') == 'Point':
            lon, lat = location['coordinates']
            location_wkt = f"POINT({lon} {lat})"
        else:
            raise ValueError(f"Unsupported geometry type: {location.get('type')}")
        
        return {
            'user_id': user_id,
            'field_id': item['field_id'].strip(),
            'image_url': item['image_url'].strip(),
            'thumbnail_url': item.get('thumbnail_url', '').strip() or None,
            'location_wkt': location_wkt,
            'deficiency_detected': deficiency,
            'confidence_score': confidence,
            'severity': severity,
            'model_version': item['model_version'].strip(),
            'processing_time_ms': item.get('processing_time_ms')
        }
    
    def _insert_fields_batch(self, fields: List[Dict[str, Any]]) -> int:
        """Insert fields in batches"""
        conn = self.get_connection()
        inserted = 0
        
        try:
            with conn.cursor() as cur:
                query = """
                    INSERT INTO fields (
                        user_id, name, crop_type, soil_type, 
                        boundary, area_acres, area_hectares
                    )
                    VALUES (
                        %s, %s, %s, %s,
                        ST_GeomFromText(%s, 4326),
                        ST_Area(ST_GeomFromText(%s, 4326)::geography) / 4046.86,
                        ST_Area(ST_GeomFromText(%s, 4326)::geography) / 10000
                    )
                """
                
                print(f"\nInserting {len(fields)} fields in batches of {self.batch_size}...")
                
                for i in range(0, len(fields), self.batch_size):
                    batch = fields[i:i + self.batch_size]
                    
                    data = [
                        (
                            f['user_id'], f['name'], f['crop_type'], f['soil_type'],
                            f['boundary_wkt'], f['boundary_wkt'], f['boundary_wkt']
                        )
                        for f in batch
                    ]
                    
                    execute_batch(cur, query, data)
                    inserted += len(batch)
                    print(f"  Inserted {inserted}/{len(fields)} fields...")
                
                conn.commit()
                print(f"\n✓ Successfully inserted {inserted} fields")
                
        except Exception as e:
            conn.rollback()
            print(f"\n✗ Error inserting fields: {e}")
            return 0
        finally:
            conn.close()
        
        return inserted
    
    def _insert_scans_batch(self, scans: List[Dict[str, Any]]) -> int:
        """Insert scans in batches"""
        conn = self.get_connection()
        inserted = 0
        
        try:
            with conn.cursor() as cur:
                query = """
                    INSERT INTO scans (
                        user_id, field_id, image_url, thumbnail_url,
                        location, deficiency_detected, confidence_score,
                        severity, model_version, processing_time_ms
                    )
                    VALUES (
                        %s, %s, %s, %s,
                        ST_GeomFromText(%s, 4326),
                        %s, %s, %s, %s, %s
                    )
                """
                
                print(f"\nInserting {len(scans)} scans in batches of {self.batch_size}...")
                
                for i in range(0, len(scans), self.batch_size):
                    batch = scans[i:i + self.batch_size]
                    
                    data = [
                        (
                            s['user_id'], s['field_id'], s['image_url'], s['thumbnail_url'],
                            s['location_wkt'], s['deficiency_detected'], s['confidence_score'],
                            s['severity'], s['model_version'], s['processing_time_ms']
                        )
                        for s in batch
                    ]
                    
                    execute_batch(cur, query, data)
                    inserted += len(batch)
                    print(f"  Inserted {inserted}/{len(scans)} scans...")
                
                conn.commit()
                print(f"\n✓ Successfully inserted {inserted} scans")
                
        except Exception as e:
            conn.rollback()
            print(f"\n✗ Error inserting scans: {e}")
            return 0
        finally:
            conn.close()
        
        return inserted


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Import bulk data from CSV/JSON files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Import fields from CSV (dry-run)
  python scripts/import_data.py --type fields --file data/fields.csv --user-id UUID --dry-run

  # Import fields from CSV (live)
  python scripts/import_data.py --type fields --file data/fields.csv --user-id UUID

  # Import fields from JSON
  python scripts/import_data.py --type fields --file data/fields.json --user-id UUID

  # Import scans from CSV with custom batch size
  python scripts/import_data.py --type scans --file data/scans.csv --user-id UUID --batch-size 500

CSV Format - Fields:
  name,crop_type,soil_type,boundary_wkt
  "North Field","Corn","Loamy","POLYGON((-122.4 37.8, -122.3 37.8, -122.3 37.9, -122.4 37.9, -122.4 37.8))"

CSV Format - Scans:
  field_id,image_url,location_wkt,deficiency_detected,confidence_score,severity,model_version
  "uuid","https://...","POINT(-122.4 37.8)","nitrogen",0.95,"high","v1.0.0"

JSON Format - See script documentation for structure.
        """
    )
    
    parser.add_argument('--type', required=True, choices=['fields', 'scans'], 
                       help='Type of data to import')
    parser.add_argument('--file', required=True, help='Path to CSV or JSON file')
    parser.add_argument('--user-id', required=True, help='User ID for imported data')
    parser.add_argument('--batch-size', type=int, default=100, 
                       help='Batch size for inserts (default: 100)')
    parser.add_argument('--dry-run', action='store_true', 
                       help='Validate without inserting')
    
    args = parser.parse_args()
    
    # Determine file type
    file_path = Path(args.file)
    if not file_path.exists():
        print(f"✗ File not found: {args.file}")
        return 1
    
    file_ext = file_path.suffix.lower()
    
    importer = DataImporter(batch_size=args.batch_size)
    
    try:
        if args.type == 'fields':
            if file_ext == '.csv':
                count = importer.import_fields_csv(args.file, args.user_id, args.dry_run)
            elif file_ext == '.json':
                count = importer.import_fields_json(args.file, args.user_id, args.dry_run)
            else:
                print(f"✗ Unsupported file type: {file_ext}. Use .csv or .json")
                return 1
        
        elif args.type == 'scans':
            if file_ext == '.csv':
                count = importer.import_scans_csv(args.file, args.user_id, args.dry_run)
            elif file_ext == '.json':
                count = importer.import_scans_json(args.file, args.user_id, args.dry_run)
            else:
                print(f"✗ Unsupported file type: {file_ext}. Use .csv or .json")
                return 1
        
        if count > 0:
            print(f"\n{'='*70}")
            print(f"IMPORT COMPLETE")
            print(f"{'='*70}")
            print(f"Records processed: {count}")
            if not args.dry_run:
                print(f"Status: Successfully imported to database")
            else:
                print(f"Status: Validation passed (dry-run)")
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
