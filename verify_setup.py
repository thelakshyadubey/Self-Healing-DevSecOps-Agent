"""
Quick diagnostic script to verify the agent setup.
Run this before executing main.py to ensure everything is configured correctly.
"""
import os
import sys
from pathlib import Path

def check_env_vars():
    """Check if required environment variables are set."""
    required = ["GROQ_API_KEY", "GITHUB_TOKEN", "ZAPIER_WEBHOOK_URL", "REPO_URL"]
    optional = ["REPO_PATH"]
    
    print("🔍 Checking environment variables...")
    
    # Load .env if exists
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ .env file not found!")
        return False
    
    from dotenv import load_dotenv
    load_dotenv()
    
    missing = []
    for var in required:
        val = os.getenv(var)
        if not val or val.strip() == "":
            missing.append(var)
            print(f"  ❌ {var}: Not set")
        else:
            # Mask sensitive values
            display = val[:8] + "..." if len(val) > 8 else "***"
            print(f"  ✅ {var}: {display}")
    
    for var in optional:
        val = os.getenv(var)
        if val:
            print(f"  ✅ {var}: {val}")
    
    if missing:
        print(f"\n❌ Missing required variables: {', '.join(missing)}")
        print("   Please edit .env file and add these values.")
        return False
    
    return True

def check_dependencies():
    """Check if required packages are installed."""
    print("\n🔍 Checking dependencies...")
    
    packages = [
        ("groq", "groq"),
        ("git", "gitpython"),
        ("github", "PyGithub"),
        ("dotenv", "python-dotenv"),
        ("pytest", "pytest"),
        ("requests", "requests")
    ]
    
    missing = []
    for import_name, pkg_name in packages:
        try:
            __import__(import_name)
            print(f"  ✅ {pkg_name}")
        except ImportError:
            print(f"  ❌ {pkg_name}")
            missing.append(pkg_name)
    
    if missing:
        print(f"\n❌ Missing packages: {', '.join(missing)}")
        print("   Run: pip install -r requirements.txt")
        return False
    
    return True

def check_repo():
    """Check if dummy_repo exists and is initialized."""
    print("\n🔍 Checking repository...")
    
    repo_path = Path("dummy_repo")
    if not repo_path.exists():
        print("  ❌ dummy_repo directory not found")
        return False
    
    app_py = repo_path / "app.py"
    if not app_py.exists():
        print("  ❌ dummy_repo/app.py not found")
        return False
    
    print(f"  ✅ dummy_repo exists")
    
    git_dir = repo_path / ".git"
    if not git_dir.exists():
        print("  ⚠️  dummy_repo is not a git repository")
        print("     Run: cd dummy_repo && git init && git add . && git commit -m 'Initial commit'")
        return False
    
    print("  ✅ dummy_repo is a git repository")
    return True

def test_scanner():
    """Test the scanner on dummy_repo/app.py."""
    print("\n🔍 Testing vulnerability scanner...")
    
    try:
        from scanner import scan_file
        vulns = scan_file("dummy_repo/app.py")
        
        if not vulns:
            print("  ⚠️  No vulnerabilities detected")
            print("     Ensure dummy_repo/app.py contains vulnerable code")
            return False
        
        print(f"  ✅ Found {len(vulns)} vulnerabilities:")
        for v in vulns:
            print(f"     - {v['type']} at line {v['lineno']}")
        
        return True
    except Exception as e:
        print(f"  ❌ Scanner test failed: {e}")
        return False

def main():
    print("=" * 60)
    print("🛡️  Self-Healing DevSecOps Agent - Setup Verification")
    print("=" * 60)
    
    checks = [
        ("Dependencies", check_dependencies),
        ("Environment Variables", check_env_vars),
        ("Repository", check_repo),
        ("Scanner", test_scanner)
    ]
    
    results = []
    for name, check_func in checks:
        result = check_func()
        results.append((name, result))
    
    print("\n" + "=" * 60)
    print("📊 Summary:")
    print("=" * 60)
    
    all_passed = True
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} - {name}")
        if not result:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n✨ All checks passed! You're ready to run the agent.")
        print("\n💡 Next steps:")
        print("   1. Make sure dummy_repo is pushed to GitHub (for PR creation)")
        print("   2. Run: python main.py")
        print("   3. Check your GitHub repo for the auto-generated PR")
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above before running the agent.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
