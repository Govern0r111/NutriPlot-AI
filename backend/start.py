"""
Quick Start Script for NutriPlot AI Backend
This script helps verify your setup and start the server
"""
import sys
import os
from pathlib import Path

def check_env_file():
    """Check if .env file exists and has required variables"""
    env_path = Path(".env")
    if not env_path.exists():
        print("❌ .env file not found!")
        print("   Create it from .env.example and add your credentials")
        return False
    
    with open(env_path) as f:
        content = f.read()
        
    required = [
        "SUPABASE_URL",
        "SUPABASE_KEY",
        "GOOGLE_CLIENT_ID"
    ]
    
    missing = []
    for var in required:
        if f"{var}=" not in content or f"{var}=your" in content or f"{var}=https://your" in content:
            missing.append(var)
    
    if missing:
        print(f"⚠️  Missing or placeholder values in .env:")
        for var in missing:
            print(f"   - {var}")
        print("\n   Update .env with your actual credentials")
        return False
    
    print("✅ .env file configured")
    return True

def check_dependencies():
    """Check if required packages are installed"""
    try:
        import fastapi
        import supabase
        import uvicorn
        print("✅ Python dependencies installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependencies: {e}")
        print("   Run: pip install -r requirements.txt")
        return False

def main():
    """Run checks and start server"""
    print("=" * 50)
    print("NutriPlot AI Backend - Quick Start")
    print("=" * 50)
    print()
    
    # Check dependencies
    deps_ok = check_dependencies()
    print()
    
    # Check environment
    env_ok = check_env_file()
    print()
    
    if not (deps_ok and env_ok):
        print("⚠️  Setup incomplete. Please fix the issues above.")
        print()
        print("Setup Guide: See SETUP_GUIDE.md for detailed instructions")
        sys.exit(1)
    
    print("=" * 50)
    print("✅ All checks passed! Starting server...")
    print("=" * 50)
    print()
    print("📍 API: http://localhost:8000")
    print("📚 Docs: http://localhost:8000/docs")
    print("📖 ReDoc: http://localhost:8000/redoc")
    print()
    print("Press Ctrl+C to stop the server")
    print()
    
    # Start server
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main()
