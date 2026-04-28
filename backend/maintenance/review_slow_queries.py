"""
Slow Query Review Script for NutriPlot AI Backend
Analyzes database query performance and identifies slow queries
Run weekly or when experiencing performance issues
"""

import sys
import logging
from datetime import datetime
from pathlib import Path
from collections import defaultdict

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.database import SessionLocal
from utils.performance import QueryAnalyzer, verify_indexes
from models.field import Field
from models.scan import Scan
from sqlalchemy import text

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class SlowQueryReviewer:
    """Review and analyze slow database queries"""

    def __init__(self, db_session, slow_threshold_ms=1000):
        """
        Initialize slow query reviewer

        Args:
            db_session: Database session
            slow_threshold_ms: Threshold for slow queries in milliseconds
        """
        self.db = db_session
        self.analyzer = QueryAnalyzer(db_session)
        self.slow_threshold_ms = slow_threshold_ms
        self.findings = defaultdict(list)

    def check_indexes(self):
        """Check if all expected indexes exist"""
        logger.info("Checking database indexes...")
        missing = verify_indexes(self.db)

        if missing:
            self.findings["missing_indexes"] = missing
            logger.error(f"Missing {len(missing)} indexes: {missing}")
        else:
            logger.info("All expected indexes are present")

        return missing

    def analyze_table_stats(self):
        """Get statistics for all tables"""
        logger.info("Analyzing table statistics...")

        tables = ["users", "fields", "scans", "nutritional_issues", "prescriptions"]
        stats = {}

        for table in tables:
            table_stats = self.analyzer.get_table_stats(table)
            stats[table] = table_stats
            logger.info(
                f"{table}: {table_stats.get('row_count', 0)} rows, "
                f"{table_stats.get('total_size', 'N/A')}, "
                f"{table_stats.get('index_count', 0)} indexes"
            )

        self.findings["table_stats"] = stats
        return stats

    def check_index_usage(self):
        """Check index usage statistics"""
        logger.info("Checking index usage...")

        index_usage = self.analyzer.get_index_usage()
        unused_indexes = []

        for idx in index_usage:
            if idx.get("idx_scan", 0) == 0:
                unused_indexes.append(idx)
                logger.warning(
                    f"Unused index: {idx.get('indexname')} on {idx.get('tablename')}"
                )

        if unused_indexes:
            self.findings["unused_indexes"] = unused_indexes
        else:
            logger.info("All indexes are being used")

        self.findings["index_usage"] = index_usage
        return index_usage

    def test_common_queries(self):
        """Test performance of common query patterns"""
        logger.info("Testing common query patterns...")

        slow_queries = []

        # Test 1: Get user's fields
        try:
            query = (
                self.db.query(Field).filter(Field.user_id == "test-user-id").limit(10)
            )
            plan = self.analyzer.explain_query(query, analyze=True)
            exec_time = self._extract_execution_time(plan)

            if exec_time and exec_time > self.slow_threshold_ms:
                slow_queries.append(
                    {
                        "query": "Get user fields",
                        "execution_time_ms": exec_time,
                        "plan": plan,
                    }
                )
        except Exception as e:
            logger.error(f"Failed to test user fields query: {e}")

        # Test 2: Get field scans
        try:
            query = (
                self.db.query(Scan).filter(Scan.field_id == "test-field-id").limit(10)
            )
            plan = self.analyzer.explain_query(query, analyze=True)
            exec_time = self._extract_execution_time(plan)

            if exec_time and exec_time > self.slow_threshold_ms:
                slow_queries.append(
                    {
                        "query": "Get field scans",
                        "execution_time_ms": exec_time,
                        "plan": plan,
                    }
                )
        except Exception as e:
            logger.error(f"Failed to test field scans query: {e}")

        # Test 3: Spatial query
        try:
            query = text(
                """
                SELECT id, name, ST_AsText(boundary) 
                FROM fields 
                WHERE ST_Contains(
                    boundary, 
                    ST_SetSRID(ST_MakePoint(-122.4194, 37.7749), 4326)
                )
                LIMIT 10
            """
            )
            result = self.db.execute(text(f"EXPLAIN ANALYZE {query.text}"))
            plan = "\n".join([row[0] for row in result])
            exec_time = self._extract_execution_time(plan)

            if exec_time and exec_time > self.slow_threshold_ms:
                slow_queries.append(
                    {
                        "query": "Spatial contains query",
                        "execution_time_ms": exec_time,
                        "plan": plan,
                    }
                )
        except Exception as e:
            logger.error(f"Failed to test spatial query: {e}")

        if slow_queries:
            self.findings["slow_queries"] = slow_queries
            logger.warning(f"Found {len(slow_queries)} slow queries")
        else:
            logger.info("All common queries are performing well")

        return slow_queries

    def _extract_execution_time(self, plan: str) -> float:
        """Extract execution time from EXPLAIN ANALYZE output"""
        import re

        match = re.search(r"Execution Time: ([\d.]+) ms", plan)
        if match:
            return float(match.group(1))
        return None

    def get_recommendations(self):
        """Generate optimization recommendations"""
        recommendations = []

        # Missing indexes
        if self.findings.get("missing_indexes"):
            recommendations.append(
                {
                    "priority": "HIGH",
                    "category": "Indexes",
                    "issue": f"{len(self.findings['missing_indexes'])} missing indexes",
                    "action": "Create missing indexes immediately",
                    "sql": self._generate_create_index_sql(
                        self.findings["missing_indexes"]
                    ),
                }
            )

        # Unused indexes
        if self.findings.get("unused_indexes"):
            recommendations.append(
                {
                    "priority": "LOW",
                    "category": "Indexes",
                    "issue": f"{len(self.findings['unused_indexes'])} unused indexes",
                    "action": "Consider removing unused indexes to reduce write overhead",
                    "sql": self._generate_drop_index_sql(
                        self.findings["unused_indexes"]
                    ),
                }
            )

        # Slow queries
        if self.findings.get("slow_queries"):
            for sq in self.findings["slow_queries"]:
                recommendations.append(
                    {
                        "priority": "MEDIUM",
                        "category": "Query Performance",
                        "issue": f"{sq['query']} taking {sq['execution_time_ms']}ms",
                        "action": "Review query plan and add indexes if needed",
                        "plan": sq["plan"],
                    }
                )

        # Large tables without vacuuming
        table_stats = self.findings.get("table_stats", {})
        for table, stats in table_stats.items():
            if stats.get("row_count", 0) > 100000:
                recommendations.append(
                    {
                        "priority": "MEDIUM",
                        "category": "Maintenance",
                        "issue": f"{table} has {stats['row_count']} rows",
                        "action": "Schedule VACUUM ANALYZE for large tables",
                        "sql": f"VACUUM ANALYZE {table};",
                    }
                )

        return recommendations

    def _generate_create_index_sql(self, indexes):
        """Generate SQL to create missing indexes"""
        sql = []
        for idx in indexes:
            if "location" in idx or "boundary" in idx:
                # Spatial index
                table = idx.split("_")[1] if "_" in idx else "fields"
                column = "boundary" if "boundary" in idx else "location"
                sql.append(f"CREATE INDEX {idx} ON {table} USING GIST ({column});")
            else:
                # Regular index - need more context
                sql.append(f"-- TODO: Implement {idx}")
        return "\n".join(sql)

    def _generate_drop_index_sql(self, indexes):
        """Generate SQL to drop unused indexes"""
        sql = []
        for idx in indexes:
            sql.append(f"DROP INDEX IF EXISTS {idx.get('indexname')};")
        return "\n".join(sql)


