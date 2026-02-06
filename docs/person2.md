# Database and Storage Infrastructure Specification - NutriPlot AI

## Your Role: Database Architecture and Data Storage Engineer

You are responsible for designing, implementing, and maintaining all data persistence layers in NutriPlot AI. This encompasses the relational database schema with geospatial extensions, object storage configuration for image files, database migration strategy, backup and recovery procedures, query performance optimization, and data integrity enforcement. Your work provides the foundation upon which the entire application's data layer is built.

---

## Database Technology Selection and Rationale

### PostgreSQL as the Primary Database

Your database system will be PostgreSQL version 14 or higher. This is not an arbitrary choice—PostgreSQL is specifically required because of its mature geospatial extensions and robust data integrity guarantees that are critical for an application dealing with precise field measurements and location data.

Alternative databases like MySQL or MongoDB are insufficient for this use case. MySQL's spatial support is less mature and lacks many advanced geospatial functions. MongoDB, while excellent for document storage, does not provide the relational integrity guarantees needed when you have strongly connected data like fields, scans, and users.

### The PostGIS Extension - Geospatial Capabilities

PostGIS is a spatial database extender for PostgreSQL that adds support for geographic objects and spatial queries. This extension transforms PostgreSQL from a standard relational database into a full-featured Geographic Information System capable of storing and querying spatial data types like points, lines, and polygons.

You must enable PostGIS immediately after database creation by executing the SQL command: CREATE EXTENSION postgis;

This single command adds hundreds of geospatial functions to your database, including capabilities to calculate distances, areas, intersections, and perform spatial indexing.

### Supabase as the Managed Database Platform

Rather than manually configuring and hosting a PostgreSQL server, you will use Supabase, which is an open-source Firebase alternative. Supabase provides a fully managed PostgreSQL database with PostGIS pre-installed, along with several critical features that save substantial development time.

First, it provides automatic real-time capabilities through PostgreSQL's logical replication, allowing the frontend to subscribe to database changes without implementing custom WebSocket infrastructure.

Second, it includes built-in Row Level Security policies that can enforce data access rules at the database layer, providing defense-in-depth security beyond application-level authorization checks.

Third, it provides a user-friendly dashboard for database management, making it easier to inspect data, run queries, and monitor performance during development.

Fourth, it offers automatic database backups with point-in-time recovery, which is essential for production data safety.

The free tier is sufficient for development and initial deployment, with generous limits on storage and bandwidth that will support your mini-project scope.

---

## Complete Database Schema Design

### Table: users (Authentication and Identity)

This table stores user account information. However, rather than implementing this manually, you will leverage Supabase's built-in authentication system, which automatically creates and manages the auth.users table.

This table is managed by Supabase's auth system and includes:

id: UUID primary key, automatically generated.

email: Unique email address, with built-in validation.

encrypted_password: Securely hashed password using bcrypt.

email_confirmed_at: Timestamp indicating when the user verified their email.

created_at: Account creation timestamp.

updated_at: Last modification timestamp.

You will reference this table from your application tables using foreign keys to the id column, establishing ownership relationships for fields and scans.

### Table: fields (Agricultural Land Boundaries)

This table stores the physical boundaries of agricultural fields that users define on the mapping interface.

#### Column Specifications:

id: Type UUID, primary key, default gen_random_uuid(). This provides globally unique identifiers that can be safely exposed in URLs without revealing information about the number of records in your database.

user_id: Type UUID, foreign key referencing auth.users(id) with ON DELETE CASCADE. This establishes ownership—each field belongs to exactly one user. The cascade delete means if a user account is deleted, all their fields are automatically removed, maintaining referential integrity.

name: Type VARCHAR(255), NOT NULL. This is the human-readable name the user assigns to their field, like "North Pasture" or "Corn Field 3". Limit to 255 characters to prevent abuse.

boundary: Type GEOMETRY(POLYGON, 4326), NOT NULL. This is the critical geospatial column that stores the actual polygon representing the field's shape. The GEOMETRY type is provided by PostGIS. The POLYGON constraint ensures only polygon data (not points or lines) can be stored. The 4326 parameter specifies the SRID (Spatial Reference System Identifier), which corresponds to WGS84—the standard GPS coordinate system used worldwide.

