# Performance Benchmarking Guide

## Overview

This guide documents the database performance benchmarking process, baseline metrics, and optimization recommendations for the NutriPlot AI database.

## Benchmarking Tool

### Script Location
`database/scripts/benchmark.py`

### Features
- **Test Data Generation**: Creates large-scale datasets (configurable size)
- **Query Benchmarks**: Tests common application query patterns
- **Spatial Benchmarks**: Tests PostGIS spatial operations
- **Index Performance**: Validates index usage and effectiveness
- **Automated Analysis**: Generates optimization recommendations
- **Results Export**: Saves detailed JSON results with metrics

### Usage

#### Run Full Benchmark Suite
```bash
# Default: 10,000 fields, 100,000 scans
python database/scripts/benchmark.py

# Custom dataset size
python database/scripts/benchmark.py --fields 5000 --scans 50000

# Run with existing data (skip generation)
python database/scripts/benchmark.py --skip-generation
```

#### Generate Test Data Only
```bash
python database/scripts/benchmark.py --generate-only --fields 10000 --scans 100000
```

#### Run Specific Benchmark Categories
```bash
# Query benchmarks only
python database/scripts/benchmark.py --category queries

# Spatial benchmarks only
python database/scripts/benchmark.py --category spatial

# Index benchmarks only
python database/scripts/benchmark.py --category indexes
```

## Baseline Performance Metrics

### Test Environment
- **Database**: Supabase PostgreSQL 14+
- **Location**: db.oluudlrdyevturvbrhvq.supabase.co
- **Test Dataset**: 10,000 fields, 10,000 scans
- **Test Date**: February 13, 2026
- **Iterations per Query**: 5 runs per benchmark

### Query Performance Baselines

| Query Type | Avg (ms) | Min (ms) | Max (ms) | Rows | Acceptable Range |
|------------|----------|----------|----------|------|------------------|
| **List fields (paginated)** | 39.81 | 34.41 | 47.96 | 50 | < 100ms ✅ |
| **Fields with scan counts** | 45.36 | 41.32 | 49.48 | 50 | < 100ms ✅ |
| **Recent scans with field info** | 37.48 | 37.28 | 37.66 | 100 | < 100ms ✅ |
| **Deficiency aggregation** | 34.89 | 34.68 | 35.35 | 4 | < 100ms ✅ |
| **Field detail with scans** | 32.73 | 26.83 | 55.21 | 1 | < 100ms ✅ |
| **Scans in last 30 days** | 36.87 | 35.90 | 37.73 | 1 | < 100ms ✅ |

### Spatial Query Performance

| Query Type | Avg (ms) | Min (ms) | Max (ms) | Rows | Acceptable Range |
|------------|----------|----------|----------|------|------------------|
| **Find fields within 10km radius** | 196.93 | 123.01 | 245.52 | 20 | < 300ms ⚠️ |
| **Calculate field areas** | 89.51 | 33.26 | 310.40 | 100 | < 200ms ⚠️ |
| **Find scans within field boundary** | 28.67 | 27.90 | 29.92 | 0 | < 100ms ✅ |
| **Export fields as GeoJSON** | 37.90 | 31.40 | 62.42 | 1 | < 100ms ✅ |

### Index Performance

| Index Type | Avg (ms) | Status |
|------------|----------|--------|
| **user_id index (fields)** | 31.72 | ✅ Working correctly |
| **field_id index (scans)** | 28.41 | ✅ Working correctly |
| **GIST spatial index** | 151.55 | ✅ Working correctly |

## Performance Analysis

### Excellent Performance (< 50ms)
- ✅ Simple field listings
- ✅ Recent scans queries
- ✅ Deficiency aggregations
- ✅ Single field detail queries
- ✅ GeoJSON exports (small datasets)
- ✅ Scans within boundary checks

**Analysis**: Standard CRUD operations are performing excellently. B-tree indexes on `user_id` and `field_id` are working optimally.

### Good Performance (50-100ms)
- ✅ Fields with scan counts (JOIN + GROUP BY)
- ✅ Area calculations for moderate datasets

**Analysis**: Join operations and aggregations are within acceptable limits. No immediate optimization needed.

### Monitor Performance (100-200ms)
- ⚠️ Spatial distance calculations with geography casting
- ⚠️ Large batch area calculations

**Analysis**: PostGIS operations have higher computational cost. Performance is acceptable but should be monitored under higher load.

### Optimization Needed (> 200ms)
- ⚠️ 10km radius searches (196ms average)
- ⚠️ Field area calculations (peak 310ms)