def generate_review_report(reviewer, output_file: Path):
    """Generate slow query review report"""
    report = []
    report.append("=" * 80)
    report.append(
        f"Slow Query Review Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )
    report.append("=" * 80)
    report.append("")

    # Index status
    report.append("INDEX STATUS")
    report.append("-" * 80)
    missing = reviewer.findings.get("missing_indexes", [])
    if missing:
        report.append(f"⚠️  Missing {len(missing)} indexes:")
        for idx in missing:
            report.append(f"  - {idx}")
    else:
        report.append("✅ All expected indexes are present")
    report.append("")

    unused = reviewer.findings.get("unused_indexes", [])
    if unused:
        report.append(f"ℹ️  Found {len(unused)} unused indexes:")
        for idx in unused[:5]:  # Top 5
            report.append(f"  - {idx.get('indexname')} on {idx.get('tablename')}")
    report.append("")

    # Table statistics
    report.append("TABLE STATISTICS")
    report.append("-" * 80)
    stats = reviewer.findings.get("table_stats", {})
    for table, table_stats in stats.items():
        report.append(f"{table}:")
        report.append(f"  Rows: {table_stats.get('row_count', 'N/A'):,}")
        report.append(f"  Size: {table_stats.get('total_size', 'N/A')}")
        report.append(f"  Indexes: {table_stats.get('index_count', 0)}")
    report.append("")

    # Slow queries
    report.append("SLOW QUERIES")
    report.append("-" * 80)
    slow = reviewer.findings.get("slow_queries", [])
    if slow:
        for query in slow:
            report.append(f"Query: {query['query']}")
            report.append(f"Execution time: {query['execution_time_ms']:.2f}ms")
            report.append(f"Plan summary:")
            # Show first few lines of plan
            plan_lines = query["plan"].split("\n")[:5]
            for line in plan_lines:
                report.append(f"  {line}")
            report.append("")
    else:
        report.append("✅ No slow queries detected")
    report.append("")

    # Recommendations
    report.append("RECOMMENDATIONS")
    report.append("-" * 80)
    recommendations = reviewer.get_recommendations()

    if recommendations:
        # Group by priority
        high = [r for r in recommendations if r["priority"] == "HIGH"]
        medium = [r for r in recommendations if r["priority"] == "MEDIUM"]
        low = [r for r in recommendations if r["priority"] == "LOW"]

        if high:
            report.append("HIGH PRIORITY:")
            for rec in high:
                report.append(f"  [{rec['category']}] {rec['issue']}")
                report.append(f"  Action: {rec['action']}")
                if rec.get("sql"):
                    report.append(f"  SQL: {rec['sql'][:100]}...")
                report.append("")

        if medium:
            report.append("MEDIUM PRIORITY:")
            for rec in medium:
                report.append(f"  [{rec['category']}] {rec['issue']}")
                report.append(f"  Action: {rec['action']}")
                report.append("")

        if low:
            report.append("LOW PRIORITY:")
            for rec in low:
                report.append(f"  [{rec['category']}] {rec['issue']}")
                report.append(f"  Action: {rec['action']}")
                report.append("")
    else:
        report.append("✅ No optimization recommendations at this time")

    report.append("")
    report.append("=" * 80)

    # Write report
    report_text = "\n".join(report)
    output_file.write_text(report_text, encoding="utf-8")
    logger.info(f"Report saved to: {output_file}")

    # Print to console
    print("\n" + report_text)

    # Return status
    if missing:
        return "CRITICAL"
    elif slow:
        return "WARNING"
    else:
        return "OK"


def main():
    """Main function"""
    logger.info("Starting slow query review...")

    # Create reports directory
    reports_dir = Path(__file__).parent.parent / "maintenance" / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    # Create database session
    db = SessionLocal()

    try:
        # Run review
        reviewer = SlowQueryReviewer(db, slow_threshold_ms=1000)
        reviewer.check_indexes()
        reviewer.analyze_table_stats()
        reviewer.check_index_usage()
        reviewer.test_common_queries()

        # Generate report
        report_file = (
            reports_dir
            / f"slow_query_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        status = generate_review_report(reviewer, report_file)

        # Exit with appropriate code
        if status == "CRITICAL":
            logger.error("Critical database issues detected!")
            exit(2)
        elif status == "WARNING":
            logger.warning("Performance issues detected")
            exit(1)
        else:
            logger.info("Database performance is good")
            exit(0)

    except Exception as e:
        logger.error(f"Review failed: {e}")
        import traceback

        traceback.print_exc()
        exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()
