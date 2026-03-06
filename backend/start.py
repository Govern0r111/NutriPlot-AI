"""
NutriPlot AI Backend - Production & Development Server Launcher

This script provides flexible server startup for different environments:
- Development: Hot reload, debug logging, .env file
- Production: Multiple workers, optimized settings, .env.production file

Usage:
    python start.py                          # Development mode (default)
    python start.py --env development        # Development mode (explicit)
    python start.py --env production         # Production mode
    python start.py --workers 4              # Custom worker count
    python start.py --port 8080              # Custom port
"""
import sys
import os
import argparse
from pathlib import Path


def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="NutriPlot AI Backend Server",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python start.py                           # Development with auto-reload
  python start.py --env production          # Production with 4 workers
  python start.py --env production --workers 8  # Production with 8 workers
  python start.py --port 8080               # Custom port
  python start.py --host 127.0.0.1          # Localhost only
        """
    )
    
    parser.add_argument(
        "--env",
        choices=["development", "production"],
        default="development",
        help="Environment mode (default: development)"
    )
    
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Server host (default: 0.0.0.0)"
    )
    
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Server port (default: 8000)"
    )
    
    parser.add_argument(
        "--workers",
        type=int,
        default=None,
        help="Number of worker processes (production only, default: 4)"
    )
    
    parser.add_argument(
        "--no-checks",
        action="store_true",
        help="Skip environment validation checks"
    )
    
    return parser.parse_args()


def check_env_file(env_mode):
    """Check if appropriate .env file exists and has required variables"""
    # .env now lives in the project root (one level up from backend/)
    root_dir = Path(__file__).parent.parent
    env_file = ".env.production" if env_mode == "production" else ".env"
    env_path = root_dir / env_file
    
    if not env_path.exists():
        print(f"❌ {env_file} file not found at {env_path}!")
        print(f"   Create it from .env.example")
        if env_mode == "production":
            print("   Use .env.production template for production settings")
        return False
    
    with open(env_path, encoding="utf-8") as f:
        content = f.read()
    
    # Check for required variables
    required = [
        "DATABASE_URL",
        "JWT_SECRET_KEY",
        "SUPABASE_URL",
        "SUPABASE_KEY"
    ]
    
    # Check for placeholder values
    missing = []
    for var in required:
        if f"{var}=" not in content:
            missing.append(var)
        elif any(placeholder in content for placeholder in [
            f"{var}=your",
            f"{var}=https://your",
            f"{var}=CHANGE_THIS"
        ]):
            missing.append(f"{var} (placeholder value)")
    
    if missing:
        print(f"⚠️  Missing or placeholder values in {env_file}:")
        for var in missing:
            print(f"   - {var}")
        print(f"\n   Update {env_file} with your actual credentials")
        return False
    
    # Production-specific checks
    if env_mode == "production":
        if "DEBUG=True" in content or "DEBUG=true" in content:
            print("⚠️  WARNING: DEBUG is enabled in production!")
            print("   Set DEBUG=False in .env.production")
            return False
        
        if "JWT_SECRET_KEY=your-secret-key" in content:
            print("⚠️  WARNING: Using default JWT secret in production!")
            print("   Generate secure key: python -c \"import secrets; print(secrets.token_urlsafe(64))\"")
            return False
    
    print(f"✅ {env_file} file configured")
    return True


def check_dependencies():
    """Check if required packages are installed"""
    try:
        import fastapi
        import supabase
        import uvicorn
        import sqlalchemy
        import alembic
        print("✅ Python dependencies installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependencies: {e}")
        print("   Run: pip install -r requirements.txt")
        return False


def check_migrations():
    """Check if database migrations are up to date"""
    try:
        from alembic.config import Config
        from alembic.script import ScriptDirectory
        from alembic.runtime.migration import MigrationContext
        from sqlalchemy import create_engine
        from config import settings
        
        # Get current migration version from database
        engine = create_engine(settings.DATABASE_URL)
        with engine.connect() as conn:
            context = MigrationContext.configure(conn)
            current_rev = context.get_current_revision()
        
        # Get latest migration version from code
        alembic_cfg = Config("alembic.ini")
        script = ScriptDirectory.from_config(alembic_cfg)
        head_rev = script.get_current_head()
        
        if current_rev == head_rev:
            print(f"✅ Database migrations up to date ({current_rev[:8]})")
            return True
        else:
            print(f"⚠️  Database migration mismatch!")
            print(f"   Database: {current_rev[:8] if current_rev else 'None'}")
            print(f"   Code: {head_rev[:8]}")
            print(f"   Run: alembic upgrade head")
            return False
            
    except Exception as e:
        print(f"⚠️  Could not check migrations: {e}")
        print("   Ensure database is running and accessible")
        return False


def get_cpu_count():
    """Get number of CPU cores for worker calculation"""
    try:
        import multiprocessing
        return multiprocessing.cpu_count()
    except:
        return 4


def main():
    """Run checks and start server"""
    args = parse_arguments()
    
    print("=" * 60)
    print(f"NutriPlot AI Backend - {args.env.upper()} Mode")
    print("=" * 60)
    print()
    
    # Set environment file based on mode
    env_file = ".env.production" if args.env == "production" else ".env"
    os.environ["ENV_FILE"] = env_file
    
    # Run checks unless disabled
    if not args.no_checks:
        deps_ok = check_dependencies()
        print()
        
        env_ok = check_env_file(args.env)
        print()
        
        migrations_ok = check_migrations()
        print()
        
        if not (deps_ok and env_ok):
            print("⚠️  Setup incomplete. Please fix the issues above.")
            print()
            print("📖 Setup Guide: See SETUP_GUIDE.md for detailed instructions")
            print("📖 Deployment Guide: See PHASE_17_GUIDE.md for production deployment")
            sys.exit(1)
        
        if not migrations_ok and args.env == "production":
            print("⚠️  Migrations not up to date in production mode!")
            response = input("Continue anyway? (y/N): ")
            if response.lower() != 'y':
                sys.exit(1)
    
    print("=" * 60)
    print("✅ All checks passed! Starting server...")
    print("=" * 60)
    print()
    
    # Start server with appropriate settings
    import uvicorn
    
    if args.env == "production":
        # Production mode: multiple workers, no reload
        workers = args.workers or 4
        cpu_count = get_cpu_count()
        
        print(f"🚀 Production Mode:")
        print(f"   Workers: {workers} (CPUs: {cpu_count})")
        print(f"   Host: {args.host}")
        print(f"   Port: {args.port}")
        print(f"   Environment: {env_file}")
        print(f"   Hot Reload: Disabled")
        print(f"   Log Level: warning")
        print()
        print(f"📍 API: http://{args.host}:{args.port}")
        print(f"📚 Docs: http://{args.host}:{args.port}/docs")
        print(f"❤️  Health: http://{args.host}:{args.port}/api/v1/health")
        print(f"📊 Metrics: http://{args.host}:{args.port}/api/v1/metrics")
        print()
        print("Press Ctrl+C to stop the server")
        print()
        
        uvicorn.run(
            "main:app",
            host=args.host,
            port=args.port,
            workers=workers,
            log_level="warning",
            access_log=False,  # Use custom request logging
            timeout_keep_alive=75
        )
    else:
        # Development mode: single worker, hot reload
        print(f"🔧 Development Mode:")
        print(f"   Host: {args.host}")
        print(f"   Port: {args.port}")
        print(f"   Environment: {env_file}")
        print(f"   Hot Reload: Enabled")
        print(f"   Log Level: info")
        print()
        print(f"📍 API: http://{args.host}:{args.port}")
        print(f"📚 Docs: http://{args.host}:{args.port}/docs")
        print(f"📖 ReDoc: http://{args.host}:{args.port}/redoc")
        print(f"❤️  Health: http://{args.host}:{args.port}/api/v1/health")
        print(f"📊 Metrics: http://{args.host}:{args.port}/api/v1/metrics")
        print()
        print("Press Ctrl+C to stop the server")
        print()
        
        uvicorn.run(
            "main:app",
            host=args.host,
            port=args.port,
            reload=True,
            log_level="info"
        )


if __name__ == "__main__":
    main()