area_acres: Type NUMERIC(10, 4), NOT NULL. This stores the calculated area in acres, allowing up to 6 digits before the decimal point (999,999 acres—large enough for any realistic field) and 4 decimal places for precision (important for small fields). Using NUMERIC rather than FLOAT is critical because FLOAT introduces rounding errors that are unacceptable when calculating fertilizer costs.

area_hectares: Type NUMERIC(10, 4), NOT NULL. Store both acres and hectares for international usability. Calculate hectares as acres divided by 2.47105.

crop_type: Type VARCHAR(100), NULLABLE. This stores the current crop being grown—corn, wheat, soybeans, rice, etc. It's nullable because users might define a field boundary before deciding what to plant.

soil_type: Type VARCHAR(100), NULLABLE. Optional future enhancement allowing users to specify soil characteristics like "clay", "sandy loam", etc. This can refine fertilizer recommendations.

created_at: Type TIMESTAMP WITH TIME ZONE, default CURRENT_TIMESTAMP. Store creation time with timezone information to properly handle international users.

updated_at: Type TIMESTAMP WITH TIME ZONE, default CURRENT_TIMESTAMP. Update this automatically using a trigger whenever the record is modified.

deleted_at: Type TIMESTAMP WITH TIME ZONE, NULLABLE. For soft deletion—instead of physically removing records, set this timestamp to mark them as deleted while preserving data for audit trails.

#### Index Requirements:

CREATE INDEX idx_fields_user_id ON fields(user_id);
This accelerates queries retrieving all fields for a specific user, which is the most common query pattern.

CREATE INDEX idx_fields_boundary ON fields USING GIST(boundary);
This is a spatial index using PostgreSQL's GiST (Generalized Search Tree) indexing method. It dramatically accelerates spatial queries like finding which field contains a point or finding nearby fields. Without this index, spatial queries require sequential scans of every polygon—an O(n) operation. With the index, queries run in logarithmic time.

CREATE INDEX idx_fields_deleted_at ON fields(deleted_at);
This optimizes queries that filter out soft-deleted records (WHERE deleted_at IS NULL), which is nearly every query in the application.

### Table: scans (Diagnostic Image Analysis Records)

This table stores each individual plant analysis captured by users, linking the captured image to the field location and AI-generated diagnosis.

#### Column Specifications:

id: Type UUID, primary key, default gen_random_uuid().

field_id: Type UUID, foreign key referencing fields(id) with ON DELETE CASCADE. Each scan belongs to a specific field. If the field is deleted, associated scans are automatically removed.

user_id: Type UUID, foreign key referencing auth.users(id) with ON DELETE CASCADE. Redundant with the field relationship but provides a direct user link for queries that need to retrieve all of a user's scans across fields.

image_url: Type TEXT, NOT NULL. This stores the complete URL pointing to the image in object storage, not the image data itself. URLs can occasionally exceed 255 characters when they include query parameters or long storage paths, so use TEXT rather than VARCHAR.

thumbnail_url: Type TEXT, NULLABLE. Store a separate URL for a smaller thumbnail version of the image, allowing faster loading in gallery views without downloading full-resolution images.

location: Type GEOMETRY(POINT, 4326), NOT NULL. The precise GPS coordinates where the image was captured. This allows spatial analysis like identifying if deficiencies cluster in specific areas of the field.

deficiency_detected: Type VARCHAR(50), NOT NULL. The nutrient deficiency class predicted by the AI model: 'nitrogen', 'phosphorus', 'potassium', or 'healthy'. Standardize to lowercase for consistency.

confidence_score: Type NUMERIC(5, 4), NOT NULL. The model's confidence as a decimal between 0.0000 and 1.0000. NUMERIC prevents floating-point rounding issues that could make 0.95 appear as 0.9499999.

severity: Type VARCHAR(20), NULLABLE. Classification of deficiency severity: 'mild', 'moderate', 'severe'. Calculated from confidence score—above 0.90 is severe, 0.75-0.90 is moderate, below 0.75 is mild.

model_version: Type VARCHAR(50), NOT NULL. Record which version of the ML model generated this prediction. Critical for debugging and for reprocessing if you later discover a model was inaccurate.

processing_time_ms: Type INTEGER, NULLABLE. How long the AI inference took in milliseconds. Useful for monitoring model performance.