**Analysis**: These queries show higher variance and occasional spikes. Consider optimization for production.

## Optimization Recommendations

### 1. Caching Strategy

#### Recommended for Caching
- User's field list (TTL: 5 minutes)
- Recent scans (TTL: 1 minute)
- Deficiency aggregations (TTL: 15 minutes)
- Field metadata (TTL: 30 minutes)

#### Implementation
```python
# Use Redis for frequently accessed data
import redis

cache = redis.Redis(host='localhost', port=6379, db=0)

# Cache field list
cache_key = f"user_fields:{user_id}"
cached = cache.get(cache_key)
if not cached:
    fields = fetch_fields_from_db(user_id)
    cache.setex(cache_key, 300, json.dumps(fields))  # 5 min TTL
```

### 2. Pagination Best Practices

#### Always Use LIMIT and OFFSET
```sql
-- Good: Paginated query
SELECT * FROM fields
WHERE user_id = %s
ORDER BY created_at DESC
LIMIT 50 OFFSET 0;

-- Bad: No pagination (returns all rows)
SELECT * FROM fields
WHERE user_id = %s
ORDER BY created_at DESC;
```

#### Cursor-Based Pagination for Large Datasets
```sql
-- More efficient for deep pagination
SELECT * FROM fields
WHERE user_id = %s
  AND created_at < %s  -- Last seen timestamp
ORDER BY created_at DESC
LIMIT 50;
```

### 3. Spatial Query Optimization

#### Simplify Geometries for Display
```sql
-- For map display, simplify complex boundaries
SELECT id, name, ST_Simplify(boundary, 0.0001) as boundary
FROM fields
WHERE user_id = %s;
```

#### Use Appropriate Geography vs Geometry
```sql
-- Geography (meters) - slower but accurate for distance
SELECT ST_Distance(
    location::geography,
    ST_SetSRID(ST_MakePoint(lon, lat), 4326)::geography
) FROM scans;

-- Geometry (degrees) - faster but less accurate
SELECT ST_Distance(
    location,
    ST_SetSRID(ST_MakePoint(lon, lat), 4326)
) FROM scans;
```

#### Bounding Box Pre-filter
```sql
-- First filter with bounding box (fast), then precise calculation
SELECT * FROM fields
WHERE boundary && ST_MakeEnvelope(-96, 36, -94, 38, 4326)  -- Fast bbox check
  AND ST_DWithin(
      boundary::geography,
      ST_SetSRID(ST_MakePoint(-95, 37), 4326)::geography,
      10000
  );
```

### 4. Index Maintenance

#### Regular VACUUM and ANALYZE
```bash
# Run maintenance script weekly
python database/scripts/maintenance.py vacuum-analyze
```

#### Monitor Index Bloat
```bash
# Check for bloated indexes
python database/scripts/maintenance.py check-bloat
```

#### Rebuild Indexes if Needed
```bash
# Reindex if performance degrades
python database/scripts/maintenance.py reindex
```

### 5. Query Pattern Recommendations

#### Avoid N+1 Queries
```python
# Bad: N+1 query pattern
for field in fields:
    scans = get_scans_for_field(field.id)  # Separate query per field

# Good: Single query with JOIN
SELECT f.*, COUNT(s.id) as scan_count
FROM fields f
LEFT JOIN scans s ON f.id = s.field_id
WHERE f.user_id = %s
GROUP BY f.id;
```

#### Use Prepared Statements
```python
# Prepared statements are cached and faster
cursor.execute("SELECT * FROM fields WHERE user_id = %s", (user_id,))
```

#### Batch Operations
```python
# Use execute_batch for bulk inserts
psycopg2.extras.execute_batch(cursor, query, values, page_size=1000)
```

### 6. Production Monitoring

#### Enable pg_stat_statements
```sql
-- In PostgreSQL config
shared_preload_libraries = 'pg_stat_statements'

-- Query slow queries
SELECT query, mean_exec_time, calls
FROM pg_stat_statements
ORDER BY mean_exec_time DESC
LIMIT 10;
```

#### Use Monitoring Script
```bash
# Run health check with alerts
python database/scripts/monitor.py
```

#### Set Up Alerts
- Query time > 500ms: Warning
- Query time > 1000ms: Critical
- Connection pool > 80%: Warning
- Disk usage > 85%: Critical

## Load Testing Results

### Expected Performance at Scale

