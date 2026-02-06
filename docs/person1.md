# Backend API Development Specification - NutriPlot AI

## Your Role: Backend API and Business Logic Engineer

You are responsible for building the entire server-side application programming interface and implementing all business logic that powers NutriPlot AI. Your work sits between the frontend user interface and the database/AI systems. You will design and implement the RESTful API endpoints, handle authentication and authorization, implement the fertilizer prescription calculation algorithms, orchestrate communication with the machine learning model, and ensure robust error handling and data validation throughout the system.

---

## Technology Stack Architecture

### Primary Language and Framework Selection

Your backend will be built using Python 3.10 or higher as the core programming language. Python is the optimal choice for this project because it natively integrates with the machine learning models that Person 3 will develop, eliminating the need for inter-process communication or language bridges that would add complexity and latency.

The web framework you will implement is FastAPI. This is a critical architectural decision that offers several strategic advantages over alternatives like Flask or Django. FastAPI provides automatic request validation using Python type hints, which means parameter validation happens at the framework level rather than requiring manual checking in every endpoint. It automatically generates interactive API documentation using the OpenAPI specification, creating a Swagger UI interface that makes testing during development significantly easier. Most importantly, FastAPI is built on Starlette and Uvicorn, making it one of the fastest Python frameworks available, with performance characteristics comparable to Node.js frameworks.

### Object-Relational Mapping Strategy

For database interactions, you have two primary options that each have specific trade-offs you must understand.

SQLAlchemy is the traditional, mature ORM for Python. It provides complete control over query construction, supports complex relationships and advanced query patterns, and has extensive documentation and community support. The downside is that it requires more boilerplate code and the API can be verbose.

Alternatively, you could use Prisma Client Python, which is a newer alternative that offers a more modern, type-safe API with excellent TypeScript-like developer experience. However, Prisma for Python is less mature than its TypeScript counterpart, so you may encounter edge cases or limitations.

For this project, SQLAlchemy with the GeoAlchemy2 extension is recommended because geospatial queries are a core requirement, and GeoAlchemy2 is the most mature solution for PostGIS integration in Python.

---

## Authentication and Authorization Architecture

### User Authentication System

You will implement a JWT-based (JSON Web Token) authentication system. This approach is ideal for a mobile-first application because it's stateless—the server doesn't need to maintain session storage, and tokens can be validated independently.

#### Registration Flow Logic

When a new user registers, you must implement several security measures beyond simple email and password storage. First, validate that the email address follows proper format using regular expression validation. Second, check that the email doesn't already exist in your users table to prevent duplicate accounts. Third, validate that the password meets minimum security requirements—at least eight characters, containing uppercase, lowercase, and numbers.

Never store passwords in plain text. Use the bcrypt hashing algorithm through the passlib library. Bcrypt is specifically designed for password hashing because it's computationally expensive, making brute-force attacks impractical. When hashing, use a cost factor of 12 rounds, which provides strong security while remaining fast enough for user experience.

After successfully creating the user record, immediately generate and return an access token so the user is logged in automatically without needing a separate login step.

#### Login Flow Logic

When a user attempts to login, retrieve the user record by email address. If no record exists, return a generic error message that doesn't reveal whether the email exists (to prevent email enumeration attacks). If the user exists, use bcrypt's verify function to compare the provided password against the stored hash.

Never compare passwords directly. The bcrypt library handles the comparison securely, accounting for the salt that was randomly generated during the original hash.

Upon successful verification, generate a JWT token containing the user's ID and email as the payload. Set an expiration time on this token—typically 24 hours for access tokens. Sign the token using a secret key that must be stored as an environment variable, never hardcoded.

Return this token to the frontend, which will include it in the Authorization header of subsequent requests.

#### Token Validation Middleware

Create a dependency function in FastAPI that can be used to protect endpoints. This function extracts the JWT from the Authorization header, validates its signature using your secret key, checks that it hasn't expired, and extracts the user ID from the payload.

If validation fails at any step, raise an HTTP 401 Unauthorized exception. If validation succeeds, inject the authenticated user's information into the endpoint function, making it available for business logic.

---

## Core API Endpoints Architecture

### Field Management Endpoints