created_at: Type TIMESTAMP WITH TIME ZONE, default CURRENT_TIMESTAMP.

deleted_at: Type TIMESTAMP WITH TIME ZONE, NULLABLE. For soft deletion.

#### Index Requirements:

CREATE INDEX idx_scans_field_id ON scans(field_id);
Accelerates retrieving all scans for a specific field.

CREATE INDEX idx_scans_user_id ON scans(user_id);
Accelerates retrieving all scans for a specific user.

CREATE INDEX idx_scans_location ON scans USING GIST(location);
Spatial index for location-based queries.

CREATE INDEX idx_scans_created_at ON scans(created_at DESC);
Optimizes queries sorting by most recent scans.

CREATE INDEX idx_scans_deficiency ON scans(deficiency_detected);
Accelerates filtering by deficiency type.

---

## Object Storage Configuration for Image Files

### Why Not Store Images in the Database

You will be dealing with compressed images averaging 0.5-1 MB each, with potential for hundreds or thousands of images per user. Storing binary large objects (BLObs) directly in PostgreSQL would cause severe performance degradation for several reasons.

First, it would massively inflate the database size, making backups slow and expensive. Second, retrieving large binary data from the database is slower than serving it directly from object storage optimized for file serving. Third, it would prevent efficient use of Content Delivery Networks that can cache and serve images from edge locations close to users.

The correct architecture is to store images in dedicated object storage and store only the URL reference in the database.

### Supabase Storage Implementation

Supabase provides S3-compatible object storage as part of its platform. You will create storage buckets specifically for different types of image data.

#### Bucket Configuration:

Bucket name: leaf-scans
Purpose: Store full-resolution compressed images captured by users.
Access policy: Private by default—images should only be accessible to authenticated users who own them or have explicit permission.
File size limit: Set maximum file size to 5 MB to prevent abuse. The frontend should compress images to under 1 MB, but allow overhead for edge cases.

Bucket name: leaf-thumbnails
Purpose: Store automatically generated thumbnail versions of images.
Access policy: Private, same as full-resolution images.

#### Upload Workflow:

When Person 1's backend API receives an image upload, it should:

Generate a unique filename using UUID plus the original extension: {uuid}.jpg.

Upload the file to the leaf-scans bucket using Supabase's storage client.

Generate a thumbnail version by resizing to 300x300 pixels using the Pillow library.

Upload the thumbnail to the leaf-thumbnails bucket.

Store both URLs in the scans table record.

#### Public URL Generation:

Supabase storage returns signed URLs that include authentication tokens. These URLs expire after a configured time period (default 1 hour), providing security without requiring the frontend to implement complex authentication for image retrieval.

You need to configure the URL expiration time appropriately—long enough that users don't encounter broken images in normal use, but short enough to prevent indefinite access to shared links.

---

## Database Migration Strategy

### Alembic for Schema Version Control

Use Alembic, the database migration tool for SQLAlchemy, to version control your schema changes. This prevents the chaos of manually modifying production databases and allows you to deploy schema changes with confidence.

#### Initial Migration Creation:

Generate the initial migration that creates your base schema: the fields and scans tables with all columns, constraints, and indexes.

Each migration is a Python file with upgrade() and downgrade() functions, allowing you to apply changes forward or roll them back if issues occur.

#### Migration Naming Convention:

Use descriptive names that explain what changed: 001_create_fields_table, 002_add_soil_type_column, 003_create_scans_table.

#### Applying Migrations:

In development, apply migrations manually using the alembic upgrade head command.

In production deployment, incorporate migration execution into your deployment pipeline so schema changes are automatically applied before new application code runs.

---

## Data Integrity and Constraints

### Foreign Key Constraints

All foreign key relationships must be explicitly defined with appropriate ON DELETE behaviors:

CASCADE: When the parent record is deleted, automatically delete child records. Use for fields -> scans relationships where scans are meaningless without their parent field.

RESTRICT: Prevent deletion of parent records if child records exist. Use cautiously—it can create user experience issues where users can't delete items.

SET NULL: When parent is deleted, set the foreign key column to NULL in child records. Use for optional relationships.

### Check Constraints

Implement database-level validation using CHECK constraints:

Ensure confidence scores are between 0 and 1: CHECK (confidence_score >= 0.0 AND confidence_score <= 1.0).