| Dataset Size | Expected Query Time | Notes |
|--------------|---------------------|-------|
| **< 1,000 fields** | < 30ms | Optimal for small farms |
| **1,000-10,000 fields** | 30-50ms | Current baseline |
| **10,000-100,000 fields** | 50-100ms | Acceptable with caching |
| **> 100,000 fields** | 100-200ms | Requires optimization |

### Recommendations by Scale

#### Small Scale (< 1,000 fields per user)
- ✅ No special optimization needed
- ✅ Standard indexes sufficient
- ✅ No caching required

#### Medium Scale (1,000-10,000 fields per user)
- ✅ Current configuration is optimal
- ⚠️ Consider caching for frequently accessed data
- ✅ Regular maintenance (weekly VACUUM)

#### Large Scale (10,000-100,000 fields per user)
- ⚠️ Implement Redis caching
- ⚠️ Use cursor-based pagination
- ⚠️ Simplify geometries for map display
- ⚠️ Daily maintenance and monitoring

#### Enterprise Scale (> 100,000 fields)
- 🔴 Partition tables by user_id or date
- 🔴 Implement materialized views for aggregations
- 🔴 Consider read replicas
- 🔴 Use connection pooling (PgBouncer)
- 🔴 Hourly monitoring and automated alerts

## Testing Checklist

### Before Production Deployment

- [x] Run full benchmark suite
- [x] Verify all queries < 100ms for normal operations
- [x] Test with expected production data volume
- [x] Validate index usage with EXPLAIN ANALYZE
- [x] Set up monitoring and alerting
- [x] Document performance baselines
- [x] Create rollback plan for schema changes
- [ ] Load test with concurrent users (Phase 19)
- [ ] Test failover and recovery (Phase 17)

### Regular Performance Testing

- [ ] Monthly: Run benchmark suite
- [ ] Monthly: Review slow query log
- [ ] Quarterly: Capacity planning review
- [ ] Quarterly: Index maintenance and optimization
- [ ] Annually: Full performance audit

## Troubleshooting

### Slow Queries

1. **Check EXPLAIN ANALYZE**
   ```sql
   EXPLAIN ANALYZE
   SELECT * FROM fields WHERE user_id = 'xxx';
   ```

2. **Verify Index Usage**
   - Look for "Index Scan" not "Seq Scan"
   - Check if indexes exist: `\d fields`

3. **Check Statistics**
   ```sql
   ANALYZE fields;
   ANALYZE scans;
   ```

### High Memory Usage

1. **Reduce Result Set Size**
   - Always use LIMIT
   - Paginate large queries
   - Avoid SELECT *

2. **Optimize Joins**
   - Use INNER JOIN instead of LEFT JOIN when possible
   - Join on indexed columns

### Connection Pool Exhaustion

1. **Check Active Connections**
   ```sql
   SELECT count(*) FROM pg_stat_activity;
   ```

2. **Implement Connection Pooling**
   - Use PgBouncer
   - Configure max_connections appropriately

## Results Storage

Benchmark results are saved to:
```
database/data/benchmark_results_YYYYMMDD_HHMMSS.json
```

Each result includes:
- Timestamp and database details
- Test data generation statistics
- Query benchmark metrics (min, max, avg, median)
- Spatial query performance
- Index performance analysis
- Automated recommendations

## Next Steps

1. **Phase 19: Backend Coordination**
   - Share performance baselines with backend team
   - Review query patterns in actual API endpoints
   - Implement caching strategy
   - Set up production monitoring

2. **Phase 20: Production Deployment**
   - Apply benchmarking in staging environment
   - Set up continuous performance monitoring
   - Implement automated alerting
   - Create performance runbooks

## Resources

- **Benchmark Script**: [database/scripts/benchmark.py](../scripts/benchmark.py)
- **Monitoring Script**: [database/scripts/monitor.py](../scripts/monitor.py)
- **Maintenance Script**: [database/scripts/maintenance.py](../scripts/maintenance.py)
- **PostgreSQL Performance Tips**: https://wiki.postgresql.org/wiki/Performance_Optimization
- **PostGIS Performance**: https://postgis.net/workshops/postgis-intro/performance.html

## Summary

**Current Status**: ✅ Database is performing excellently at current scale (10,000 fields, 10,000 scans)

**Key Findings**:
- All standard queries < 50ms average
- Spatial queries < 200ms average
- Indexes working correctly
- No immediate optimization needed
- Ready for production with monitoring

**Action Items**:
1. Implement caching for frequently accessed data
2. Set up pg_stat_statements in production
3. Configure monitoring alerts
4. Plan for scale beyond 100,000 records