These endpoints handle the creation, retrieval, modification, and deletion of field boundaries that users draw in the mapping interface.

#### Create Field Endpoint

Route: POST /api/fields

This endpoint receives a JSON payload containing the field name, crop type, and an array of coordinate pairs representing the polygon vertices. The coordinates will be in longitude, latitude order (the GeoJSON standard).

Your validation logic must verify several conditions:

First, check that the coordinate array contains at least three points. A polygon with fewer than three points is geometrically invalid.

Second, verify that the polygon is closed—the first and last coordinates should be identical. If they're not, you can automatically close it by appending the first coordinate to the end of the array.

Third, check for self-intersecting polygons using the Shapely library's is_valid property. A self-intersecting polygon indicates user error and should be rejected with a clear error message.

Once validated, construct a PostGIS POLYGON geometry object. Use the GeoAlchemy2 library's WKTElement to convert the coordinate array into Well-Known Text format that PostGIS understands.

Calculate the geodesic area using PostGIS's ST_Area function with the geography type cast. This is critical—if you calculate area using the geometry type, you'll get results in degrees squared, which is meaningless. The geography cast accounts for Earth's curvature and returns area in square meters.

Convert the square meters to acres by dividing by 4046.86, and store this value in the area_acres column.

Save the complete record to the database and return the newly created field object, including its auto-generated UUID.

#### Retrieve User's Fields Endpoint

Route: GET /api/fields

This endpoint returns all fields belonging to the authenticated user. Use the user ID from the JWT token to filter the query. Return the fields as a JSON array, including the polygon coordinates serialized as GeoJSON.

The GeoAlchemy2 library provides functions to convert PostGIS geometries to GeoJSON automatically, which is the standard format for geospatial data interchange.

Include pagination parameters—limit and offset—to allow the frontend to load fields incrementally if a user has a large number of fields. Default to returning 20 fields per page.

#### Retrieve Single Field Endpoint

Route: GET /api/fields/{field_id}

Validate that the requested field exists and belongs to the authenticated user. If the field doesn't exist, return HTTP 404 Not Found. If it exists but belongs to a different user, return HTTP 403 Forbidden to prevent information disclosure.

Return the complete field object including all associated scan records if requested via a query parameter like include_scans=true.

#### Update Field Endpoint

Route: PATCH /api/fields/{field_id}

Allow users to update the field name, crop type, or boundary coordinates. Implement partial updates—users should be able to update just the name without needing to resend the entire polygon.

If the boundary is being updated, rerun all the validation logic from the creation endpoint, recalculate the area, and update the database.

#### Delete Field Endpoint

Route: DELETE /api/fields/{field_id}

Verify ownership before deletion. Implement a soft delete strategy rather than hard deletion—set a deleted_at timestamp rather than removing the record. This allows you to recover accidentally deleted data and maintain referential integrity for historical records.

---

### Diagnostic Workflow Endpoints

This is the core value proposition of the entire application—the integration between image capture, AI analysis, and prescription generation.

#### Image Upload and Analysis Endpoint

Route: POST /api/scans

This endpoint receives either a base64-encoded image or a multipart form upload containing the compressed image file, along with metadata including the field ID and the precise GPS coordinates where the image was captured.

Your processing pipeline consists of several stages:

Stage one: Validate that the field ID exists and belongs to the authenticated user. This prevents users from uploading scans to fields they don't own.

Stage two: If you're receiving the image as a file upload, immediately stream it to your object storage system (which Person 2 is configuring). Do not store the image bytes in memory or in your database. Retrieve the public URL that the storage system returns.

Stage three: Download the image from the storage URL into an in-memory buffer. This seems redundant, but it ensures that your ML model receives images from a consistent source and format.

Stage four: Invoke the machine learning inference function that Person 3 will provide. Pass the image buffer to this function. The function will return a dictionary containing the predicted class (the type of deficiency or "healthy") and a confidence score between zero and one.

Stage five: Create a scan record in your database containing the field ID, image URL, predicted deficiency class, confidence score, capture location as a PostGIS POINT geometry, and current timestamp.

Return this scan record to the frontend immediately. Do not wait for additional processing.

#### Asynchronous Processing Consideration

