"""
Monitoring Dashboard Script for NutriPlot AI Backend
Displays real-time monitoring metrics from various sources
Run on-demand to get current system status
"""

import sys
import json
import logging
from datetime import datetime
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    import requests
    from utils.database import SessionLocal, engine
    from utils.caching import cache
    from utils.performance import verify_indexes
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure to run this from the backend directory")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class MonitoringDashboard:
    """Display comprehensive monitoring dashboard"""

    def __init__(self, api_base_url=None):
        """
        Initialize monitoring dashboard

        Args:
            api_base_url: Base URL of the API (e.g., http://localhost:8000)
        """
        self.api_base_url = api_base_url or "http://localhost:8000"
        self.metrics = {}

    def check_api_health(self):
        """Check API health endpoint"""
        logger.info("Checking API health...")

        try:
            response = requests.get(f"{self.api_base_url}/api/v1/health", timeout=5)
            if response.status_code == 200:
                health = response.json()
                self.metrics["api_health"] = {
                    "status": health.get("status", "unknown"),
                    "database": health.get("database", "unknown"),
                    "timestamp": health.get("timestamp"),
                }
                logger.info(
                    f"API: {health.get('status')}, DB: {health.get('database')}"
                )
                return True
            else:
                self.metrics["api_health"] = {
                    "status": "error",
                    "error": f"HTTP {response.status_code}",
                }
                logger.error(f"API health check failed: {response.status_code}")
                return False
        except Exception as e:
            self.metrics["api_health"] = {"status": "unreachable", "error": str(e)}
            logger.error(f"API unreachable: {e}")
            return False

    def get_cache_stats(self):
        """Get cache statistics"""
        logger.info("Getting cache stats...")

        try:
            # Try API endpoint first
            response = requests.get(
                f"{self.api_base_url}/api/v1/performance/cache-stats", timeout=5
            )
            if response.status_code == 200:
                self.metrics["cache"] = response.json()
                logger.info(
                    f"Cache hit rate: {self.metrics['cache'].get('stats', {}).get('hit_rate', 0):.1%}"
                )
                return True
        except Exception as e:
            logger.warning(f"Could not get cache stats from API: {e}")

        # Fallback to direct cache access
        try:
            stats = cache.get_stats()
            self.metrics["cache"] = {"cache_enabled": True, "stats": stats}
            logger.info(f"Cache hit rate: {stats.get('hit_rate', 0):.1%}")
            return True
        except Exception as e:
            self.metrics["cache"] = {"error": str(e)}
            logger.error(f"Cache stats error: {e}")
            return False

    def get_database_stats(self):
        """Get database statistics"""
        logger.info("Getting database stats...")

        try:
            # Try API endpoint first
            response = requests.get(
                f"{self.api_base_url}/api/v1/performance/database-stats", timeout=5
            )
            if response.status_code == 200:
                self.metrics["database"] = response.json()
                pool = self.metrics["database"].get("pool", {})
                logger.info(
                    f"DB pool: {pool.get('checked_out', 0)}/{pool.get('size', 0)} in use"
                )
                return True
        except Exception as e:
            logger.warning(f"Could not get database stats from API: {e}")

        # Fallback to direct database access
        try:
            db = SessionLocal()
            try:
                # Get pool stats
                pool = engine.pool
                pool_stats = {
                    "size": pool.size(),
                    "checked_in": pool.checkedin(),
                    "checked_out": pool.checkedout(),
                    "overflow": pool.overflow(),
                    "total": pool.size() + pool.overflow(),
                }

                # Verify indexes
                missing = verify_indexes(db)

                self.metrics["database"] = {
                    "pool": pool_stats,
                    "indexes": {
                        "missing": missing,
                        "status": "ok" if not missing else "warning",
                    },
                }

                logger.info(
                    f"DB pool: {pool_stats['checked_out']}/{pool_stats['size']} in use"
                )
                if missing:
                    logger.warning(f"Missing indexes: {missing}")

                return True
            finally:
                db.close()
        except Exception as e:
            self.metrics["database"] = {"error": str(e)}
            logger.error(f"Database stats error: {e}")
            return False

    def get_performance_metrics(self):
        """Get performance metrics"""
        logger.info("Getting performance metrics...")

        try:
            response = requests.get(f"{self.api_base_url}/api/v1/metrics", timeout=5)
            if response.status_code == 200:
                self.metrics["performance"] = response.json()
                perf = self.metrics["performance"]
                logger.info(
                    f"Requests: {perf.get('request_count', 0)}, "
                    f"Avg response: {perf.get('avg_response_time_ms', 0):.0f}ms, "
                    f"Error rate: {perf.get('error_rate', 0):.1%}"
                )
                return True
            else:
                self.metrics["performance"] = {"error": f"HTTP {response.status_code}"}
                return False
        except Exception as e:
            self.metrics["performance"] = {"error": str(e)}
            logger.warning(f"Performance metrics unavailable: {e}")
            return False

    def display_dashboard(self):
        """Display formatted dashboard"""
        print("\n" + "=" * 80)
        print(
            f"NutriPlot AI Monitoring Dashboard - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )
        print("=" * 80)
        print()

        # API Health
        print("API HEALTH")
        print("-" * 80)
        api_health = self.metrics.get("api_health", {})
        if api_health.get("status") == "healthy":
            print(f"✅ Status: {api_health['status'].upper()}")
            print(f"✅ Database: {api_health.get('database', 'unknown')}")
        elif api_health.get("status") == "unreachable":
            print("❌ Status: UNREACHABLE")
            print(f"   Error: {api_health.get('error', 'Unknown')}")
            print(
                "   ⚠️  API server may not be running. Start with: uvicorn main:app --reload"
            )
        else:
            print(f"⚠️  Status: {api_health.get('status', 'unknown').upper()}")
            print(f"   Error: {api_health.get('error', 'N/A')}")
        print()

        # Cache Statistics
        print("CACHE STATISTICS")
        print("-" * 80)
        cache_data = self.metrics.get("cache", {})
        if "stats" in cache_data:
            stats = cache_data["stats"]
            print(f"Enabled: {cache_data.get('cache_enabled', False)}")
            print(f"Size: {stats.get('size', 0)} items")
            print(f"Hits: {stats.get('hits', 0)}")
            print(f"Misses: {stats.get('misses', 0)}")
            hit_rate = stats.get("hit_rate", 0)
            if hit_rate >= 0.8:
                print(f"✅ Hit Rate: {hit_rate:.1%} (excellent)")
            elif hit_rate >= 0.6:
                print(f"⚠️  Hit Rate: {hit_rate:.1%} (good)")
            else:
                print(f"❌ Hit Rate: {hit_rate:.1%} (poor - consider increasing TTL)")
        elif "error" in cache_data:
            print(f"❌ Error: {cache_data['error']}")
        else:
            print("⚠️  Cache stats unavailable")
        print()

        # Database Statistics
        print("DATABASE STATISTICS")
        print("-" * 80)
        db_data = self.metrics.get("database", {})
        if "pool" in db_data:
            pool = db_data["pool"]
            usage_pct = (
                (pool["checked_out"] / pool["size"] * 100) if pool["size"] > 0 else 0
            )
            print(f"Connection Pool:")
            print(f"  Size: {pool['size']}")
            print(f"  In use: {pool['checked_out']}")
            print(f"  Available: {pool['checked_in']}")
            print(f"  Overflow: {pool['overflow']}")

            if usage_pct < 70:
                print(f"  ✅ Usage: {usage_pct:.0f}% (healthy)")
            elif usage_pct < 90:
                print(f"  ⚠️  Usage: {usage_pct:.0f}% (elevated)")
            else:
                print(
                    f"  ❌ Usage: {usage_pct:.0f}% (critical - consider increasing pool size)"
                )

            indexes = db_data.get("indexes", {})
            if indexes.get("missing"):
                print(f"  ❌ Missing indexes: {len(indexes['missing'])}")
                for idx in indexes["missing"][:3]:
                    print(f"     - {idx}")
            else:
                print(f"  ✅ All indexes present")
        elif "error" in db_data:
            print(f"❌ Error: {db_data['error']}")
        else:
            print("⚠️  Database stats unavailable")
        print()

        # Performance Metrics
        print("PERFORMANCE METRICS")
        print("-" * 80)
        perf = self.metrics.get("performance", {})
        if "request_count" in perf:
            print(f"Total requests: {perf.get('request_count', 0):,}")

            avg_time = perf.get("avg_response_time_ms", 0)
            if avg_time < 200:
                print(f"✅ Avg response time: {avg_time:.0f}ms (excellent)")
            elif avg_time < 500:
                print(f"⚠️  Avg response time: {avg_time:.0f}ms (acceptable)")
            else:
                print(f"❌ Avg response time: {avg_time:.0f}ms (slow - investigate)")

            error_rate = perf.get("error_rate", 0)
            if error_rate < 0.01:
                print(f"✅ Error rate: {error_rate:.2%} (healthy)")
            elif error_rate < 0.05:
                print(f"⚠️  Error rate: {error_rate:.2%} (elevated)")
            else:
                print(f"❌ Error rate: {error_rate:.2%} (critical - check logs)")

            if "slow_requests" in perf:
                slow = perf["slow_requests"]
                if slow > 0:
                    print(f"⚠️  Slow requests (>2s): {slow}")
        elif "error" in perf:
            print(f"⚠️  Performance metrics: {perf['error']}")
        else:
            print("⚠️  Performance metrics unavailable (API may be down)")
        print()

        # Recommendations
        print("RECOMMENDATIONS")
        print("-" * 80)
        recommendations = self._generate_recommendations()
        if recommendations:
            for rec in recommendations:
                icon = (
                    "ℹ️"
                    if rec["level"] == "info"
                    else "⚠️" if rec["level"] == "warning" else "❌"
                )
                print(f"{icon} {rec['message']}")
        else:
            print("✅ System is healthy, no recommendations")
        print()
        print("=" * 80)

    def _generate_recommendations(self):
        """Generate recommendations based on metrics"""
        recommendations = []

        # API health
        api = self.metrics.get("api_health", {})
        if api.get("status") == "unreachable":
            recommendations.append(
                {
                    "level": "critical",
                    "message": "API server is not running. Start with: uvicorn main:app --reload",
                }
            )
        elif api.get("status") != "healthy":
            recommendations.append(
                {
                    "level": "warning",
                    "message": "API health check failed. Check logs for errors.",
                }
            )

        # Cache
        cache = self.metrics.get("cache", {}).get("stats", {})
        if cache.get("hit_rate", 1) < 0.6:
            recommendations.append(
                {
                    "level": "info",
                    "message": "Low cache hit rate. Consider increasing TTL values.",
                }
            )

        # Database
        db = self.metrics.get("database", {})
        pool = db.get("pool", {})
        if pool.get("size", 0) > 0:
            usage = pool["checked_out"] / pool["size"]
            if usage > 0.9:
                recommendations.append(
                    {
                        "level": "critical",
                        "message": f"Database pool usage at {usage:.0%}. Increase DB_POOL_SIZE in .env",
                    }
                )

        if db.get("indexes", {}).get("missing"):
            recommendations.append(
                {
                    "level": "critical",
                    "message": "Missing database indexes. Run: python maintenance/review_slow_queries.py",
                }
            )

        # Performance
        perf = self.metrics.get("performance", {})
        if perf.get("avg_response_time_ms", 0) > 500:
            recommendations.append(
                {
                    "level": "warning",
                    "message": "High average response time. Check slow query logs.",
                }
            )

        if perf.get("error_rate", 0) > 0.05:
            recommendations.append(
                {
                    "level": "critical",
                    "message": "High error rate. Run: python maintenance/monitor_errors.py",
                }
            )

        return recommendations

    def run(self):
        """Run full monitoring check"""
        logger.info("Running monitoring dashboard...")

        self.check_api_health()
        self.get_cache_stats()
        self.get_database_stats()
        self.get_performance_metrics()

        self.display_dashboard()

        # Return exit code based on health
        api = self.metrics.get("api_health", {})
        if api.get("status") == "unreachable":
            return 2  # Critical
        elif api.get("status") != "healthy":
            return 1  # Warning
        else:
            return 0  # OK


def main():
    """Main function"""
    import argparse

    parser = argparse.ArgumentParser(description="Display monitoring dashboard")
    parser.add_argument(
        "--url",
        type=str,
        default="http://localhost:8000",
        help="API base URL (default: http://localhost:8000)",
    )

    args = parser.parse_args()

    dashboard = MonitoringDashboard(api_base_url=args.url)
    exit_code = dashboard.run()

    exit(exit_code)


if __name__ == "__main__":
    main()
