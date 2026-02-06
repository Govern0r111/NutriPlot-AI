# Database and Storage Infrastructure Build List - NutriPlot AI

**Your Name: Person 2 (Database and Storage Engineer)**

**Primary Technologies: PostgreSQL, PostGIS, Supabase, Alembic**

---

## Phase 1: Database Platform Setup

### 1.1 Supabase Account and Project Creation
- [ ] Create Supabase account at supabase.com
- [ ] Create new project for development environment
- [ ] Note project URL and anon/service keys
- [ ] Create separate project for production (optional for mini-project)
- [ ] Share connection credentials securely with team

### 1.2 PostgreSQL Configuration
- [ ] Verify PostgreSQL version (should be 14+)
- [ ] Note database connection string format
- [ ] Test connection using provided credentials
- [ ] Verify SSL connection is enforced

### 1.3 PostGIS Extension
- [ ] Enable PostGIS extension in Supabase dashboard
- [ ] Run: `CREATE EXTENSION IF NOT EXISTS postgis;`
- [ ] Verify PostGIS functions are available
- [ ] Test basic spatial query: `SELECT PostGIS_Version();`

---

## Phase 2: Local Development Environment

### 2.1 Database Tools Installation
- [ ] Install PostgreSQL client tools (psql)
- [ ] Install pgAdmin or DBeaver for GUI management
- [ ] Install Python with psycopg2 for database access
- [ ] Test connection to Supabase database

### 2.2 Migration Framework Setup
- [ ] Install Alembic: `pip install alembic`
- [ ] Initialize Alembic: `alembic init migrations`
- [ ] Configure alembic.ini with database URL
- [ ] Update env.py to load from environment variables
- [ ] Configure target metadata for models
- [ ] Test initial empty migration

---

## Phase 3: Database Schema Design

### 3.1 Users Table (via Supabase Auth)
- [ ] Review Supabase auth.users table structure
- [ ] Document available fields (id, email, created_at, etc.)
- [ ] Understand authentication flow
- [ ] No custom user table needed - use Supabase auth
- [ ] Plan how to reference auth.users from application tables

### 3.2 Fields Table Schema
- [ ] Design fields table structure
- [ ] Define columns:
  - id: UUID PRIMARY KEY DEFAULT gen_random_uuid()
  - user_id: UUID REFERENCES auth.users(id) ON DELETE CASCADE
  - name: VARCHAR(255) NOT NULL
  - boundary: GEOMETRY(POLYGON, 4326) NOT NULL
  - area_acres: NUMERIC(10, 4) NOT NULL
  - area_hectares: NUMERIC(10, 4) NOT NULL
  - crop_type: VARCHAR(100)
  - soil_type: VARCHAR(100)
  - created_at: TIMESTAMP WITH TIME ZONE DEFAULT NOW()
  - updated_at: TIMESTAMP WITH TIME ZONE DEFAULT NOW()
  - deleted_at: TIMESTAMP WITH TIME ZONE
- [ ] Add CHECK constraints for positive areas
- [ ] Document field purposes and constraints

### 3.3 Scans Table Schema
- [ ] Design scans table structure
- [ ] Define columns:
  - id: UUID PRIMARY KEY DEFAULT gen_random_uuid()
  - field_id: UUID REFERENCES fields(id) ON DELETE CASCADE
  - user_id: UUID REFERENCES auth.users(id) ON DELETE CASCADE
  - image_url: TEXT NOT NULL
  - thumbnail_url: TEXT
  - location: GEOMETRY(POINT, 4326) NOT NULL
  - deficiency_detected: VARCHAR(50) NOT NULL
  - confidence_score: NUMERIC(5, 4) NOT NULL
  - severity: VARCHAR(20)
  - model_version: VARCHAR(50) NOT NULL
  - processing_time_ms: INTEGER
  - created_at: TIMESTAMP WITH TIME ZONE DEFAULT NOW()
  - deleted_at: TIMESTAMP WITH TIME ZONE
- [ ] Add CHECK constraint for confidence_score (0 to 1)
- [ ] Add CHECK constraint for deficiency_detected values
- [ ] Document field purposes and constraints

---

## Phase 4: Database Migrations

### 4.1 Create Initial Migration
- [ ] Generate migration: `alembic revision -m "create_initial_schema"`
- [ ] Write upgrade() function to create fields table
- [ ] Write upgrade() function to create scans table
- [ ] Write downgrade() function to drop tables in reverse order
- [ ] Include all indexes in migration
- [ ] Include all constraints in migration

