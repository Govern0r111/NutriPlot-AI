"""
Database Performance Utilities
Tools for analyzing and optimizing database queries
"""
import logging
import time
from functools import wraps
from typing import Any, Callable, Optional
from sqlalchemy import text
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class QueryAnalyzer:
    """
    Utility for analyzing query performance
    Uses EXPLAIN ANALYZE to understand query execution plans
    """
    
    @staticmethod
    def explain_query(db: Session, query: str, params: dict = None) -> dict:
        """
        Run EXPLAIN ANALYZE on a query to get execution plan
        
        Args:
            db: Database session
            query: SQL query string
            params: Query parameters
            
        Returns:
            dict with execution plan and timing information
        """
        explain_query = f"EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) {query}"
        
        try:
            result = db.execute(text(explain_query), params or {})
            plan = result.fetchone()[0]
            
            return {
                "success": True,
                "plan": plan,
                "execution_time_ms": plan[0].get("Execution Time", 0),
                "planning_time_ms": plan[0].get("Planning Time", 0),
                "total_cost": plan[0].get("Plan", {}).get("Total Cost", 0)
            }
        except Exception as e:
            logger.error(f"Error analyzing query: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    @staticmethod
    def suggest_indexes(db: Session, table_name: str) -> list:
        """
        Analyze a table and suggest missing indexes
        
        Args:
            db: Database session
            table_name: Name of table to analyze
            
        Returns:
            list of suggested indexes
        """
        # Get table statistics
        query = text("""
            SELECT
                schemaname,
                tablename,
                attname as column_name,
                n_distinct,
                correlation
            FROM pg_stats
            WHERE tablename = :table_name
            AND schemaname = 'public'
            ORDER BY abs(correlation) DESC
        """)
        
        result = db.execute(query, {"table_name": table_name})
        stats = result.fetchall()
        
        suggestions = []
        for stat in stats:
            # Suggest index if column has many distinct values
            if stat.n_distinct and abs(stat.n_distinct) > 100:
                suggestions.append({
                    "column": stat.column_name,
                    "reason": f"High cardinality ({stat.n_distinct} distinct values)",
                    "sql": f"CREATE INDEX idx_{table_name}_{stat.column_name} ON {table_name}({stat.column_name});"
                })
        
        return suggestions
    
    @staticmethod
    def get_slow_queries(db: Session, min_duration_ms: float = 1000) -> list:
        """
        Get slow queries from PostgreSQL pg_stat_statements
        Requires pg_stat_statements extension
        
        Args:
            db: Database session
            min_duration_ms: Minimum duration in milliseconds
            
        Returns:
            list of slow queries
        """
        query = text("""
            SELECT
                query,
                calls,
                total_exec_time as total_time_ms,
                mean_exec_time as avg_time_ms,
                max_exec_time as max_time_ms
            FROM pg_stat_statements
            WHERE mean_exec_time > :min_duration
            ORDER BY mean_exec_time DESC
            LIMIT 20
        """)
        
        try:
            result = db.execute(query, {"min_duration": min_duration_ms})
            return [dict(row) for row in result]
        except Exception as e:
            logger.warning(f"pg_stat_statements not available: {e}")
            return []
    
    @staticmethod
    def get_table_stats(db: Session, table_name: str) -> dict:
        """
        Get detailed statistics for a table
        
        Args:
            db: Database session
            table_name: Name of table
            
        Returns:
            dict with table statistics
        """
        # Get row count and table size
        query = text("""
            SELECT
                schemaname,
                tablename,
                pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as total_size,
                pg_size_pretty(pg_relation_size(schemaname||'.'||tablename)) as table_size,
                pg_size_pretty(pg_indexes_size(schemaname||'.'||tablename)) as indexes_size,
                (SELECT count(*) FROM """ + table_name + """) as row_count
            FROM pg_tables
            WHERE tablename = :table_name
            AND schemaname = 'public'
        """)
        
        try:
            result = db.execute(query, {"table_name": table_name})
            row = result.fetchone()
            
            if row:
                return {
                    "table_name": row.tablename,
                    "total_size": row.total_size,
                    "table_size": row.table_size,
                    "indexes_size": row.indexes_size,
                    "row_count": row.row_count
                }
            return {}
        except Exception as e:
            logger.error(f"Error getting table stats: {e}")
            return {}
    
    @staticmethod
    def get_index_usage(db: Session, table_name: str) -> list:
        """
        Get index usage statistics for a table
        
        Args:
            db: Database session
            table_name: Name of table
            
        Returns:
            list of index usage statistics
        """
        query = text("""
            SELECT
                indexrelname as index_name,
                idx_scan as index_scans,
                idx_tup_read as tuples_read,
                idx_tup_fetch as tuples_fetched,
                pg_size_pretty(pg_relation_size(indexrelid)) as index_size
            FROM pg_stat_user_indexes
            WHERE relname = :table_name
            ORDER BY idx_scan DESC
        """)
        
        try:
            result = db.execute(query, {"table_name": table_name})
            return [dict(row) for row in result]
        except Exception as e:
            logger.error(f"Error getting index usage: {e}")
            return []


def analyze_query_performance(description: str = "Query"):
    """
    Decorator to log query execution time
    
    Usage:
        @analyze_query_performance("Get all fields")
        def get_fields(db: Session):
            return db.query(Field).all()
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                elapsed_ms = (time.time() - start_time) * 1000
                
                if elapsed_ms > 1000:
                    logger.warning(f"Slow {description}: {elapsed_ms:.2f}ms")
                else:
                    logger.debug(f"{description}: {elapsed_ms:.2f}ms")
                
                return result
            except Exception as e:
                elapsed_ms = (time.time() - start_time) * 1000
                logger.error(f"{description} failed after {elapsed_ms:.2f}ms: {e}")
                raise
        
        return wrapper
    return decorator


def verify_indexes(db: Session) -> dict:
    """
    Verify that all expected indexes exist in the database
    
    Args:
        db: Database session
        
    Returns:
        dict with verification results
    """
    expected_indexes = {
        "users": ["users_email_idx", "users_created_at_idx"],
        "fields": [
            "fields_user_id_idx",
            "fields_crop_type_idx",
            "fields_boundary_idx",  # Spatial index
            "fields_created_at_idx",
            "idx_fields_user_crop",  # Composite
            "idx_fields_user_active"  # Composite
        ],
        "scans": [
            "scans_field_id_idx",
            "scans_user_id_idx",
            "scans_status_idx",
            "scans_location_idx",  # Spatial index
            "scans_created_at_idx",
            "idx_scans_field_status",  # Composite
            "idx_scans_user_created"  # Composite
        ],
        "prescriptions": [
            "prescriptions_scan_id_idx",
            "prescriptions_field_id_idx",
            "prescriptions_user_id_idx",
            "prescriptions_created_at_idx"
        ]
    }
    
    # Get all existing indexes
    query = text("""
        SELECT
            tablename,
            indexname
        FROM pg_indexes
        WHERE schemaname = 'public'
        ORDER BY tablename, indexname
    """)
    
    result = db.execute(query)
    existing_indexes = {}
    for row in result:
        if row.tablename not in existing_indexes:
            existing_indexes[row.tablename] = []
        existing_indexes[row.tablename].append(row.indexname)
    
    # Compare expected vs existing
    verification = {
        "tables_checked": len(expected_indexes),
        "missing_indexes": [],
        "extra_indexes": [],
        "all_present": True
    }
    
    for table, expected in expected_indexes.items():
        existing = existing_indexes.get(table, [])
        
        for idx in expected:
            if idx not in existing:
                verification["missing_indexes"].append(f"{table}.{idx}")
                verification["all_present"] = False
    
    return verification
