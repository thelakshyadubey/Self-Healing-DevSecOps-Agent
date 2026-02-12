# 🚀 Complete Setup Guide

Follow these steps to get your Self-Healing DevSecOps Agent up and running.

## ✅ Prerequisites Checklist

- [ ] Python 3.9 or higher installed
- [ ] Git installed
- [ ] GitHub account
- [ ] Groq API account (optional - agent works with local fallback)
- [ ] Zapier account (optional - for notifications)

## 📦 Step 1: Install Dependencies

All dependencies are already installed if you see this file!

To verify or reinstall:

```powershell
cd "C:\Users\Lakshya Dubey\OneDrive\Desktop\YASH poc\auto-sec-agent"
python -m pip install -r requirements.txt
```

## 🔑 Step 2: Get Your API Keys

### Groq API Key (Optional but Recommended)

1. Visit [console.groq.com](https://console.groq.com)
2. Sign up for a free account
3. Go to API Keys section
4. Create a new API key
5. Copy the key (starts with `gsk_`)

**Note**: If you skip this, the agent will use local deterministic patches instead of AI-generated ones.

### GitHub Personal Access Token (Required for PR creation)

1. Go to GitHub → Settings → Developer settings
2. Click "Personal access tokens" → "Tokens (classic)"
3. Click "Generate new token (classic)"
4. Give it a name: "DevSecOps Agent"
5. Select scopes:
   - ✅ `repo` (Full control of private repositories)
6. Click "Generate token"
7. **IMPORTANT**: Copy the token immediately (starts with `ghp_`)

### Zapier Webhook URL (Optional)

1. Go to [zapier.com](https://zapier.com)
2. Create a new Zap
3. Choose "Webhooks by Zapier" as trigger
4. Select "Catch Hook"
5. Copy the webhook URL provided
6. Complete the Zap with your desired action (email, Slack, etc.)

## 📝 Step 3: Configure Environment Variables

Edit the `.env` file in the project root:

```env
# Required for AI-powered patching (optional - uses local fallback if not provided)
GROQ_API_KEY=gsk_your_actual_key_here

# Required for creating Pull Requests
GITHUB_TOKEN=ghp_your_actual_token_here

# Optional - for notifications
ZAPIER_WEBHOOK_URL=https://hooks.zapier.com/hooks/catch/your_webhook_here

# Your GitHub repository URL (must be created first)
REPO_URL=https://github.com/yourusername/vulnerable-app-test.git

# Local path to scan (default is fine)
REPO_PATH=./dummy_repo
```

## 🐙 Step 4: Set Up GitHub Repository

### Option A: Use the dummy_repo locally (Testing only)

The dummy_repo is already initialized with git. You can test scanning locally:

```powershell
python demo.py          # See how detection works
python verify_setup.py  # Verify your configuration
```

### Option B: Push to GitHub (Full workflow with PR)

1. **Create a new GitHub repository**:
   - Go to github.com → New repository
   - Name it `vulnerable-app-test` (or anything you like)
   - Keep it **public** or **private** (your choice)
   - DO NOT initialize with README (we already have code)
   - Click "Create repository"

2. **Push dummy_repo to GitHub**:

```powershell
cd "C:\Users\Lakshya Dubey\OneDrive\Desktop\YASH poc\auto-sec-agent\dummy_repo"

# Set your GitHub repo as remote
git remote add origin https://github.com/YOUR_USERNAME/vulnerable-app-test.git

# Push to main branch
git branch -M main
git push -u origin main
```

3. **Update .env with your repo URL**:

```env
REPO_URL=https://github.com/YOUR_USERNAME/vulnerable-app-test.git
```

## 🧪 Step 5: Verify Setup

Run the verification script:

```powershell
cd "C:\Users\Lakshya Dubey\OneDrive\Desktop\YASH poc\auto-sec-agent"
python verify_setup.py
```

You should see:

```
✅ PASS - Dependencies
✅ PASS - Environment Variables
✅ PASS - Repository
✅ PASS - Scanner
```

## 🏃 Step 6: Run the Agent!

### Demo Mode (No API keys needed)

```powershell
python demo.py
```

This shows what the agent detects and how it would patch vulnerabilities.

### Full Mode (With GitHub PR creation)

```powershell
python main.py
```

**What happens:**

1. ✅ Scans `dummy_repo/app.py`
2. ✅ Finds 3 vulnerabilities
3. ✅ Creates a new branch `fix/security-auto-patch-[timestamp]`
4. ✅ Patches each vulnerability
5. ✅ Runs tests after each patch
6. ✅ Commits successful patches
7. ✅ Pushes branch to GitHub
8. ✅ Creates Pull Request
9. ✅ Sends webhook to Zapier (if configured)

## 📊 Step 7: Review the Pull Request

1. Go to your GitHub repository
2. Click "Pull requests"
3. You should see: **"🛡️ Auto-Remediation: Security Patches"**
4. Review the changes
5. Merge if everything looks good!

## 🎯 Expected Output

```
Found vuln: hardcoded_key at 4
===== test session starts =====
collected 1 item
dummy_repo/tests/test_app.py .                                    [100%]
===== 1 passed in 0.12s =====

Patch verified for hardcoded_key.
Found vuln: eval at 8
Patch verified for eval.
Found vuln: os_system_concat at 11
Patch verified for os_system_concat.
PR created: https://github.com/yourusername/vulnerable-app-test/pull/1
```

## 🐛 Troubleshooting

### Error: "No vulnerabilities found"

- Check that `dummy_repo/app.py` hasn't been modified
- Verify the file contains the vulnerable code

### Error: "Failed to push/create PR"

**Solution 1**: Verify GitHub token has correct permissions

```powershell
# Test your token
curl -H "Authorization: token YOUR_GITHUB_TOKEN" https://api.github.com/user
```

**Solution 2**: Make sure repository exists and is accessible

```powershell
cd dummy_repo
git remote -v
# Should show your GitHub repo URL
```

### Error: "Import 'groq' could not be resolved"

```powershell
pip install groq
```

### Tests fail after patching

This is expected behavior! The agent will:

- ❌ Revert the failed patch
- ✅ Continue with next vulnerability
- ✅ Only commit patches that pass tests

## 🎓 Next Steps

### Extend the Agent

1. **Add more vulnerability patterns** in `scanner.py`:
   - SQL injection detection
   - Path traversal
   - Insecure deserialization

2. **Improve LLM prompts** in `patcher.py`:
   - Add more context about the codebase
   - Include security best practices
   - Request explanations with patches

3. **Enhance testing** in `tester.py`:
   - Add security-specific tests
   - Run linting (pylint, bandit)
   - Check code coverage

### Use on Real Projects

1. Point `REPO_PATH` to your actual codebase
2. Run scanner: `python -c "from scanner import scan_file; print(scan_file('path/to/file.py'))"`
3. Review vulnerabilities manually first
4. Let agent patch with supervision

## 📚 Additional Resources

- [Groq Documentation](https://console.groq.com/docs)
- [PyGithub Documentation](https://pygithub.readthedocs.io/)
- [Python AST Module](https://docs.python.org/3/library/ast.html)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)

## 🎉 You're All Set!

Your Self-Healing DevSecOps Agent is ready to automatically detect and patch security vulnerabilities. Run `python main.py` to see it in action!

---

**Questions or issues?** Check the troubleshooting section or review the code in the individual modules.
