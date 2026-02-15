# 📦 Data Migration and Import Guide

**Version:** 1.0  
**Last Updated:** February 13, 2026  
**Phase:** 15 - Data Migration and Import

## 📋 Overview

This guide covers importing and exporting bulk data for the NutriPlot database. Use these tools for:
- Data migrations from external sources
- Bulk data imports for testing
- Data backups and transfers
- Database seeding scenarios

---

## 🔧 Available Tools

### Import Script (`import_data.py`)
Imports fields and scans from CSV or JSON files with validation.

### Export Script (`export_data.py`)
Exports fields and scans to CSV, JSON, or GeoJSON format.

---

## 📥 Importing Data

### Import Fields

**From CSV:**
```bash
# Dry-run (validation only)
python scripts/import_data.py \
    --type fields \
    --file data/sample_fields.csv \
    --user-id aba8b84b-1b90-4289-9851-8698a377c655 \
    --dry-run

# Actual import
python scripts/import_data.py \
    --type fields \
    --file data/sample_fields.csv \
    --user-id aba8b84b-1b90-4289-9851-8698a377c655
```

**From JSON:**
```bash
python scripts/import_data.py \
    --type fields \
    --file data/sample_fields.json \
    --user-id aba8b84b-1b90-4289-9851-8698a377c655
```

**CSV Format:**
```csv
name,crop_type,soil_type,boundary_wkt
West Field,Wheat,Clay,"POLYGON((-122.4 37.7, -122.3 37.7, -122.3 37.8, -122.4 37.8, -122.4 37.7))"
East Field,Soybeans,Sandy,"POLYGON((-122.3 37.7, -122.2 37.7, -122.2 37.8, -122.3 37.8, -122.3 37.7))"
```

**JSON Format:**
```json
[
  {
    "name": "West Field",
    "crop_type": "Wheat",
    "soil_type": "Clay",
    "boundary": {
      "type": "Polygon",
      "coordinates": [[
        [-122.4, 37.7],
        [-122.3, 37.7],
        [-122.3, 37.8],
        [-122.4, 37.8],
        [-122.4, 37.7]
      ]]
    }
  }
]
```

### Import Scans

**From CSV:**
```bash
python scripts/import_data.py \
    --type scans \
    --file data/scans.csv \
    --user-id aba8b84b-1b90-4289-9851-8698a377c655 \
    --batch-size 500
```

**CSV Format:**
```csv
field_id,image_url,location_wkt,deficiency_detected,confidence_score,severity,model_version
uuid,https://storage.supabase.co/...,POINT(-122.4 37.8),nitrogen,0.95,high,v1.0.0
uuid,https://storage.supabase.co/...,POINT(-122.35 37.75),healthy,0.98,low,v1.0.0
```

**JSON Format:**
```json
[
  {
    "field_id": "uuid",
    "image_url": "https://storage.supabase.co/...",
    "thumbnail_url": "https://storage.supabase.co/...",
    "location": {"type": "Point", "coordinates": [-122.4, 37.8]},
    "deficiency_detected": "nitrogen",
    "confidence_score": 0.95,
    "severity": "high",
    "model_version": "v1.0.0",
    "processing_time_ms": 250
  }
]
```

---

## 📤 Exporting Data

### Export Fields

**To CSV:**
```bash
python scripts/export_data.py \
    --type fields \
    --format csv \
    --output data/export/fields.csv
```

**To JSON:**
```bash
python scripts/export_data.py \
    --type fields \
    --format json \
    --output data/export/fields.json
```

**To GeoJSON:**
```bash
python scripts/export_data.py \
    --type fields \
    --format geojson \
    --output data/export/fields.geojson
```

**Filter by user:**
```bash
python scripts/export_data.py \
    --type fields \
    --format csv \
    --user-id aba8b84b-1b90-4289-9851-8698a377c655 \
    --output data/export/my_fields.csv
```

### Export Scans

