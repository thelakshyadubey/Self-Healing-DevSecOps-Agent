import os
import time
from urllib.parse import urlparse

import git
from github import Github


class GitOps:
    def __init__(self, repo_path: str, github_token: str = None, remote_url: str = None):
        self.repo_path = repo_path
        self.github_token = github_token
        self.remote_url = remote_url

        if not os.path.isdir(repo_path):
            raise ValueError(f"Repo path does not exist: {repo_path}")

        try:
            self.repo = git.Repo(repo_path)
        except git.exc.InvalidGitRepositoryError:
            self.repo = git.Repo.init(repo_path)

        if remote_url:
            # set remote origin if not present
            try:
                origin = self.repo.remotes.origin
            except Exception:
                self.repo.create_remote("origin", remote_url)

    def create_branch(self, prefix: str = "fix/security-auto-patch") -> str:
        name = f"{prefix}-{int(time.time())}"
        new_branch = self.repo.create_head(name)
        new_branch.checkout()
        return name

    def commit_all(self, message: str):
        self.repo.git.add(A=True)
        if self.repo.index.diff("HEAD") or self.repo.untracked_files:
            self.repo.index.commit(message)
            return True
        return False

    def push_branch(self, branch: str):
        if not self.remote_url:
            raise ValueError("Remote URL not configured for push")

        # attempt to embed token if available
        push_url = self.remote_url
        if self.github_token:
            parsed = urlparse(self.remote_url)
            netloc = parsed.netloc
            # embed token in URL (https://token@github.com/owner/repo.git)
            push_url = self.remote_url.replace("https://", f"https://{self.github_token}@")

        try:
            origin = self.repo.remote(name="origin")
            origin.set_url(push_url)
            origin.push(refspec=f"{branch}:{branch}")
            return True
        except Exception as e:
            raise

    def create_pr(self, title: str, body: str, head_branch: str, base: str = "main") -> str:
        if not self.github_token or not self.remote_url:
            raise ValueError("Missing GitHub token or remote URL for PR creation")

        # extract owner/repo from remote_url
        # support https://github.com/owner/repo.git
        path = urlparse(self.remote_url).path.lstrip("/")
        if path.endswith(".git"):
            path = path[: -4]
        owner, repo_name = path.split("/")

        gh = Github(self.github_token)
        repo = gh.get_repo(f"{owner}/{repo_name}")
        pr = repo.create_pull(title=title, body=body, head=head_branch, base=base)
        return pr.html_url
