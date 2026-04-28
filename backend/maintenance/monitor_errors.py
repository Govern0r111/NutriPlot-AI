"""
Error Monitoring Script for NutriPlot AI Backend
Analyzes error logs and Sentry data to identify issues
Run daily or when investigating production issues
"""

import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter, defaultdict
import re

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class ErrorMonitor:
    """Monitor and analyze application errors"""

    def __init__(self, log_dir: Path, lookback_hours: int = 24):
        """
        Initialize error monitor

        Args:
            log_dir: Directory containing log files
            lookback_hours: Hours to look back (default 24)
        """
        self.log_dir = log_dir
        self.lookback_hours = lookback_hours
        self.cutoff_time = datetime.now() - timedelta(hours=lookback_hours)
        self.errors = []
        self.warnings = []

    def parse_log_file(self, log_file: Path):
        """Parse a single log file"""
        logger.info(f"Parsing: {log_file.name}")

        try:
            with open(log_file, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        # Try to parse as JSON (structured logs)
                        log_entry = json.loads(line.strip())
                        timestamp_str = log_entry.get("timestamp", "")

                        # Parse timestamp
                        try:
                            timestamp = datetime.fromisoformat(
                                timestamp_str.replace("Z", "+00:00")
                            )
                        except:
                            continue

                        # Skip if too old
                        if timestamp < self.cutoff_time:
                            continue

                        # Collect errors and warnings
                        level = log_entry.get("level", "")
                        if level == "ERROR":
                            self.errors.append(log_entry)
                        elif level == "WARNING":
                            self.warnings.append(log_entry)

                    except json.JSONDecodeError:
                        # Plain text log line, check for ERROR/WARNING
                        if "ERROR" in line:
                            # Extract timestamp from plain text
                            timestamp_match = re.search(
                                r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})", line
                            )
                            if timestamp_match:
                                try:
                                    timestamp = datetime.strptime(
                                        timestamp_match.group(1), "%Y-%m-%d %H:%M:%S"
                                    )
                                    if timestamp >= self.cutoff_time:
                                        self.errors.append(
                                            {
                                                "timestamp": timestamp.isoformat(),
                                                "level": "ERROR",
                                                "message": line.strip(),
                                            }
                                        )
                                except:
                                    pass
                        elif "WARNING" in line:
                            timestamp_match = re.search(
                                r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})", line
                            )
                            if timestamp_match:
                                try:
                                    timestamp = datetime.strptime(
                                        timestamp_match.group(1), "%Y-%m-%d %H:%M:%S"
                                    )
                                    if timestamp >= self.cutoff_time:
                                        self.warnings.append(
                                            {
                                                "timestamp": timestamp.isoformat(),
                                                "level": "WARNING",
                                                "message": line.strip(),
                                            }
                                        )
                                except:
                                    pass
        except Exception as e:
            logger.error(f"Failed to parse {log_file}: {e}")

    def analyze_errors(self):
        """Analyze collected errors"""
        if not self.errors:
            logger.info("No errors found in the lookback period!")
            return {}

        # Group by error type
        error_types = Counter()
        error_endpoints = Counter()
        error_users = Counter()
        error_details = defaultdict(list)

        for error in self.errors:
            message = error.get("message", "")

            # Extract error type
            error_type = self._extract_error_type(message)
            error_types[error_type] += 1
            error_details[error_type].append(error)

            # Extract endpoint if available
            endpoint = error.get("endpoint") or self._extract_endpoint(message)
            if endpoint:
                error_endpoints[endpoint] += 1

            # Extract user if available
            user_id = error.get("user_id")
            if user_id:
                error_users[user_id] += 1

        return {
            "total_errors": len(self.errors),
            "error_types": dict(error_types),
            "error_endpoints": dict(error_endpoints),
            "error_users": dict(error_users),
            "error_details": dict(error_details),
        }

    def analyze_warnings(self):
        """Analyze collected warnings"""
        if not self.warnings:
            logger.info("No warnings found in the lookback period!")
            return {}

        warning_types = Counter()

        for warning in self.warnings:
            message = warning.get("message", "")
            warning_type = self._extract_error_type(message)
            warning_types[warning_type] += 1

        return {
            "total_warnings": len(self.warnings),
            "warning_types": dict(warning_types),
        }

    def _extract_error_type(self, message: str) -> str:
        """Extract error type from message"""
        # Common error patterns
        if "ValidationError" in message or "validation" in message.lower():
            return "Validation Error"
        elif "AuthenticationError" in message or "401" in message:
            return "Authentication Error"
        elif "AuthorizationError" in message or "403" in message:
            return "Authorization Error"
        elif "NotFoundError" in message or "404" in message:
            return "Not Found Error"
        elif "DatabaseError" in message or "database" in message.lower():
            return "Database Error"
        elif "StorageError" in message or "storage" in message.lower():
            return "Storage Error"
        elif (
            "MLError" in message
            or "model" in message.lower()
            or "inference" in message.lower()
        ):
            return "ML Inference Error"
        elif "TimeoutError" in message or "timeout" in message.lower():
            return "Timeout Error"
        elif "RateLimitExceeded" in message or "429" in message:
            return "Rate Limit Error"
        elif "500" in message or "Internal Server Error" in message:
            return "Internal Server Error"
        else:
            return "Unknown Error"

    def _extract_endpoint(self, message: str) -> str:
        """Extract endpoint from message"""
        # Try to extract API endpoint
        match = re.search(r"/api/v\d+/[\w/-]+", message)
        if match:
            return match.group(0)
        return None

    def run(self):
        """Run error monitoring"""
        logger.info(f"Analyzing logs from last {self.lookback_hours} hours...")
        logger.info(f"Cutoff time: {self.cutoff_time.isoformat()}")

        # Find all log files
        log_files = list(self.log_dir.glob("*.log"))
        if not log_files:
            logger.warning(f"No log files found in {self.log_dir}")
            return None

        # Parse all log files
        for log_file in log_files:
            self.parse_log_file(log_file)

        # Analyze
        error_analysis = self.analyze_errors()
        warning_analysis = self.analyze_warnings()

        return {
            "errors": error_analysis,
            "warnings": warning_analysis,
            "lookback_hours": self.lookback_hours,
            "analysis_time": datetime.now().isoformat(),
        }