### 4.2 Index Creation Migration
- [ ] Create indexes on fields table:
  - CREATE INDEX idx_fields_user_id ON fields(user_id)
  - CREATE INDEX idx_fields_boundary ON fields USING GIST(boundary)
  - CREATE INDEX idx_fields_deleted_at ON fields(deleted_at)
- [ ] Create indexes on scans table:
  - CREATE INDEX idx_scans_field_id ON scans(field_id)
  - CREATE INDEX idx_scans_user_id ON scans(user_id)
  - CREATE INDEX idx_scans_location ON scans USING GIST(location)
  - CREATE INDEX idx_scans_created_at ON scans(created_at DESC)
  - CREATE INDEX idx_scans_deficiency ON scans(deficiency_detected)
- [ ] Test migration: `alembic upgrade head`
- [ ] Verify indexes created successfully

### 4.3 Triggers and Functions Migration
- [ ] Create updated_at trigger function:
  ```sql
  CREATE OR REPLACE FUNCTION update_updated_at_column()
  RETURNS TRIGGER AS $$
  BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
  END;
  $$ LANGUAGE plpgsql;
  ```
- [ ] Apply trigger to fields table
- [ ] Test trigger functionality

---

## Phase 5: Row Level Security (RLS)

### 5.1 Enable RLS on Fields Table
- [ ] Enable RLS: `ALTER TABLE fields ENABLE ROW LEVEL SECURITY;`
- [ ] Create policy for SELECT (users can only see their fields):
  ```sql
  CREATE POLICY "Users can view own fields"
  ON fields FOR SELECT
  USING (user_id = auth.uid());
  ```
- [ ] Create policy for INSERT (users can only create their own fields)
- [ ] Create policy for UPDATE (users can only update their own fields)
- [ ] Create policy for DELETE (users can only delete their own fields)
- [ ] Test policies with different user contexts

### 5.2 Enable RLS on Scans Table
- [ ] Enable RLS: `ALTER TABLE scans ENABLE ROW LEVEL SECURITY;`
- [ ] Create policy for SELECT (users can only see their scans)
- [ ] Create policy for INSERT (users can only create their own scans)
- [ ] Create policy for UPDATE (users can only update their own scans)
- [ ] Create policy for DELETE (users can only delete their own scans)
- [ ] Test policies with different user contexts

---

## Phase 6: Supabase Storage Configuration

### 6.1 Create Storage Buckets
- [ ] Navigate to Storage section in Supabase dashboard
- [ ] Create bucket: "leaf-scans"
- [ ] Set bucket to private (require authentication)
- [ ] Configure maximum file size: 10MB
- [ ] Configure allowed MIME types: image/jpeg, image/png
- [ ] Create bucket: "leaf-thumbnails"
- [ ] Configure thumbnail bucket similarly

### 6.2 Storage Security Policies
- [ ] Create RLS policy for leaf-scans bucket:
  - Users can upload to their own folder
  - Users can read their own files
  - Users can delete their own files
- [ ] Create RLS policy for leaf-thumbnails bucket (same as above)
- [ ] Test upload permissions
- [ ] Test read permissions
- [ ] Test delete permissions

### 6.3 Storage Organization Structure
- [ ] Define folder structure: /{user_id}/{field_id}/{scan_id}.jpg
- [ ] Document naming conventions
- [ ] Plan for storage cleanup of deleted scans

---

## Phase 7: Database Functions and Stored Procedures

### 7.1 Area Calculation Function
- [ ] Create function to calculate field area in square meters:
  ```sql
  CREATE OR REPLACE FUNCTION calculate_field_area(poly GEOMETRY)
  RETURNS NUMERIC AS $$
  BEGIN
    RETURN ST_Area(poly::geography);
  END;
  $$ LANGUAGE plpgsql;
  ```
- [ ] Create function to convert sqm to acres
- [ ] Create function to convert sqm to hectares
- [ ] Test functions with sample polygons

### 7.2 Spatial Query Functions
- [ ] Create function to find field containing point
- [ ] Create function to find scans within radius
- [ ] Create function to validate polygon (no self-intersections)
- [ ] Test all spatial functions

### 7.3 Aggregation Functions
- [ ] Create function to get field health summary
- [ ] Create function to calculate deficiency percentages
- [ ] Create function to get scan statistics by field
- [ ] Test aggregation functions with sample data

---

## Phase 8: Database Optimization

### 8.1 Index Optimization
- [ ] Run EXPLAIN ANALYZE on common queries
- [ ] Verify spatial indexes are being used
- [ ] Verify foreign key indexes exist
- [ ] Check for missing indexes
- [ ] Document query performance benchmarks

