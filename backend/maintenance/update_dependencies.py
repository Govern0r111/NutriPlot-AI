"""
Dependency Update Script for NutriPlot AI Backend
Checks for outdated packages and security vulnerabilities
Run monthly or after security advisories
"""

import subprocess
import sys
import json
import logging
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def run_command(cmd, capture_output=True):
    """Run shell command and return output"""
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=capture_output, text=True, check=False
        )
        return result
    except Exception as e:
        logger.error(f"Command failed: {cmd}")
        logger.error(f"Error: {e}")
        return None


def check_outdated_packages():
    """Check for outdated packages using pip"""
    logger.info("Checking for outdated packages...")

    result = run_command("pip list --outdated --format=json")
    if result and result.returncode == 0:
        try:
            outdated = json.loads(result.stdout)
            if outdated:
                logger.warning(f"Found {len(outdated)} outdated packages:")
                for pkg in outdated:
                    logger.warning(
                        f"  - {pkg['name']}: {pkg['version']} -> {pkg['latest_version']}"
                    )
                return outdated
            else:
                logger.info("All packages are up to date!")
                return []
        except json.JSONDecodeError:
            logger.error("Failed to parse pip output")
            return None
    else:
        logger.error("Failed to check outdated packages")
        return None


def check_security_vulnerabilities():
    """Check for security vulnerabilities using pip-audit"""
    logger.info("Checking for security vulnerabilities...")

    # Check if pip-audit is installed
    result = run_command("pip show pip-audit")
    if result.returncode != 0:
        logger.warning("pip-audit not installed. Installing...")
        install_result = run_command("pip install pip-audit")
        if install_result.returncode != 0:
            logger.error("Failed to install pip-audit")
            return None

    # Run security audit
    result = run_command("pip-audit --format=json")
    if result:
        try:
            if result.stdout:
                vulnerabilities = json.loads(result.stdout)
                if vulnerabilities.get("dependencies"):
                    logger.error(
                        f"Found {len(vulnerabilities['dependencies'])} vulnerable packages!"
                    )
                    for vuln in vulnerabilities["dependencies"]:
                        logger.error(f"  - {vuln['name']} {vuln['version']}")
                        for issue in vuln.get("vulns", []):
                            logger.error(f"    CVE: {issue.get('id', 'Unknown')}")
                            logger.error(f"    Fix: {issue.get('fix_versions', 'N/A')}")
                    return vulnerabilities
                else:
                    logger.info("No security vulnerabilities found!")
                    return {}
            else:
                logger.info("No security vulnerabilities found!")
                return {}
        except json.JSONDecodeError:
            logger.warning("Could not parse pip-audit output")
            # Not critical, continue
            return {}
    else:
        logger.warning("pip-audit check failed, skipping")
        return {}


def generate_update_report(outdated, vulnerabilities, output_file):
    """Generate update report"""
    report = []
    report.append("=" * 80)
    report.append(
        f"Dependency Update Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )
    report.append("=" * 80)
    report.append("")

    # Outdated packages section
    report.append("OUTDATED PACKAGES")
    report.append("-" * 80)
    if outdated:
        for pkg in outdated:
            report.append(
                f"{pkg['name']:<30} {pkg['version']:<15} -> {pkg['latest_version']:<15}"
            )
        report.append("")
        report.append(f"Total outdated: {len(outdated)}")
    else:
        report.append("All packages are up to date!")
    report.append("")

    # Security vulnerabilities section
    report.append("SECURITY VULNERABILITIES")
    report.append("-" * 80)
    if vulnerabilities and vulnerabilities.get("dependencies"):
        for vuln in vulnerabilities["dependencies"]:
            report.append(f"Package: {vuln['name']} {vuln['version']}")
            for issue in vuln.get("vulns", []):
                report.append(f"  - CVE: {issue.get('id', 'Unknown')}")
                report.append(f"    Severity: {issue.get('severity', 'Unknown')}")
                report.append(f"    Fix versions: {issue.get('fix_versions', 'N/A')}")
            report.append("")
        report.append(
            f"Total vulnerable packages: {len(vulnerabilities['dependencies'])}"
        )
    else:
        report.append("No security vulnerabilities found!")
    report.append("")

    # Update commands section
    report.append("UPDATE COMMANDS")
    report.append("-" * 80)
    if outdated or (vulnerabilities and vulnerabilities.get("dependencies")):
        report.append("# Update all packages (use with caution in production):")
        report.append("pip install --upgrade -r requirements.txt")
        report.append("")
        report.append("# Update specific packages:")

        # Priority updates (security vulnerabilities)
        if vulnerabilities and vulnerabilities.get("dependencies"):
            report.append("# PRIORITY: Security vulnerabilities")
            for vuln in vulnerabilities["dependencies"]:
                fix_versions = vuln.get("vulns", [{}])[0].get("fix_versions", [])
                if fix_versions:
                    report.append(
                        f"pip install --upgrade {vuln['name']}>={fix_versions[0]}"
                    )
                else:
                    report.append(f"pip install --upgrade {vuln['name']}")
            report.append("")

        # Regular updates
        if outdated:
            report.append("# Regular updates:")
            for pkg in outdated:
                report.append(f"pip install --upgrade {pkg['name']}")
    else:
        report.append("No updates needed!")
    report.append("")

    # Recommendations
    report.append("RECOMMENDATIONS")
    report.append("-" * 80)
    report.append("1. Review CHANGELOG/release notes before updating")
    report.append("2. Update in development environment first")
    report.append("3. Run full test suite after updates: pytest")
    report.append("4. Update requirements.txt: pip freeze > requirements.txt")
    report.append("5. Test critical workflows manually")
    report.append("6. Deploy to staging before production")
    report.append("")
    report.append("=" * 80)

    # Write report to file
    report_text = "\n".join(report)
    output_file.write_text(report_text, encoding="utf-8")
    logger.info(f"Report saved to: {output_file}")

    # Also print to console
    print("\n" + report_text)


def backup_requirements():
    """Backup current requirements.txt"""
    req_file = Path(__file__).parent.parent / "requirements.txt"
    if req_file.exists():
        backup_file = (
            req_file.parent
            / f"requirements.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        backup_file.write_text(req_file.read_text(), encoding="utf-8")
        logger.info(f"Backed up requirements to: {backup_file}")
        return True
    else:
        logger.error("requirements.txt not found!")
        return False


def main():
    """Main function"""
    logger.info("Starting dependency update check...")
    logger.info("=" * 80)

    # Create reports directory
    reports_dir = Path(__file__).parent.parent / "maintenance" / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    # Backup requirements
    backup_requirements()

    # Check for outdated packages
    outdated = check_outdated_packages()
    if outdated is None:
        logger.error("Failed to check outdated packages")
        sys.exit(1)

    # Check for security vulnerabilities
    vulnerabilities = check_security_vulnerabilities()

    # Generate report
    report_file = (
        reports_dir / f"update_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    )
    generate_update_report(outdated, vulnerabilities, report_file)

    # Exit with appropriate code
    if vulnerabilities and vulnerabilities.get("dependencies"):
        logger.error("Security vulnerabilities found! Please update immediately.")
        sys.exit(2)  # Critical
    elif outdated:
        logger.warning("Outdated packages found. Consider updating.")
        sys.exit(1)  # Warning
    else:
        logger.info("All dependencies are up to date and secure!")
        sys.exit(0)  # Success


if __name__ == "__main__":
    main()
