"""
Test Phase 16 Logging Implementation

Tests:
1. Basic logger functionality
2. Request logging middleware
3. Performance monitoring middleware
4. Database query logging
5. Sentry integration (mock)
"""
import sys
import json
from pathlib import Path

def test_logger():
    """Test basic logger functionality"""
    print("\n=== Testing Basic Logger ===")
    from utils.logger import get_logger, create_logger_with_context
    
    logger = get_logger(__name__)
    logger.info("Basic logger test")
    
    # Test logger with context
    context_logger = create_logger_with_context(
        __name__,
        request_id="test-req-123",
        user_id="test-user-456"
    )
    context_logger.info("Logger with context test")
    
    print("✓ Basic logger works")
    return True


def test_log_file():
    """Test that log file was created and contains entries"""
    print("\n=== Testing Log File ===")
    log_file = Path("logs/nutriplot.log")
    
    if not log_file.exists():
        print("✗ Log file not found")
        return False
    
    # Read last few lines
    with open(log_file, 'r') as f:
        lines = f.readlines()
    
    if len(lines) == 0:
        print("✗ Log file is empty")
        return False
    
    # Verify JSON format
    try:
        last_log = json.loads(lines[-1])
        print(f"✓ Log file exists with {len(lines)} entries")
        print(f"  Last log: {last_log.get('message', 'N/A')}")
        return True
    except json.JSONDecodeError:
        print("✗ Log file is not valid JSON")
        return False


def test_request_logger():
    """Test request logging middleware"""
    print("\n=== Testing Request Logger ===")
    try:
        from utils.request_logger import RequestLoggingMiddleware, PerformanceMonitoringMiddleware
        
        # Create mock app
        from fastapi import FastAPI
        app = FastAPI()
        
        # Add middleware
        app.add_middleware(RequestLoggingMiddleware)
        perf_monitor = PerformanceMonitoringMiddleware(app)
        
        # Check metrics
        stats = perf_monitor.get_stats()
        print(f"✓ Performance monitor initialized: {stats}")
        return True
    except Exception as e:
        print(f"✗ Request logger error: {e}")
        return False


def test_db_logger():
    """Test database logger"""
    print("\n=== Testing Database Logger ===")
    try:
        from utils.db_logger import log_db_operation
        
        @log_db_operation("test_operation")
        def test_func():
            return "test_result"
        
        result = test_func()
        print(f"✓ Database logger decorator works: {result}")
        return True
    except Exception as e:
        print(f"✗ Database logger error: {e}")
        return False


def test_sentry_integration():
    """Test Sentry integration (without actual connection)"""
    print("\n=== Testing Sentry Integration ===")
    try:
        from utils.sentry_integration import init_sentry, capture_message
        from config import settings
        
        # Sentry should not initialize without DSN
        init_sentry()
        
        if not settings.ENABLE_SENTRY:
            print("✓ Sentry properly disabled (no DSN configured)")
            return True
        else:
            print("✓ Sentry initialized")
            return True
    except Exception as e:
        print(f"✗ Sentry integration error: {e}")
        return False


def test_config():
    """Test logging configuration"""
    print("\n=== Testing Configuration ===")
    try:
        from config import settings
        
        print(f"  LOG_LEVEL: {settings.LOG_LEVEL}")
        print(f"  LOG_FORMAT: {settings.LOG_FORMAT}")
        print(f"  LOG_FILE: {settings.LOG_FILE}")
        print(f"  ENABLE_REQUEST_LOGGING: {settings.ENABLE_REQUEST_LOGGING}")
        print(f"  ENABLE_DB_LOGGING: {settings.ENABLE_DB_LOGGING}")
        print(f"  ENABLE_PERFORMANCE_LOGGING: {settings.ENABLE_PERFORMANCE_LOGGING}")
        print(f"  ENABLE_SENTRY: {settings.ENABLE_SENTRY}")
        print(f"  SLOW_QUERY_THRESHOLD: {settings.SLOW_QUERY_THRESHOLD}s")
        print(f"  SLOW_REQUEST_THRESHOLD: {settings.SLOW_REQUEST_THRESHOLD}s")
        print("✓ All configuration variables present")
        return True
    except Exception as e:
        print(f"✗ Configuration error: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("Phase 16 Logging Implementation Test Suite")
    print("=" * 60)
    
    tests = [
        ("Configuration", test_config),
        ("Basic Logger", test_logger),
        ("Log File", test_log_file),
        ("Request Logger", test_request_logger),
        ("Database Logger", test_db_logger),
        ("Sentry Integration", test_sentry_integration),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n✗ {name} test failed with exception: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status:8s} - {name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Phase 16 is working correctly.")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