**To CSV:**
```bash
python scripts/export_data.py \
    --type scans \
    --format csv \
    --output data/export/scans.csv
```

**Filter by user:**
```bash
python scripts/export_data.py \
    --type scans \
    --format json \
    --user-id aba8b84b-1b90-4289-9851-8698a377c655 \
    --output data/export/my_scans.json
```

**Filter by field:**
```bash
python scripts/export_data.py \
    --type scans \
    --format csv \
    --field-id field-uuid-here \
    --output data/export/field_scans.csv
```

---

## 🔄 Common Workflows

### Migrate from External System

**Step 1: Export from old system**
```bash
# Export data from old system to CSV/JSON
```

**Step 2: Transform data format**
```bash
# Ensure data matches required format
# Update boundary coordinates to WGS84 (EPSG:4326)
# Validate required fields
```

**Step 3: Dry-run import**
```bash
python scripts/import_data.py \
    --type fields \
    --file data/migration/old_fields.csv \
    --user-id UUID \
    --dry-run
```

**Step 4: Fix validation errors**
```bash
# Review and fix any errors reported
# Re-run dry-run until clean
```

**Step 5: Actual import**
```bash
python scripts/import_data.py \
    --type fields \
    --file data/migration/old_fields.csv \
    --user-id UUID
```

**Step 6: Verify import**
```bash
python scripts/verify_test_data.py
```

### Backup and Restore

**Backup:**
```bash
# Export all data
python scripts/export_data.py --type fields --format json --output backups/fields_$(date +%Y%m%d).json
python scripts/export_data.py --type scans --format json --output backups/scans_$(date +%Y%m%d).json
```

**Restore:**
```bash
# Import backed up data
python scripts/import_data.py --type fields --file backups/fields_20260213.json --user-id UUID
python scripts/import_data.py --type scans --file backups/scans_20260213.json --user-id UUID
```

### Testing with Large Datasets

**Generate test data:**
```python
# Create large CSV file with test data
import csv
with open('data/test/large_scans.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['field_id', 'image_url', 'location_wkt', 'deficiency_detected', 'confidence_score', 'severity', 'model_version'])
    for i in range(10000):
        writer.writerow([
            'field-uuid',
            f'https://example.com/scan_{i}.jpg',
            f'POINT(-122.{4000 + i % 100} 37.{7500 + i % 100})',
            ['nitrogen', 'phosphorus', 'potassium', 'healthy'][i % 4],
            round(0.7 + (i % 30) / 100, 2),
            ['low', 'medium', 'high'][i % 3],
            'v1.0.0'
        ])
```

**Import with batching:**
```bash
python scripts/import_data.py \
    --type scans \
    --file data/test/large_scans.csv \
    --user-id UUID \
    --batch-size 1000
```

---

## ⚙️ Configuration

### Batch Size

Control memory usage and transaction size:

```bash
# Small batches (low memory, slower)
--batch-size 50

# Default batches
--batch-size 100

# Large batches (more memory, faster)
--batch-size 1000
```

**Recommendations:**
- **Small datasets (< 1000 records):** Default (100)
- **Medium datasets (1000-10,000):** 500
- **Large datasets (> 10,000):** 1000-5000

### Performance Tips

**For large imports:**
1. Use larger batch sizes
2. Disable indexes temporarily (advanced)
3. Import during low-traffic periods
4. Monitor memory usage

**For reliability:**
1. Always dry-run first
2. Start with small batches
3. Monitor error logs
4. Keep backups

---

## ✅ Validation Rules

### Fields Validation

**Required fields:**
- `name`: Non-empty string
- `boundary` / `boundary_wkt`: Valid polygon in WGS84

**Optional fields:**
- `crop_type`: String
- `soil_type`: String

**Automatic calculations:**
- `area_acres`: Calculated from boundary
- `area_hectares`: Calculated from boundary

**Constraints:**
- Boundary must be valid polygon
- No self-intersections
- Coordinates must be in WGS84 (longitude, latitude)

