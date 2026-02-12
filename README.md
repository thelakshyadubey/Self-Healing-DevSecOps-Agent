# 🛡️ Self-Healing DevSecOps Agent

An autonomous AI-powered agent that detects security vulnerabilities in Python code, automatically patches them using Groq LLM, verifies fixes with unit tests, and creates GitHub Pull Requests.

## 🎯 Features

- **Deterministic Vulnerability Scanning**: Uses AST and regex patterns to detect:
  - Hardcoded secrets (API keys, passwords, tokens)
  - Insecure `eval()` usage
  - Insecure `os.system()` with string concatenation
- **AI-Powered Patching**: Leverages Groq API to generate secure code replacements
  - Falls back to deterministic local patches if API unavailable
- **Self-Healing Verification**: Runs pytest after each patch
  - Commits only if tests pass
  - Reverts changes if tests fail
- **Automated Git Workflow**: Creates branches, commits, pushes, and opens PRs
- **Zapier Integration**: Sends webhook notifications with deployment status

## 📁 Project Structure

```
auto-sec-agent/
├── main.py                 # Orchestrator (state machine loop)
├── config.py               # Environment configuration
├── scanner.py              # AST/regex vulnerability detection
├── patcher.py              # Groq API interface + local fallback
├── tester.py               # pytest runner with timeout
├── git_ops.py              # Git branching, committing, PR creation
├── notifier.py             # Zapier webhook integration
├── requirements.txt        # Python dependencies
├── .env                    # API keys (gitignored)
└── dummy_repo/             # Test vulnerable application
    ├── app.py              # Sample app with 3 vulnerabilities
    └── tests/
        └── test_app.py     # Unit tests
```

## 🚀 Quick Start

### 1. Install Dependencies

```powershell
cd "C:\Users\Lakshya Dubey\OneDrive\Desktop\YASH poc\auto-sec-agent"
python -m pip install -r requirements.txt
```

### 2. Configure Environment

Edit `.env` and add your credentials:

```env
GROQ_API_KEY=gsk_your_groq_api_key_here
GITHUB_TOKEN=ghp_your_github_token_here
ZAPIER_WEBHOOK_URL=https://hooks.zapier.com/hooks/catch/your_webhook
REPO_URL=https://github.com/yourusername/your-repo.git
REPO_PATH=./dummy_repo
```

**How to get these values:**

- **GROQ_API_KEY**: Sign up at [console.groq.com](https://console.groq.com) and create an API key
- **GITHUB_TOKEN**: Go to GitHub Settings → Developer settings → Personal access tokens → Generate new token (classic)
  - Required scopes: `repo` (full control)
- **ZAPIER_WEBHOOK_URL**: Create a Zapier "Catch Hook" trigger in any Zap
- **REPO_URL**: Your GitHub repository URL (the dummy_repo should be pushed to a real GitHub repo for PR creation to work)

### 3. Run the Agent

```powershell
python main.py
```

## 🧪 Testing the Agent (Local Mode)

If you don't have API keys yet, you can still test the scanner and local patcher:

```powershell
# Test scanner only
python -c "from scanner import scan_file; import json; print(json.dumps(scan_file('dummy_repo/app.py'), indent=2))"

# Test local patcher
python -c "from patcher import local_patch; vuln = {'type': 'hardcoded_key', 'content': 'api_key = \"secret\"'}; print(local_patch(vuln))"
```

## 🔧 How It Works

### Workflow

1. **INIT**: Load environment variables and open repository
2. **SCAN**: Run deterministic scanner on `dummy_repo/app.py`
3. **LOOP** (for each vulnerability):
   - **Phase A - Patch**: Generate secure replacement via Groq API or local fallback
   - **Phase B - Verify**: Run pytest to ensure fix doesn't break functionality
   - **IF PASS**: Commit the change
   - **IF FAIL**: Revert the change, log error
4. **PUBLISH**: Push branch and create GitHub PR
5. **ALERT**: Send status to Zapier webhook

### Detected Vulnerabilities

| Type              | Pattern                      | Secure Alternative                |
| ----------------- | ---------------------------- | --------------------------------- |
| Hardcoded Secret  | `api_key = "12345"`          | `api_key = os.getenv("API_KEY")`  |
| Insecure Eval     | `eval(user_input)`           | `ast.literal_eval(user_input)`    |
| Command Injection | `os.system("echo " + input)` | `subprocess.run(["echo", input])` |

## 📝 Sample Output

```
Found vuln: hardcoded_key at 4
Patch verified for hardcoded_key.
Found vuln: eval at 8
Patch verified for eval.
Found vuln: os_system_concat at 11
Patch verified for os_system_concat.
PR created: https://github.com/user/repo/pull/123
```

## 🔐 Security Best Practices

- **Never commit `.env`** - It's gitignored by default
- **Rotate tokens** regularly
- **Use read-only tokens** where possible
- **Review auto-generated patches** before merging PRs

## 🛠️ Extending the Agent

### Add New Vulnerability Patterns

Edit `scanner.py` and add detection logic in `scan_file()`:

```python
# Example: Detect pickle usage
if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
    if node.func.attr == "loads" and node.func.value.id == "pickle":
        vulns.append({"type": "pickle_loads", ...})
```

Then add patching logic in `patcher.py`:

```python
if vtype == "pickle_loads":
    code = "# Use json.loads() instead of pickle for untrusted data"
    return code
```

### Customize Test Behavior

Edit `tester.py` to change pytest arguments:

```python
cp = subprocess.run(["pytest", test_path, "-v", "--tb=short"], ...)
```

## 📚 Dependencies

- **groq**: LLM API client
- **gitpython**: Local git operations
- **PyGithub**: GitHub API integration
- **python-dotenv**: Environment variable management
- **pytest**: Test runner
- **requests**: HTTP client for webhooks

## 🤝 Contributing

This is a proof-of-concept project. To improve:

1. Add more vulnerability patterns
2. Enhance LLM prompts for better patches
3. Add support for multi-file projects
4. Implement rollback strategies
5. Add logging and telemetry

## 📄 License

MIT License - feel free to use and modify.

## 🐛 Troubleshooting

### "No vulnerabilities found"

- Verify `dummy_repo/app.py` exists and contains vulnerable code
- Check scanner patterns match your code style

### "Failed to push/create PR"

- Ensure `GITHUB_TOKEN` has `repo` scope
- Verify `REPO_URL` is correct and accessible
- Make sure you've pushed dummy_repo to GitHub first

### "Patch caused tests to fail"

- Check that `dummy_repo/tests/test_app.py` doesn't have syntax errors
- Ensure pytest is installed: `pip install pytest`
- Manually run: `pytest dummy_repo/tests/`

### Import errors for groq/git/github

- Reinstall dependencies: `pip install -r requirements.txt`
- Verify Python version: `python --version` (requires 3.9+)

## 💡 Next Steps

1. Push your `dummy_repo` to a real GitHub repository
2. Configure all `.env` variables
3. Run `python main.py` to see the agent in action
4. Check your GitHub repo for the auto-generated PR
5. Review and merge the security patches

---

**Built with ❤️ for secure, automated DevSecOps workflows**