For a production system, you should implement this as an asynchronous job rather than a synchronous endpoint. The image analysis can take several seconds, which exceeds the typical HTTP request timeout expectations.

Use a task queue system like Celery with Redis as the message broker. When the endpoint receives an upload, immediately queue it as a background task and return a job ID to the frontend. Provide a separate endpoint that the frontend can poll to check job status and retrieve results when complete.

For your mini-project scope, synchronous processing is acceptable, but document this as a production scalability consideration.

---

### Prescription Generation Endpoint

Route: GET /api/prescriptions/{field_id}

This endpoint implements the agricultural intelligence that translates detected deficiencies into actionable fertilizer recommendations.

#### Deficiency Analysis Logic

Retrieve all scan records for the specified field, ordered by creation date descending. Group these scans by the detected deficiency type.

Calculate statistics: How many scans detected nitrogen deficiency? Phosphorus? Potassium? How many were healthy?

Determine the dominant deficiency—the one detected in the highest percentage of scans. If more than seventy percent of scans are healthy, return a recommendation of no fertilizer application needed.

#### Fertilizer Dosage Calculation Algorithm

Your calculation must account for several agronomic factors:

The severity of deficiency: If the average confidence score for detected deficiency is above ninety percent, you're dealing with a severe deficiency requiring maximum application rates. If confidence is between seventy and ninety percent, use moderate rates.

The crop type: Different crops have different nutrient requirements. Corn requires significantly more nitrogen than soybeans. Implement a lookup table mapping crop types to recommended application rates for each nutrient.

The soil type: If you have soil data available (which could be a future enhancement), sandy soils require different rates than clay soils due to differences in nutrient retention.

For the initial implementation, use these baseline application rates per acre:

For nitrogen deficiency (detected as yellowing chlorosis):
- Severe: 50 kg/acre of Urea fertilizer (46% N)
- Moderate: 35 kg/acre
- Mild: 20 kg/acre

For phosphorus deficiency (detected as purple discoloration):
- Severe: 40 kg/acre of Triple Superphosphate (0-46-0)
- Moderate: 28 kg/acre
- Mild: 15 kg/acre

For potassium deficiency (detected as brown leaf edges):
- Severe: 45 kg/acre of Potassium Chloride (0-0-60)
- Moderate: 30 kg/acre
- Mild: 18 kg/acre

Multiply the per-acre rate by the total field area to get the total quantity in kilograms.

#### Prescription Response Format

Return a structured JSON object containing:

The detected deficiency type and severity classification.

The complete calculation breakdown showing: field area, application rate, and total quantity.

The specific fertilizer product recommended with its NPK analysis.

Application timing recommendation: Immediate application if severe, within one week if moderate, within two weeks if mild.

Expected yield impact: Estimate the percentage yield improvement based on research data for correction of that specific deficiency for that crop type.

Safety and environmental notes: Maximum application rates to avoid runoff and groundwater contamination.

Cost estimate: If you have access to local fertilizer pricing data, calculate the expected cost.

---

## Geospatial Query Optimization

Since your application fundamentally deals with spatial data, you must implement proper geospatial indexing and query patterns.

### Spatial Indexing

Ensure that your fields table has a GiST (Generalized Search Tree) index on the boundary column. This dramatically accelerates spatial queries. Without this index, finding which field contains a given point requires scanning every field polygon—an O(n) operation. With the index, PostGIS can perform this in logarithmic time.

The index creation syntax (which Person 2 should include in database migrations):

CREATE INDEX idx_fields_boundary ON fields USING GIST(boundary);

### Point-in-Polygon Queries

If you implement a feature where users can click anywhere on the map and identify which field they're viewing, you need a point-in-polygon query:

Use PostGIS's ST_Contains function: ST_Contains(boundary, ST_SetSRID(ST_Point(longitude, latitude), 4326))

The SRID 4326 specifies the WGS84 coordinate system, which is the standard GPS coordinate system.

---

## Error Handling and Resilience

### Exception Hierarchy

Implement a clear exception hierarchy that distinguishes between different error categories:

Validation errors: User provided invalid input (HTTP 400 Bad Request)

Authentication errors: Invalid or missing credentials (HTTP 401 Unauthorized)