### 8.2 Query Optimization
- [ ] Identify N+1 query patterns to avoid
- [ ] Create composite indexes for common filter combinations
- [ ] Configure effective_cache_size and shared_buffers
- [ ] Test query performance with realistic data volumes

### 8.3 Connection Pooling
- [ ] Review Supabase connection pooling settings
- [ ] Configure pooling mode (transaction vs session)
- [ ] Set maximum connections limit
- [ ] Monitor connection usage

---

## Phase 9: Data Validation and Constraints

### 9.1 Table Constraints
- [ ] Add CHECK constraint: area_acres > 0
- [ ] Add CHECK constraint: confidence_score BETWEEN 0 AND 1
- [ ] Add CHECK constraint: deficiency_detected IN ('healthy', 'nitrogen', 'phosphorus', 'potassium')
- [ ] Add NOT NULL constraints where appropriate
- [ ] Test constraint violations

### 9.2 Referential Integrity
- [ ] Verify all foreign keys have ON DELETE CASCADE or RESTRICT
- [ ] Test cascade deletes work correctly
- [ ] Ensure orphaned records cannot exist

### 9.3 Data Type Validation
- [ ] Verify GEOMETRY columns only accept valid spatial data
- [ ] Verify SRID is always 4326
- [ ] Test invalid coordinate rejection
- [ ] Test invalid polygon rejection

---

## Phase 10: Backup and Recovery

### 10.1 Backup Configuration
- [ ] Enable automatic daily backups in Supabase
- [ ] Configure backup retention period (7 days minimum)
- [ ] Enable point-in-time recovery (PITR)
- [ ] Document backup schedule

### 10.2 Manual Backup Procedures
- [ ] Document manual backup command using pg_dump
- [ ] Create backup script for schema only
- [ ] Create backup script for schema + data
- [ ] Store backup script in repository

### 10.3 Recovery Testing
- [ ] Document recovery procedures
- [ ] Test restoring from backup to new database
- [ ] Verify data integrity after restore
- [ ] Document recovery time objectives

---

## Phase 11: Database Monitoring

### 11.1 Performance Monitoring
- [ ] Enable pg_stat_statements extension
- [ ] Monitor slow query log
- [ ] Set up alerts for long-running queries (> 1000ms)
- [ ] Monitor database size growth
- [ ] Monitor connection count

### 11.2 Storage Monitoring
- [ ] Monitor storage bucket sizes
- [ ] Set up alerts for storage quota limits
- [ ] Monitor file upload/download rates
- [ ] Track storage costs

### 11.3 Health Checks
- [ ] Create health check query
- [ ] Monitor database connection availability
- [ ] Monitor replication lag (if applicable)
- [ ] Set up alerting for database downtime

---

## Phase 12: Data Seeding and Testing

### 12.1 Test Data Creation
- [ ] Create SQL script to insert sample users
- [ ] Create SQL script to insert sample fields
- [ ] Create sample polygons for different field sizes
- [ ] Create SQL script to insert sample scans
- [ ] Document test data script usage

### 12.2 Development Database
- [ ] Set up separate development database
- [ ] Seed with realistic test data
- [ ] Share development database credentials with team
- [ ] Document how to reset development database

### 12.3 Data Validation Scripts
- [ ] Create script to validate all polygons are valid
- [ ] Create script to check for orphaned records
- [ ] Create script to verify all foreign keys resolve
- [ ] Run validation scripts regularly

---

## Phase 13: Documentation

### 13.1 Schema Documentation
- [ ] Create Entity-Relationship Diagram (ERD)
- [ ] Document all tables with descriptions
- [ ] Document all columns with data types and purposes
- [ ] Document all relationships and foreign keys
- [ ] Document all indexes and their purposes
- [ ] Document all constraints

### 13.2 API for Backend Team
- [ ] Document database connection string format
- [ ] Document required environment variables
- [ ] Document how to run migrations
- [ ] Provide sample queries for common operations
- [ ] Document spatial query patterns

### 13.3 Storage Documentation
- [ ] Document storage bucket structure
- [ ] Document file naming conventions
- [ ] Document upload/download procedures
- [ ] Document access control policies

### 13.4 Database/README.md
- [ ] Write comprehensive README
- [ ] Include setup instructions
- [ ] Include migration instructions
- [ ] Include backup/restore instructions
- [ ] Include troubleshooting guide

---

## Phase 14: Security Hardening