Ensure area values are positive: CHECK (area_acres > 0).

Ensure deficiency types are from valid set: CHECK (deficiency_detected IN ('nitrogen', 'phosphorus', 'potassium', 'healthy')).

These constraints provide defense-in-depth validation—even if application code has bugs, invalid data cannot be written to the database.

### Unique Constraints

Prevent duplicate data where appropriate. For example, you might add a unique constraint on (user_id, name) in the fields table to prevent users from creating multiple fields with identical names.

---

## Geospatial Query Patterns

### Area Calculation Queries

When a field boundary is inserted or updated, calculate its area using PostGIS functions:

Calculate in square meters: ST_Area(boundary::geography)
The critical detail is casting to geography type rather than geometry. Geography calculations account for Earth's curvature, providing accurate area measurements. Geometry calculations treat coordinates as if on a flat plane, introducing significant errors for large areas.

Convert to acres: ST_Area(boundary::geography) / 4046.86
Convert to hectares: ST_Area(boundary::geography) / 10000

Store these calculated values in the area_acres and area_hectares columns rather than calculating them on every query—this is an optimization trading storage space for query performance.

### Distance Calculations

To find scans within a certain distance of a point:

ST_DWithin(location::geography, ST_SetSRID(ST_Point(longitude, latitude), 4326)::geography, distance_in_meters)

Again, the geography type cast is critical for accurate distance calculations.

### Point-in-Polygon Queries

To determine which field a scan location belongs to:

ST_Contains(fields.boundary, scans.location)

This returns true if the scan's point location falls within the field's polygon boundary.

---

## Query Performance Optimization

### EXPLAIN ANALYZE

Before deploying queries to production, use PostgreSQL's EXPLAIN ANALYZE command to understand query execution plans. This shows whether indexes are being used, whether table scans are occurring, and where performance bottlenecks exist.

Pay special attention to:

Seq Scan operations on large tables—these indicate missing indexes.
High execution times on specific operations.
Nested loop joins that could be replaced with more efficient hash joins.

### Materialized Views

For expensive aggregate queries that don't need real-time data, implement materialized views. For example, a view showing per-field deficiency statistics could be refreshed hourly rather than calculated on every request.

### Connection Pooling

PostgreSQL connections are expensive to establish. Implement connection pooling using PgBouncer or SQLAlchemy's pool implementation. This maintains a pool of persistent database connections that are reused across requests rather than opening a new connection for every query.

Configure pool size based on expected concurrent users—start with 20 connections and adjust based on monitoring.

---

## Backup and Disaster Recovery

### Automated Backup Strategy

Supabase automatically performs daily backups of your database, but you should implement additional safeguards for critical data.

Configure point-in-time recovery (PITR) which allows restoring the database to any specific second within a retention window, not just to daily backup points.

Implement automated exports of critical configuration data and schema DDL to a separate storage location, providing recovery capability even if the entire Supabase platform fails.

### Backup Testing

A backup system you've never tested is not a backup system—it's a hope. Establish a quarterly process of restoring a backup to a separate test environment and verifying data integrity.

---

## Security Configuration

### Row Level Security Policies

Enable Row Level Security on all application tables. This means access rules are enforced at the database layer, providing security even if application code contains authorization bugs.

For the fields table, create a policy that ensures users can only access their own fields:

CREATE POLICY "Users can only access their own fields" ON fields
FOR ALL USING (user_id = auth.uid());

The auth.uid() function is provided by Supabase and returns the currently authenticated user's ID from the JWT token.

### Encrypted Connections

Ensure all database connections use SSL/TLS encryption. Supabase enforces this by default, but verify that your connection strings specify sslmode=require.

---

## Monitoring and Logging

### Query Performance Monitoring

Enable PostgreSQL's pg_stat_statements extension to track query execution statistics. This identifies slow queries and frequent queries that should be optimized.

Set up alerts for queries exceeding 1000ms execution time—these indicate performance problems that need investigation.

### Storage Monitoring

Monitor database size growth and object storage usage to predict when you'll exceed free tier limits or need to implement data retention policies.

Set up alerts when database size exceeds 80% of allocated quota.

---

Your database and storage infrastructure provides the persistent foundation for all application data. Every design decision must prioritize data integrity, query performance, and reliable recovery capabilities.