Authorization errors: User doesn't have permission for the requested resource (HTTP 403 Forbidden)

Not found errors: Requested resource doesn't exist (HTTP 404 Not Found)

Conflict errors: Request conflicts with current state, like creating a duplicate field (HTTP 409 Conflict)

Server errors: Unexpected failures in your code or dependencies (HTTP 500 Internal Server Error)

Use FastAPI's HTTPException class to raise these with appropriate status codes and descriptive messages.

### Retry Logic for External Dependencies

When communicating with the object storage system or the machine learning model, implement retry logic with exponential backoff. These external systems may experience transient failures.

Use the tenacity library to decorate functions that call external systems. Configure it to retry up to three times with exponentially increasing delays between attempts.

---

## API Documentation and Versioning

FastAPI automatically generates OpenAPI documentation, but you must enhance it with proper descriptions.

For each endpoint, include:

A clear summary: What does this endpoint do?

Detailed parameter descriptions: What does each parameter mean and what are valid values?

Example requests and responses: Show exactly what the frontend should send and expect to receive.

Error response documentation: What error codes might be returned and why?

Access your auto-generated documentation at the /docs endpoint during development.

Implement API versioning from the start. Prefix all routes with /api/v1. When you need to make breaking changes in the future, you can introduce /api/v2 while maintaining backward compatibility for existing clients.

---

## Security Considerations

### Input Sanitization

Even though FastAPI validates types, you must sanitize string inputs to prevent injection attacks. Use the bleach library to strip HTML tags from any user-provided text fields like field names.

For geospatial data, validate that coordinates fall within valid ranges: latitude between -90 and +90, longitude between -180 and +180.

### Rate Limiting

Implement rate limiting to prevent abuse. Use the slowapi library to limit requests per user or IP address. Set reasonable limits like 100 requests per minute for authenticated users, 20 requests per minute for unauthenticated endpoints.

The diagnostic endpoint should have a lower limit—perhaps 10 scans per minute—since image analysis is resource-intensive.

### CORS Configuration

Configure Cross-Origin Resource Sharing headers to allow your frontend domain to make requests while blocking unknown origins. In development, you can allow localhost. In production, only allow your specific frontend domain.

---

## Logging and Monitoring

Implement structured logging using Python's logging module configured to output JSON. Log all requests with their user ID, endpoint, status code, and response time.

For the diagnostic endpoint specifically, log additional metadata: image size, processing time, detected class, and confidence score. This data is invaluable for monitoring model performance and identifying patterns.

Integrate error tracking using a service like Sentry. This captures unhandled exceptions along with request context, making debugging production issues significantly easier.

---

## Testing Strategy

You must implement comprehensive testing at multiple levels:

Unit tests: Test individual functions like area calculation, fertilizer dosage computation, and coordinate validation in isolation. Use pytest with fixtures for test data.

Integration tests: Test complete endpoint workflows using FastAPI's test client. Create test database instances, seed test data, make requests, and verify responses.

Contract tests: Verify that your API responses match the schema that the frontend expects. Any mismatch indicates a breaking change.

Load tests: Use locust or Apache Bench to simulate multiple concurrent users and identify performance bottlenecks before production deployment.

---

## Performance Optimization

### Database Query Optimization

Use SQLAlchemy's eager loading to prevent N+1 query problems. When retrieving fields with their scans, use joinedload to fetch related records in a single query rather than making separate queries for each field's scans.

Implement database query caching for expensive operations like historical statistics that don't change frequently. Use Redis as a cache layer with appropriate TTL values.

### Response Pagination

For endpoints that return collections, implement cursor-based pagination rather than offset-based. Cursor pagination scales better and prevents duplicate results when data changes between page requests.

---

## Environment Configuration Management

Never hardcode configuration values. Use environment variables for all deployment-specific configuration: database connection strings, object storage credentials, JWT secret keys, and API URLs.

Use the python-decouple library to load these from .env files in development and from system environment variables in production.

Validate that all required environment variables are present at application startup. Fail fast with clear error messages if critical configuration is missing.

---

Your backend is the orchestration layer that coordinates all other systems while implementing the core agricultural intelligence that makes NutriPlot AI valuable to farmers. Every endpoint must be reliable, fast, and secure.