### 14.1 Access Control
- [ ] Review and minimize database user permissions
- [ ] Ensure service role key is used server-side only
- [ ] Ensure anon key is safe for client-side use
- [ ] Document which key should be used where

### 14.2 SQL Injection Prevention
- [ ] Verify all queries use parameterized statements
- [ ] Review any dynamic SQL for vulnerabilities
- [ ] Document secure query patterns for backend team

### 14.3 Data Encryption
- [ ] Verify data at rest is encrypted (Supabase default)
- [ ] Verify connections use SSL/TLS
- [ ] Configure SSL mode to "require"
- [ ] Document encryption details

---

## Phase 15: Data Migration and Import

### 15.1 Historical Data Import (if applicable)
- [ ] Create import scripts for existing data
- [ ] Validate imported data integrity
- [ ] Transform data to match new schema
- [ ] Document import procedures

### 15.2 Bulk Operations
- [ ] Create procedures for bulk data insertion
- [ ] Implement batch processing for large datasets
- [ ] Optimize for minimal transaction overhead

---

## Phase 16: Database Maintenance Procedures

### 16.1 Regular Maintenance Tasks
- [ ] Document VACUUM and ANALYZE schedule
- [ ] Document index rebuild procedures
- [ ] Document statistics update procedures
- [ ] Create maintenance checklist

### 16.2 Cleanup Procedures
- [ ] Create script to purge soft-deleted records older than 30 days
- [ ] Create script to clean up orphaned storage files
- [ ] Document cleanup schedule
- [ ] Automate cleanup with scheduled jobs

---

## Phase 17: Disaster Recovery Plan

### 17.1 Recovery Procedures
- [ ] Document complete database restoration process
- [ ] Document storage restoration process
- [ ] Define Recovery Time Objective (RTO)
- [ ] Define Recovery Point Objective (RPO)

### 17.2 Failover Plan
- [ ] Document Supabase high availability features
- [ ] Plan for regional outages
- [ ] Document communication procedures during outage

---

## Phase 18: Performance Benchmarking

### 18.1 Load Testing
- [ ] Create test data at scale (10,000 fields, 100,000 scans)
- [ ] Benchmark common query performance
- [ ] Identify performance bottlenecks
- [ ] Document performance baselines

### 18.2 Optimization Recommendations
- [ ] Provide optimization suggestions to backend team
- [ ] Recommend query patterns to avoid
- [ ] Suggest caching strategies

---

## Phase 19: Coordinate with Backend Team

### 19.1 Schema Review
- [ ] Present schema to Person 1 (Backend)
- [ ] Review queries needed for API endpoints
- [ ] Adjust schema based on feedback
- [ ] Finalize schema before migration

### 19.2 ORM Integration Support
- [ ] Help configure SQLAlchemy models
- [ ] Help configure GeoAlchemy2 integration
- [ ] Verify ORM queries generate efficient SQL
- [ ] Troubleshoot database connection issues

### 19.3 Migration Collaboration
- [ ] Train backend team on Alembic usage
- [ ] Review migration files created by backend team
- [ ] Coordinate migration timing in development

---

## Phase 20: Production Deployment

### 20.1 Production Database Setup
- [ ] Create production Supabase project
- [ ] Apply all migrations to production
- [ ] Configure production environment variables
- [ ] Enable all security features

### 20.2 Production Storage Setup
- [ ] Create production storage buckets
- [ ] Apply security policies
- [ ] Configure CDN if needed
- [ ] Test upload/download from production

### 20.3 Production Monitoring
- [ ] Configure production monitoring alerts
- [ ] Set up database dashboard
- [ ] Configure storage usage monitoring
- [ ] Document on-call procedures

---

## Ongoing Maintenance Tasks

### Regular Updates
- [ ] Review slow query log weekly
- [ ] Monitor database size growth
- [ ] Update documentation with schema changes
- [ ] Coordinate schema migrations with backend team

### Monitoring
- [ ] Monitor backup success/failure
- [ ] Monitor storage usage and costs
- [ ] Monitor query performance trends
- [ ] Monitor connection pool saturation

---

## Success Criteria

Your database infrastructure is complete when:
- ✅ All tables created with proper schema
- ✅ All indexes created and performing well
- ✅ Row Level Security policies working correctly
- ✅ Storage buckets configured and accessible
- ✅ Migrations working reliably
- ✅ Backup and recovery tested successfully
- ✅ Common queries perform under 100ms
- ✅ Spatial queries using indexes correctly
- ✅ Documentation complete and accurate
- ✅ Backend team can connect and query successfully

**Total Estimated Time: 3-4 weeks for one developer**