### Scans Validation

**Required fields:**
- `field_id`: Valid UUID of existing field
- `image_url`: Valid URL
- `location` / `location_wkt`: Valid point in WGS84
- `deficiency_detected`: One of: healthy, nitrogen, phosphorus, potassium
- `confidence_score`: Number between 0 and 1
- `model_version`: Non-empty string

**Optional fields:**
- `thumbnail_url`: Valid URL
- `severity`: One of: low, medium, high
- `processing_time_ms`: Positive integer

---

## 🚨 Error Handling

### Common Import Errors

**"Missing required field"**
- Ensure all required columns present in CSV
- Check for typos in column names
- Verify JSON structure matches schema

**"Invalid geometry"**
- Verify coordinates are [longitude, latitude] not [latitude, longitude]
- Check polygon is closed (first point = last point)
- Ensure no self-intersections

**"confidence_score must be between 0 and 1"**
- Check values are decimals (0.95) not percentages (95)
- Verify numeric format

**"Invalid deficiency_detected"**
- Must be exactly: healthy, nitrogen, phosphorus, or potassium
- Check for typos and capitalization

### Troubleshooting

**Validation fails:**
```bash
# Run with dry-run to see all errors
python scripts/import_data.py --type fields --file data.csv --user-id UUID --dry-run
```

**Import fails partway:**
```bash
# Data is rolled back automatically
# Fix errors and re-run import
# Already-imported data will not be duplicated
```

**Check imported data:**
```bash
python scripts/verify_test_data.py
python scripts/export_data.py --type fields --format csv --output check.csv
```

---

## 📊 Sample Data

Sample files are provided in `database/data/`:

**`sample_fields.csv`** - 2 sample fields in CSV format  
**`sample_fields.json`** - 2 sample fields in JSON format

**To test import:**
```bash
python scripts/import_data.py \
    --type fields \
    --file data/sample_fields.csv \
    --user-id aba8b84b-1b90-4289-9851-8698a377c655 \
    --dry-run
```

---

## 🔗 Related Documentation

- [SETUP_GUIDE.md](SETUP_GUIDE.md) - Database setup
- [MAINTENANCE.md](MAINTENANCE.md) - Database maintenance
- [DISASTER_RECOVERY.md](DISASTER_RECOVERY.md) - Backup procedures
- [scripts/README.md](scripts/README.md) - All scripts documentation

---

## 📝 Best Practices

### Before Import
1. ✅ **Dry-run first** - Always validate before importing
2. ✅ **Backup data** - Create backup before large imports
3. ✅ **Verify format** - Check CSV/JSON structure
4. ✅ **Test small sample** - Import 10-100 records first

### During Import
1. ✅ **Monitor progress** - Watch terminal output
2. ✅ **Check errors** - Review any validation failures
3. ✅ **Adjust batch size** - Tune for performance
4. ✅ **Be patient** - Large imports take time

### After Import
1. ✅ **Verify counts** - Check record counts match
2. ✅ **Spot check data** - Review sample records
3. ✅ **Run validation** - Use verify script
4. ✅ **Document import** - Note what was imported

---

## 💡 Tips

### GeoJSON Import
- Use `boundary` field with GeoJSON geometry for fields
- Use `location` field with GeoJSON point for scans
- Coordinates are always [longitude, latitude]

### WKT Import
- Use `boundary_wkt` field for fields
- Use `location_wkt` field for scans
- Format: `POLYGON((lon lat, lon lat, ...))`
- Format: `POINT(lon lat)`

### CSV Best Practices
- Use UTF-8 encoding
- Quote strings containing commas
- Escape quotes with double quotes (`""`)
- Keep headers in first row

### JSON Best Practices
- Pretty print for readability (`indent=2`)
- Validate JSON before import
- Use GeoJSON for geometry
- Include all required fields

---

*Last Updated: February 13, 2026*  
*Phase 15: Data Migration and Import - Complete*