def generate_error_report(analysis, output_file: Path):
    """Generate error monitoring report"""
    report = []
    report.append("=" * 80)
    report.append(
        f"Error Monitoring Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )
    report.append("=" * 80)
    report.append(f"Lookback period: {analysis['lookback_hours']} hours")
    report.append("")

    # Error summary
    errors = analysis["errors"]
    report.append("ERROR SUMMARY")
    report.append("-" * 80)
    if errors:
        report.append(f"Total errors: {errors.get('total_errors', 0)}")
        report.append("")

        # Error types
        report.append("Errors by type:")
        for error_type, count in sorted(
            errors.get("error_types", {}).items(), key=lambda x: x[1], reverse=True
        ):
            report.append(f"  {error_type:<30} {count:>5}")
        report.append("")

        # Error endpoints
        if errors.get("error_endpoints"):
            report.append("Errors by endpoint:")
            for endpoint, count in sorted(
                errors.get("error_endpoints", {}).items(),
                key=lambda x: x[1],
                reverse=True,
            )[
                :10
            ]:  # Top 10
                report.append(f"  {endpoint:<50} {count:>5}")
            report.append("")

        # Error users
        if errors.get("error_users"):
            report.append("Errors by user:")
            for user_id, count in sorted(
                errors.get("error_users", {}).items(), key=lambda x: x[1], reverse=True
            )[
                :10
            ]:  # Top 10
                report.append(f"  User {user_id:<40} {count:>5}")
            report.append("")
    else:
        report.append("No errors found!")
    report.append("")

    # Warning summary
    warnings = analysis["warnings"]
    report.append("WARNING SUMMARY")
    report.append("-" * 80)
    if warnings:
        report.append(f"Total warnings: {warnings.get('total_warnings', 0)}")
        report.append("")

        report.append("Warnings by type:")
        for warning_type, count in sorted(
            warnings.get("warning_types", {}).items(), key=lambda x: x[1], reverse=True
        ):
            report.append(f"  {warning_type:<30} {count:>5}")
        report.append("")
    else:
        report.append("No warnings found!")
    report.append("")

    # Recommendations
    report.append("RECOMMENDATIONS")
    report.append("-" * 80)

    if errors and errors.get("total_errors", 0) > 0:
        error_types = errors.get("error_types", {})

        if error_types.get("Database Error", 0) > 10:
            report.append("⚠️  HIGH: Many database errors detected!")
            report.append("   - Check database connection")
            report.append("   - Review slow query logs")
            report.append("   - Check connection pool settings")
            report.append("")

        if error_types.get("ML Inference Error", 0) > 5:
            report.append("⚠️  MEDIUM: ML inference errors detected!")
            report.append("   - Verify model file exists")
            report.append("   - Check model version compatibility")
            report.append("   - Review input image formats")
            report.append("")

        if error_types.get("Storage Error", 0) > 5:
            report.append("⚠️  MEDIUM: Storage errors detected!")
            report.append("   - Check Supabase credentials")
            report.append("   - Verify storage bucket permissions")
            report.append("   - Check network connectivity")
            report.append("")

        if error_types.get("Rate Limit Error", 0) > 20:
            report.append("⚠️  INFO: Rate limiting active")
            report.append("   - Consider increasing limits for legitimate users")
            report.append("   - Review rate limit configurations")
            report.append("")

        if error_types.get("Validation Error", 0) > 50:
            report.append("⚠️  INFO: Many validation errors")
            report.append("   - May indicate API abuse or documentation issues")
            report.append("   - Review API documentation clarity")
            report.append("")
    else:
        report.append("✅ No critical issues detected!")

    report.append("")
    report.append("NEXT STEPS")
    report.append("-" * 80)
    report.append("1. Review Sentry dashboard for detailed stack traces")
    report.append("2. Check slow query logs: python maintenance/review_slow_queries.py")
    report.append(
        "3. Monitor database performance: GET /api/v1/performance/database-stats"
    )
    report.append("4. Review recent code changes if error rate increased")
    report.append("")
    report.append("=" * 80)

    # Write report
    report_text = "\n".join(report)
    output_file.write_text(report_text, encoding="utf-8")
    logger.info(f"Report saved to: {output_file}")

    # Print to console
    print("\n" + report_text)

    # Return severity
    if errors and errors.get("total_errors", 0) > 100:
        return "CRITICAL"
    elif errors and errors.get("total_errors", 0) > 10:
        return "WARNING"
    else:
        return "OK"


def main():
    """Main function"""
    import argparse

    parser = argparse.ArgumentParser(description="Monitor application errors")
    parser.add_argument(
        "--hours", type=int, default=24, help="Hours to look back (default: 24)"
    )
    parser.add_argument(
        "--log-dir",
        type=str,
        default="../logs",
        help="Log directory path (default: ../logs)",
    )

    args = parser.parse_args()

    # Resolve log directory
    log_dir = Path(__file__).parent.parent / args.log_dir
    if not log_dir.exists():
        logger.error(f"Log directory not found: {log_dir}")
        logger.info("Creating logs directory...")
        log_dir.mkdir(parents=True, exist_ok=True)
        logger.info("Note: No logs to analyze yet. Run the application first.")
        return

    # Create reports directory
    reports_dir = Path(__file__).parent.parent / "maintenance" / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    # Run analysis
    monitor = ErrorMonitor(log_dir, lookback_hours=args.hours)
    analysis = monitor.run()

    if analysis:
        # Generate report
        report_file = (
            reports_dir / f"error_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        severity = generate_error_report(analysis, report_file)

        # Exit with appropriate code
        if severity == "CRITICAL":
            logger.error("Critical error rate detected!")
            exit(2)
        elif severity == "WARNING":
            logger.warning("Elevated error rate detected")
            exit(1)
        else:
            logger.info("Error rate normal")
            exit(0)
    else:
        logger.info("No analysis data available")
        exit(0)


if __name__ == "__main__":
    main()
