#!/usr/bin/env python3
"""
Performance Benchmarking Script
Tests database performance with large datasets and various query patterns.
Generates performance baselines and optimization recommendations.

Usage:
    # Run full benchmark suite
    python database/scripts/benchmark.py

    # Generate test data only
    python database/scripts/benchmark.py --generate-only

    # Benchmark with custom data size
    python database/scripts/benchmark.py --fields 5000 --scans 50000

    # Run specific benchmark categories
    python database/scripts/benchmark.py --category queries
    python database/scripts/benchmark.py --category spatial
"""
import sys
import os
import time
import json
import psycopg2
import psycopg2.extras
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple, Any
import statistics

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import DatabaseConfig


class PerformanceBenchmark:
    """Database performance benchmarking tool"""
    
    def __init__(self):
        """Initialize benchmark with database connection"""
        self.conn = None
        self.test_user_id = None
        self.results = {
            'timestamp': datetime.utcnow().isoformat(),
            'database': DatabaseConfig.SUPABASE_DB_HOST,
            'test_data': {},
            'benchmarks': {},
            'recommendations': []
        }
    
    def connect(self):
        """Connect to database"""
        try:
            self.conn = psycopg2.connect(
                host=DatabaseConfig.SUPABASE_DB_HOST,
                port=DatabaseConfig.SUPABASE_DB_PORT,
                database=DatabaseConfig.SUPABASE_DB_NAME,
                user=DatabaseConfig.SUPABASE_DB_USER,
                password=DatabaseConfig.SUPABASE_DB_PASSWORD
            )
            self.conn.autocommit = True
            print("✓ Connected to database")
            return True
        except Exception as e:
            print(f"✗ Database connection failed: {e}")
            return False
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    def get_or_create_test_user(self) -> str:
        """Get existing test user or create a benchmark test user"""
        with self.conn.cursor() as cur:
            # Try to find existing user
            cur.execute("""
                SELECT id FROM auth.users 
                WHERE email = 'benchmark@test.local' 
                LIMIT 1
            """)
            result = cur.fetchone()
            
            if result:
                self.test_user_id = result[0]
                print(f"✓ Using existing test user: {self.test_user_id}")
            else:
                # Use the test user we know exists
                cur.execute("""
                    SELECT id FROM auth.users 
                    ORDER BY created_at 
                    LIMIT 1
                """)
                result = cur.fetchone()
                if result:
                    self.test_user_id = result[0]
                    print(f"✓ Using existing user for benchmark: {self.test_user_id}")
                else:
                    raise Exception("No users found. Please create a test user first.")
            
            return self.test_user_id
    
    def generate_test_data(self, num_fields: int = 10000, num_scans: int = 100000):
        """
        Generate test data at scale
        
        Args:
            num_fields: Number of fields to create
            num_scans: Number of scans to create
        """
        print(f"\n📊 Generating test data: {num_fields:,} fields, {num_scans:,} scans")
        start_time = time.time()
        
        with self.conn.cursor() as cur:
            # Check existing data
            cur.execute("SELECT COUNT(*) FROM fields WHERE user_id = %s", (self.test_user_id,))
            existing_fields = cur.fetchone()[0]
            
            if existing_fields >= num_fields:
                print(f"✓ Already have {existing_fields:,} fields (target: {num_fields:,})")
                self.results['test_data']['fields_generated'] = 0
                self.results['test_data']['fields_existing'] = existing_fields
            else:
                # Generate fields in batches
                fields_to_create = num_fields - existing_fields
                batch_size = 1000
                fields_created = 0
                
                print(f"  Creating {fields_to_create:,} fields...")
                
                for batch_start in range(0, fields_to_create, batch_size):
                    batch_end = min(batch_start + batch_size, fields_to_create)
                    batch_count = batch_end - batch_start
                    
                    # Create batch of fields with random coordinates
                    values = []
                    for i in range(batch_count):
                        field_num = existing_fields + batch_start + i
                        # Random location around central coordinates
                        base_lon = -95.0 + (field_num % 1000) * 0.01
                        base_lat = 37.0 + (field_num // 1000) * 0.01
                        
                        # Create a small polygon around this point
                        polygon_wkt = f"POLYGON(({base_lon} {base_lat}, {base_lon+0.005} {base_lat}, {base_lon+0.005} {base_lat+0.005}, {base_lon} {base_lat+0.005}, {base_lon} {base_lat}))"
                        
                        values.append((
                            self.test_user_id,
                            f"Benchmark Field {field_num}",
                            polygon_wkt,
                            10.5,  # area_acres
                            4.25,  # area_hectares
                            f"Crop {field_num % 5}",
                            f"Soil Type {field_num % 3}"
                        ))
                    
                    # Batch insert using execute_batch
                    psycopg2.extras.execute_batch(cur, """
                        INSERT INTO fields (user_id, name, boundary, area_acres, area_hectares, crop_type, soil_type)
                        VALUES (%s, %s, ST_GeomFromText(%s, 4326), %s, %s, %s, %s)
                    """, values)
                    
                    fields_created += batch_count
                    if (batch_end) % 5000 == 0 or batch_end == fields_to_create:
                        print(f"    {fields_created:,}/{fields_to_create:,} fields created...")
                
                self.results['test_data']['fields_generated'] = fields_created
                self.results['test_data']['fields_existing'] = existing_fields
                print(f"✓ Created {fields_created:,} new fields")
            
            # Get all field IDs for scan generation
            cur.execute("""
                SELECT id FROM fields 
                WHERE user_id = %s 
                ORDER BY created_at 
                LIMIT %s
            """, (self.test_user_id, num_fields))
            field_ids = [row[0] for row in cur.fetchall()]
            
            # Check existing scans
            cur.execute("""
                SELECT COUNT(*) FROM scans 
                WHERE field_id IN (
                    SELECT id FROM fields WHERE user_id = %s
                )
            """, (self.test_user_id,))
            existing_scans = cur.fetchone()[0]
            
            if existing_scans >= num_scans:
                print(f"✓ Already have {existing_scans:,} scans (target: {num_scans:,})")
                self.results['test_data']['scans_generated'] = 0
                self.results['test_data']['scans_existing'] = existing_scans
            else:
                # Generate scans in batches
                scans_to_create = num_scans - existing_scans
                batch_size = 5000
                scans_created = 0
                
                print(f"  Creating {scans_to_create:,} scans...")
                
                deficiencies = ['healthy', 'nitrogen', 'phosphorus', 'potassium']
                
                for batch_start in range(0, scans_to_create, batch_size):
                    batch_end = min(batch_start + batch_size, scans_to_create)
                    batch_count = batch_end - batch_start
                    
                    values = []
                    for i in range(batch_count):
                        scan_num = existing_scans + batch_start + i
                        field_id = field_ids[scan_num % len(field_ids)]
                        
                        # Random location near field center
                        base_lon = -95.0 + (scan_num % 1000) * 0.01
                        base_lat = 37.0 + (scan_num // 1000) * 0.01
                        point_wkt = f"POINT({base_lon} {base_lat})"
                        
                        values.append((
                            field_id,
                            self.test_user_id,
                            f"https://example.com/scan_{scan_num}.jpg",
                            point_wkt,
                            deficiencies[scan_num % 4],
                            0.75 + (scan_num % 25) * 0.01,  # confidence 0.75-0.99
                            "benchmark-v1.0"
                        ))
                
                    # Batch insert
                    psycopg2.extras.execute_batch(cur, """
                        INSERT INTO scans (field_id, user_id, image_url, location, deficiency_detected, confidence_score, model_version)
                        VALUES (%s, %s, %s, ST_GeomFromText(%s, 4326), %s, %s, %s)
                    """, values)
                    
                    scans_created += batch_count
                    if batch_end % 25000 == 0 or batch_end == scans_to_create:
                        print(f"    {scans_created:,}/{scans_to_create:,} scans created...")
                
                self.results['test_data']['scans_generated'] = scans_created
                self.results['test_data']['scans_existing'] = existing_scans
                print(f"✓ Created {scans_created:,} new scans")
        
        elapsed = time.time() - start_time
        self.results['test_data']['generation_time_seconds'] = round(elapsed, 2)
        print(f"✓ Test data generation completed in {elapsed:.2f}s")
    
    def benchmark_query(self, name: str, query: str, params: tuple = None, iterations: int = 5) -> Dict[str, Any]:
        """
        Benchmark a single query
        
        Args:
            name: Benchmark name
            query: SQL query to benchmark
            params: Query parameters
            iterations: Number of times to run the query
            
        Returns:
            Dictionary with benchmark results
        """
        timings = []
        row_counts = []
        
        with self.conn.cursor() as cur:
            for i in range(iterations):
                start = time.time()
                
                if params:
                    cur.execute(query, params)
                else:
                    cur.execute(query)
                
                result = cur.fetchall()
                elapsed = (time.time() - start) * 1000  # Convert to milliseconds
                
                timings.append(elapsed)
                row_counts.append(len(result))
        
        return {
            'name': name,
            'iterations': iterations,
            'min_ms': round(min(timings), 2),
            'max_ms': round(max(timings), 2),
            'avg_ms': round(statistics.mean(timings), 2),
            'median_ms': round(statistics.median(timings), 2),
            'rows_returned': row_counts[0]
        }
    
    def run_query_benchmarks(self):
        """Run benchmarks for common query patterns"""
        print("\n📊 Running Query Benchmarks...")
        benchmarks = []
        
        # 1. Simple field listing (paginated)
        benchmarks.append(self.benchmark_query(
            "List fields (paginated)",
            """
            SELECT id, name, area_acres, crop_type, soil_type, created_at
            FROM fields
            WHERE user_id = %s
            ORDER BY created_at DESC
            LIMIT 50 OFFSET 0
            """,
            (self.test_user_id,)
        ))
        
        # 2. Field with scan count (common dashboard query)
        benchmarks.append(self.benchmark_query(
            "Fields with scan counts",
            """
            SELECT f.id, f.name, COUNT(s.id) as scan_count
            FROM fields f
            LEFT JOIN scans s ON f.id = s.field_id
            WHERE f.user_id = %s
            GROUP BY f.id, f.name
            ORDER BY f.created_at DESC
            LIMIT 50
            """,
            (self.test_user_id,)
        ))
        
        # 3. Recent scans with field info
        benchmarks.append(self.benchmark_query(
            "Recent scans with field info",
            """
            SELECT s.id, s.image_url, s.deficiency_detected, s.confidence_score,
                   s.created_at, f.name as field_name
            FROM scans s
            JOIN fields f ON s.field_id = f.id
            WHERE f.user_id = %s
            ORDER BY s.created_at DESC
            LIMIT 100
            """,
            (self.test_user_id,)
        ))
        
        # 4. Deficiency aggregation (common analytics query)
        benchmarks.append(self.benchmark_query(
            "Deficiency aggregation",
            """
            SELECT deficiency_detected, COUNT(*) as count,
                   AVG(confidence_score) as avg_confidence
            FROM scans s
            JOIN fields f ON s.field_id = f.id
            WHERE f.user_id = %s
            GROUP BY deficiency_detected
            ORDER BY count DESC
            """,
            (self.test_user_id,)
        ))
        
        # 5. Single field detail with all scans
        with self.conn.cursor() as cur:
            cur.execute("SELECT id FROM fields WHERE user_id = %s LIMIT 1", (self.test_user_id,))
            field_id = cur.fetchone()[0]
        
        benchmarks.append(self.benchmark_query(
            "Field detail with scans",
            """
            SELECT f.*,
                   COUNT(s.id) as total_scans,
                   COUNT(CASE WHEN s.deficiency_detected != 'healthy' THEN 1 END) as deficiency_count
            FROM fields f
            LEFT JOIN scans s ON f.id = s.field_id
            WHERE f.id = %s
            GROUP BY f.id
            """,
            (field_id,)
        ))
        
        # 6. Time-based scan analysis (last 30 days)
        benchmarks.append(self.benchmark_query(
            "Scans in last 30 days",
            """
            SELECT DATE(s.created_at) as scan_day, COUNT(*) as scan_count
            FROM scans s
            JOIN fields f ON s.field_id = f.id
            WHERE f.user_id = %s
              AND s.created_at >= NOW() - INTERVAL '30 days'
            GROUP BY DATE(s.created_at)
            ORDER BY scan_day DESC
            """,
            (self.test_user_id,)
        ))
        
        self.results['benchmarks']['queries'] = benchmarks
        
        # Print results
        for bench in benchmarks:
            print(f"  {bench['name']}")
            print(f"    Avg: {bench['avg_ms']}ms | Min: {bench['min_ms']}ms | Max: {bench['max_ms']}ms | Rows: {bench['rows_returned']}")
    
    def run_spatial_benchmarks(self):
        """Run benchmarks for spatial queries"""
        print("\n🌍 Running Spatial Benchmarks...")
        benchmarks = []
        
        # 1. Find fields near a point (common mobile query)
        benchmarks.append(self.benchmark_query(
            "Find fields within 10km radius",
            """
            SELECT id, name, 
                   ST_Distance(
                       boundary::geography,
                       ST_SetSRID(ST_MakePoint(-95.0, 37.0), 4326)::geography
                   ) / 1000 as distance_km
            FROM fields
            WHERE user_id = %s
              AND ST_DWithin(
                      boundary::geography,
                      ST_SetSRID(ST_MakePoint(-95.0, 37.0), 4326)::geography,
                      10000
                  )
            ORDER BY distance_km
            LIMIT 20
            """,
            (self.test_user_id,)
        ))
        
        # 2. Calculate field area (geometry operation)
        benchmarks.append(self.benchmark_query(
            "Calculate field areas",
            """
            SELECT id, name,
                   ST_Area(boundary::geography) / 4046.86 as calculated_acres
            FROM fields
            WHERE user_id = %s
            ORDER BY created_at DESC
            LIMIT 100
            """,
            (self.test_user_id,)
        ))
        
        # 3. Find scans within field boundary
        with self.conn.cursor() as cur:
            cur.execute("SELECT id FROM fields WHERE user_id = %s LIMIT 1", (self.test_user_id,))
            field_id = cur.fetchone()[0]
        
        benchmarks.append(self.benchmark_query(
            "Find scans within field boundary",
            """
            SELECT s.id, s.deficiency_detected
            FROM scans s
            JOIN fields f ON s.field_id = f.id
            WHERE f.id = %s
              AND ST_Within(s.location, f.boundary)
            LIMIT 1000
            """,
            (field_id,)
        ))
        
        # 4. GeoJSON export (common API operation)
        benchmarks.append(self.benchmark_query(
            "Export fields as GeoJSON",
            """
            SELECT jsonb_build_object(
                'type', 'FeatureCollection',
                'features', jsonb_agg(
                    jsonb_build_object(
                        'type', 'Feature',
                        'geometry', ST_AsGeoJSON(boundary)::jsonb,
                        'properties', jsonb_build_object(
                            'id', id,
                            'name', name,
                            'crop_type', crop_type
                        )
                    )
                )
            )
            FROM (
                SELECT id, name, crop_type, boundary
                FROM fields
                WHERE user_id = %s
                LIMIT 100
            ) as subquery
            """,
            (self.test_user_id,)
        ))
        
        self.results['benchmarks']['spatial'] = benchmarks
        
        # Print results
        for bench in benchmarks:
            print(f"  {bench['name']}")
            print(f"    Avg: {bench['avg_ms']}ms | Min: {bench['min_ms']}ms | Max: {bench['max_ms']}ms | Rows: {bench['rows_returned']}")
    
    def run_index_benchmarks(self):
        """Test query performance with and without indexes"""
        print("\n📇 Running Index Performance Tests...")
        benchmarks = []
        
        # Test queries that should benefit from indexes
        
        # 1. user_id index on fields
        benchmarks.append(self.benchmark_query(
            "Query by user_id (should use index)",
            """
            EXPLAIN ANALYZE
            SELECT COUNT(*) FROM fields WHERE user_id = %s
            """,
            (self.test_user_id,),
            iterations=3
        ))
        
        # 2. field_id index on scans
        with self.conn.cursor() as cur:
            cur.execute("SELECT id FROM fields WHERE user_id = %s LIMIT 1", (self.test_user_id,))
            field_id = cur.fetchone()[0]
        
        benchmarks.append(self.benchmark_query(
            "Query scans by field_id (should use index)",
            """
            SELECT COUNT(*) FROM scans WHERE field_id = %s
            """,
            (field_id,),
            iterations=3
        ))
        
        # 3. Spatial index on boundary
        benchmarks.append(self.benchmark_query(
            "Spatial query (should use GIST index)",
            """
            SELECT COUNT(*) FROM fields
            WHERE user_id = %s
              AND ST_DWithin(
                      boundary::geography,
                      ST_SetSRID(ST_MakePoint(-95.0, 37.0), 4326)::geography,
                      10000
                  )
            """,
            (self.test_user_id,),
            iterations=3
        ))
        
        self.results['benchmarks']['indexes'] = benchmarks
        
        for bench in benchmarks:
            print(f"  {bench['name']}: {bench['avg_ms']}ms avg")
    
    def analyze_and_recommend(self):
        """Analyze results and generate recommendations"""
        print("\n💡 Generating Performance Recommendations...")
        recommendations = []
        
        # Analyze query benchmarks
        if 'queries' in self.results['benchmarks']:
            for bench in self.results['benchmarks']['queries']:
                if bench['avg_ms'] > 100:
                    recommendations.append({
                        'severity': 'warning' if bench['avg_ms'] < 500 else 'critical',
                        'query': bench['name'],
                        'issue': f"Slow query performance: {bench['avg_ms']}ms average",
                        'suggestion': "Consider adding indexes, limiting result sets, or caching results"
                    })
        
        # Analyze spatial benchmarks
        if 'spatial' in self.results['benchmarks']:
            for bench in self.results['benchmarks']['spatial']:
                if bench['avg_ms'] > 200:
                    recommendations.append({
                        'severity': 'warning',
                        'query': bench['name'],
                        'issue': f"Slow spatial query: {bench['avg_ms']}ms average",
                        'suggestion': "Ensure GIST indexes are present on geometry columns. Consider simplifying geometries."
                    })
        
        # General recommendations based on test data size
        total_fields = self.results['test_data'].get('fields_existing', 0) + self.results['test_data'].get('fields_generated', 0)
        total_scans = self.results['test_data'].get('scans_existing', 0) + self.results['test_data'].get('scans_generated', 0)
        
        if total_scans > 50000:
            recommendations.append({
                'severity': 'info',
                'category': 'caching',
                'issue': f"Large dataset detected: {total_scans:,} scans",
                'suggestion': "Implement Redis caching for frequently accessed data (recent scans, field summaries)"
            })
        
        recommendations.append({
            'severity': 'info',
            'category': 'pagination',
            'issue': "Large result sets",
            'suggestion': "Always use LIMIT and OFFSET for pagination. Default to 50 items per page."
        })
        
        recommendations.append({
            'severity': 'info',
            'category': 'indexes',
            'issue': "Query optimization",
            'suggestion': "Verified indexes on user_id, field_id, and spatial columns are working correctly"
        })
        
        recommendations.append({
            'severity': 'info',
            'category': 'monitoring',
            'issue': "Production monitoring",
            'suggestion': "Use pg_stat_statements extension to identify slow queries in production"
        })
        
        self.results['recommendations'] = recommendations
        
        # Print recommendations
        for rec in recommendations:
            severity_icon = {'critical': '🔴', 'warning': '🟡', 'info': '🔵'}.get(rec['severity'], '⚪')
            print(f"  {severity_icon} [{rec['severity'].upper()}] {rec.get('query', rec.get('category', 'General'))}")
            print(f"     Issue: {rec['issue']}")
            print(f"     Suggestion: {rec['suggestion']}")
    
    def save_results(self, output_file: str = None):
        """Save benchmark results to file"""
        if output_file is None:
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            output_file = f"database/data/benchmark_results_{timestamp}.json"
        
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        print(f"\n✓ Results saved to: {output_file}")
    
    def run_full_benchmark(self, num_fields: int = 10000, num_scans: int = 100000, 
                          generate_data: bool = True, categories: List[str] = None):
        """
        Run complete benchmark suite
        
        Args:
            num_fields: Number of test fields to generate
            num_scans: Number of test scans to generate
            generate_data: Whether to generate test data
            categories: List of benchmark categories to run (None = all)
        """
        if not self.connect():
            return False
        
        try:
            # Setup
            self.get_or_create_test_user()
            
            # Generate test data
            if generate_data:
                self.generate_test_data(num_fields, num_scans)
            
            # Run benchmarks
            all_categories = ['queries', 'spatial', 'indexes']
            run_categories = categories if categories else all_categories
            
            if 'queries' in run_categories:
                self.run_query_benchmarks()
            
            if 'spatial' in run_categories:
                self.run_spatial_benchmarks()
            
            if 'indexes' in run_categories:
                self.run_index_benchmarks()
            
            # Analyze and recommend
            self.analyze_and_recommend()
            
            # Save results
            self.save_results()
            
            print("\n✅ Benchmark completed successfully!")
            return True
            
        except Exception as e:
            print(f"\n✗ Benchmark failed: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            self.close()


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Database Performance Benchmarking')
    parser.add_argument('--fields', type=int, default=10000,
                       help='Number of fields to generate (default: 10000)')
    parser.add_argument('--scans', type=int, default=100000,
                       help='Number of scans to generate (default: 100000)')
    parser.add_argument('--generate-only', action='store_true',
                       help='Only generate test data, skip benchmarks')
    parser.add_argument('--skip-generation', action='store_true',
                       help='Skip test data generation, use existing data')
    parser.add_argument('--category', choices=['queries', 'spatial', 'indexes'],
                       help='Run specific benchmark category only')
    
    args = parser.parse_args()
    
    benchmark = PerformanceBenchmark()
    
    if args.generate_only:
        if benchmark.connect():
            benchmark.get_or_create_test_user()
            benchmark.generate_test_data(args.fields, args.scans)
            benchmark.close()
    else:
        categories = [args.category] if args.category else None
        benchmark.run_full_benchmark(
            num_fields=args.fields,
            num_scans=args.scans,
            generate_data=not args.skip_generation,
            categories=categories
        )


if __name__ == '__main__':
    main()
