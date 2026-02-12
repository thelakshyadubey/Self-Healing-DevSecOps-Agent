import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
ZAPIER_WEBHOOK_URL = os.getenv("ZAPIER_WEBHOOK_URL")
REPO_URL = os.getenv("REPO_URL")
REPO_PATH = os.getenv("REPO_PATH", "./dummy_repo")

# Git settings
GIT_BRANCH_PREFIX = os.getenv("GIT_BRANCH_PREFIX", "fix/security-auto-patch")
