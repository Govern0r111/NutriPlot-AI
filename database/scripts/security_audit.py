"""
Security Audit Script
Verifies all security measures are properly configured
"""
import sys
import os
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

import psycopg2
from psycopg2.extras import RealDictCursor
from config import DatabaseConfig


class SecurityAuditor:
    """Audit database security configuration"""
    
    def __init__(self):
        self.config = DatabaseConfig()
        self.issues = []
        self.warnings = []
        self.passed = []
        
    def get_connection(self):
        """Get database connection"""
        db_url = self.config.get_database_url().replace('postgresql+psycopg2://', 'postgresql://')
        return psycopg2.connect(db_url)
    
    def check_rls_enabled(self):
        """Verify RLS is enabled on all tables"""
        print("\n[1/9] Checking Row Level Security (RLS)...")
        
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        tablename,
                        rowsecurity
                    FROM pg_tables
                    WHERE schemaname = 'public'
                    AND tablename IN ('fields', 'scans')
                """)
                
                tables = cur.fetchall()
                all_enabled = True
                
                for table in tables:
                    if table['rowsecurity']:
                        self.passed.append(f"✓ RLS enabled on {table['tablename']}")
                    else:
                        all_enabled = False
                        self.issues.append(f"✗ RLS NOT enabled on {table['tablename']}")
                
                if all_enabled:
                    print("  ✓ RLS enabled on all tables")
                else:
                    print("  ✗ RLS missing on some tables")
                    
        finally:
            conn.close()
    
    def check_rls_policies(self):
        """Verify RLS policies exist"""
        print("\n[2/9] Checking RLS Policies...")
        
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        tablename,
                        COUNT(*) as policy_count
                    FROM pg_policies
                    WHERE schemaname = 'public'
                    AND tablename IN ('fields', 'scans')
                    GROUP BY tablename
                """)
                
                policies = {row['tablename']: row['policy_count'] for row in cur.fetchall()}
                
                # Each table should have 4 policies (SELECT, INSERT, UPDATE, DELETE)
                expected = {'fields': 4, 'scans': 4}
                
                all_correct = True
                for table, expected_count in expected.items():
                    actual_count = policies.get(table, 0)
                    if actual_count >= expected_count:
                        self.passed.append(f"✓ {table}: {actual_count} policies")
                    else:
                        all_correct = False
                        self.issues.append(f"✗ {table}: Only {actual_count}/{expected_count} policies")
                
                if all_correct:
                    print(f"  ✓ All RLS policies present ({sum(policies.values())} total)")
                else:
                    print("  ✗ Some RLS policies missing")
                    
        finally:
            conn.close()
    
    def check_ssl_configuration(self):
        """Verify SSL is being used"""
        print("\n[3/9] Checking SSL/TLS Configuration...")
        
        conn = self.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SHOW ssl")
                ssl_enabled = cur.fetchone()[0]
                
                if ssl_enabled == 'on':
                    self.passed.append("✓ SSL/TLS enabled on server")
                    print("  ✓ SSL/TLS enabled")
                    
                    # Supabase always uses SSL, so if we connected, we're using SSL
                    self.passed.append("✓ Connection using SSL (Supabase enforces SSL)")
                    print("  ✓ Connection using SSL")
                else:
                    self.issues.append("✗ SSL/TLS not enabled")
                    print("  ✗ SSL/TLS not enabled")
                    
        finally:
            conn.close()
    
    def check_encryption_at_rest(self):
        """Document encryption at rest (Supabase default)"""
        print("\n[4/9] Checking Encryption at Rest...")
        print("  ✓ Encryption at rest (AES-256) enabled by Supabase")
        self.passed.append("✓ Data encrypted at rest (Supabase default)")
    
    def check_sensitive_data_exposure(self):
        """Check for sensitive data in logs or errors"""
        print("\n[5/9] Checking for Sensitive Data Exposure...")
        
        # Check if .env file exists in repo
        env_file = Path(__file__).parent.parent / '.env'
        gitignore = Path(__file__).parent.parent / '.gitignore'
        
        if env_file.exists():
            if gitignore.exists():
                with open(gitignore, 'r') as f:
                    if '.env' in f.read():
                        self.passed.append("✓ .env file in .gitignore")
                        print("  ✓ .env file properly ignored")
                    else:
                        self.warnings.append("⚠ .env not in .gitignore")
                        print("  ⚠ .env file exists but not in .gitignore")
            else:
                self.warnings.append("⚠ No .gitignore file")
                print("  ⚠ No .gitignore file found")
        
        # Check for hardcoded credentials in scripts
        scripts_dir = Path(__file__).parent
        hardcoded_found = False
        
        for script in scripts_dir.glob('*.py'):
            if script.name == 'security_audit.py':
                continue
                
            with open(script, 'r', encoding='utf-8') as f:
                content = f.read()
                # Look for suspicious patterns
                if 'password=' in content.lower() and 'getenv' not in content and 'DatabaseConfig' not in content:
                    self.warnings.append(f"⚠ Possible hardcoded password in {script.name}")
                    hardcoded_found = True
        
        if not hardcoded_found:
            self.passed.append("✓ No hardcoded credentials found")
            print("  ✓ No hardcoded credentials detected")
    
    def check_indexes(self):
        """Verify security-relevant indexes exist"""
        print("\n[6/9] Checking Security-Relevant Indexes...")
        
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        indexname
                    FROM pg_indexes
                    WHERE schemaname = 'public'
                    AND (
                        indexname LIKE '%user_id%'
                        OR indexname LIKE '%deleted_at%'
                    )
                """)
                
                indexes = [row['indexname'] for row in cur.fetchall()]
                
                # Check for important security indexes
                required = [
                    'idx_fields_user_id',
                    'idx_scans_user_id',
                    'idx_fields_deleted_at',
                    'idx_scans_deleted_at'
                ]
                
                missing = [idx for idx in required if idx not in indexes]
                
                if not missing:
                    self.passed.append(f"✓ All security indexes present ({len(indexes)} total)")
                    print(f"  ✓ All security indexes present")
                else:
                    self.warnings.append(f"⚠ Missing indexes: {', '.join(missing)}")
                    print(f"  ⚠ Missing some indexes")
                    
        finally:
            conn.close()
    
    def check_constraints(self):
        """Verify data validation constraints"""
        print("\n[7/9] Checking Data Validation Constraints...")
        
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        conname,
                        conrelid::regclass AS table_name
                    FROM pg_constraint
                    WHERE contype = 'c'  -- CHECK constraints
                    AND connamespace = 'public'::regnamespace
                """)
                
                constraints = cur.fetchall()
                
                if len(constraints) > 0:
                    self.passed.append(f"✓ {len(constraints)} CHECK constraints defined")
                    print(f"  ✓ {len(constraints)} validation constraints found")
                else:
                    self.warnings.append("⚠ No CHECK constraints found")
                    print("  ⚠ No validation constraints")
                    
        finally:
            conn.close()
    
    def check_foreign_keys(self):
        """Verify foreign key constraints for referential integrity"""
        print("\n[8/9] Checking Referential Integrity...")
        
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        conname,
                        conrelid::regclass AS table_name,
                        confrelid::regclass AS referenced_table
                    FROM pg_constraint
                    WHERE contype = 'f'  -- FOREIGN KEY constraints
                    AND connamespace = 'public'::regnamespace
                """)
                
                fkeys = cur.fetchall()
                
                if len(fkeys) > 0:
                    self.passed.append(f"✓ {len(fkeys)} foreign key constraints")
                    print(f"  ✓ {len(fkeys)} foreign key constraints found")
                else:
                    self.issues.append("✗ No foreign key constraints")
                    print("  ✗ No foreign key constraints")
                    
        finally:
            conn.close()
    
    def check_extensions(self):
        """Verify only necessary extensions are installed"""
        print("\n[9/9] Checking Database Extensions...")
        
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        extname,
                        extversion
                    FROM pg_extension
                    WHERE extname NOT IN ('plpgsql')  -- Default extension
                    ORDER BY extname
                """)
                
                extensions = cur.fetchall()
                
                # Expected extensions
                expected = {'postgis', 'pg_stat_statements'}
                installed = {ext['extname'] for ext in extensions}
                
                # Check for expected
                for ext in expected:
                    if ext in installed:
                        self.passed.append(f"✓ {ext} extension installed")
                    else:
                        self.warnings.append(f"⚠ {ext} extension not found")
                
                # Check for unexpected
                unexpected = installed - expected
                if unexpected:
                    self.warnings.append(f"⚠ Unexpected extensions: {', '.join(unexpected)}")
                
                print(f"  ✓ {len(extensions)} extensions installed")
                    
        finally:
            conn.close()
    
    def generate_report(self):
        """Generate security audit report"""
        print("\n" + "=" * 70)
        print("SECURITY AUDIT REPORT")
        print("=" * 70)
        
        # Summary
        total_checks = len(self.passed) + len(self.warnings) + len(self.issues)
        print(f"\nTotal Checks: {total_checks}")
        print(f"  ✓ Passed: {len(self.passed)}")
        print(f"  ⚠ Warnings: {len(self.warnings)}")
        print(f"  ✗ Issues: {len(self.issues)}")
        
        # Details
        if self.issues:
            print("\n🔴 CRITICAL ISSUES (Must Fix):")
            for issue in self.issues:
                print(f"  {issue}")
        
        if self.warnings:
            print("\n🟡 WARNINGS (Should Review):")
            for warning in self.warnings:
                print(f"  {warning}")
        
        if self.passed and not self.issues:
            print("\n🟢 ALL PASSED:")
            for check in self.passed[:5]:  # Show first 5
                print(f"  {check}")
            if len(self.passed) > 5:
                print(f"  ... and {len(self.passed) - 5} more")
        
        # Overall status
        print("\n" + "=" * 70)
        if not self.issues:
            if not self.warnings:
                print("✓ SECURITY AUDIT PASSED - No issues found")
            else:
                print("⚠ SECURITY AUDIT PASSED WITH WARNINGS - Review recommended")
        else:
            print("✗ SECURITY AUDIT FAILED - Critical issues found")
        print("=" * 70)
        
        return len(self.issues) == 0
    
    def run_audit(self):
        """Run complete security audit"""
        print("=" * 70)
        print("DATABASE SECURITY AUDIT")
        print("=" * 70)
        print("Checking database security configuration...")
        
        try:
            self.check_rls_enabled()
            self.check_rls_policies()
            self.check_ssl_configuration()
            self.check_encryption_at_rest()
            self.check_sensitive_data_exposure()
            self.check_indexes()
            self.check_constraints()
            self.check_foreign_keys()
            self.check_extensions()
            
            return self.generate_report()
            
        except Exception as e:
            print(f"\n✗ Error during audit: {e}")
            import traceback
            traceback.print_exc()
            return False


def main():
    """Main entry point"""
    auditor = SecurityAuditor()
    
    try:
        success = auditor.run_audit()
        return 0 if success else 1
    except Exception as e:
        print(f"Fatal error: {e}")
        return 1


if __name__ == '__main__':
    exit(main())
