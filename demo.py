"""
Demo script that shows the agent's capabilities without requiring API keys.
This runs the scanner and shows local patches (deterministic fallback mode).
"""
import json
from scanner import scan_file
from patcher import local_patch

def main():
    print("=" * 70)
    print("🛡️  Self-Healing DevSecOps Agent - DEMO MODE")
    print("=" * 70)
    print("\nThis demo shows how the agent detects and patches vulnerabilities")
    print("without requiring Groq API or GitHub credentials.\n")
    
    # Scan for vulnerabilities
    print("🔍 STEP 1: Scanning dummy_repo/app.py for vulnerabilities...")
    print("-" * 70)
    
    vulns = scan_file("dummy_repo/app.py")
    
    if not vulns:
        print("✅ No vulnerabilities found!")
        return
    
    print(f"\n⚠️  Found {len(vulns)} vulnerabilities:\n")
    
    for i, vuln in enumerate(vulns, 1):
        print(f"{i}. Type: {vuln['type']}")
        print(f"   Line: {vuln['lineno']}")
        print(f"   Code: {vuln['content']}")
        print()
    
    # Show patches
    print("\n" + "=" * 70)
    print("🔧 STEP 2: Generating secure patches (using local fallback)...")
    print("-" * 70)
    
    for i, vuln in enumerate(vulns, 1):
        print(f"\n{i}. Patching {vuln['type']} at line {vuln['lineno']}:")
        print("-" * 70)
        print("   Original vulnerable code:")
        print("   │ " + vuln['content'])
        print()
        print("   Secure replacement:")
        
        patch = local_patch(vuln)
        for line in patch.split('\n'):
            if line.strip():
                print("   │ " + line)
        print()
    
    # Show what would happen next
    print("=" * 70)
    print("📋 STEP 3: What happens next (with full configuration):")
    print("-" * 70)
    print("""
    1. ✅ Apply each patch to the file
    2. ✅ Run pytest to verify the fix doesn't break functionality
    3. ✅ If tests pass: commit the change
       ❌ If tests fail: revert the change
    4. ✅ After all patches: push branch to GitHub
    5. ✅ Create Pull Request with summary
    6. ✅ Send notification to Zapier webhook
    """)
    
    print("=" * 70)
    print("💡 To run the full agent:")
    print("-" * 70)
    print("1. Configure .env with your API keys:")
    print("   - GROQ_API_KEY (get from console.groq.com)")
    print("   - GITHUB_TOKEN (from GitHub settings)")
    print("   - ZAPIER_WEBHOOK_URL (from Zapier)")
    print("   - REPO_URL (your GitHub repository)")
    print()
    print("2. Push dummy_repo to GitHub")
    print()
    print("3. Run: python main.py")
    print()
    print("4. Check your GitHub repo for the auto-generated PR!")
    print("=" * 70)

if __name__ == "__main__":
    main()
