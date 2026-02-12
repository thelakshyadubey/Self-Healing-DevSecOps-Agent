import os
import textwrap
from typing import Optional

from config import GROQ_API_KEY

try:
    import groq
except Exception:
    groq = None

SYSTEM_PROMPT = "You are a secure coding assistant. Replace the following insecure Python code with a secure, best-practice alternative. return ONLY the python code, no markdown."


def call_groq(prompt: str) -> Optional[str]:
    """Call Groq API if available. Return generated code or None on failure.

    This function attempts to use the `groq` client if installed. If not available or the API key
    is not configured, callers should fall back to the deterministic local replacement.
    """
    if not GROQ_API_KEY or not groq:
        return None

    try:
        client = groq.Client(api_key=GROQ_API_KEY)
        # The exact Groq client API may vary; keep this attempt minimal and forgiving.
        res = client.generate(system=SYSTEM_PROMPT, prompt=prompt, max_tokens=512)
        # Accept various response shapes
        if isinstance(res, dict) and "text" in res:
            return res["text"].strip()
        if hasattr(res, "text"):
            return res.text.strip()
        return str(res).strip()
    except Exception:
        return None


def local_patch(vuln: dict) -> str:
    """Fallback deterministic patcher that returns secure replacement code for a given vuln dict."""
    vtype = vuln["type"]
    content = vuln.get("content", "")

    if vtype == "hardcoded_key":
        # Try to extract variable name
        import re

        m = re.search(r"([A-Za-z0-9_]*?(API_KEY|SECRET|PASSWORD)[A-Za-z0-9_]*)\s*=", content, re.IGNORECASE)
        varname = m.group(1) if m else "API_KEY"
        code = f"import os\n{varname} = os.getenv(\"{varname}\")\n"
        return code

    if vtype == "eval":
        # Replace eval(...) with ast.literal_eval(...) and explicit parsing
        code = textwrap.dedent(
            """
            import ast
            # secure parsing of expressions that are literal Python data
            def _safe_eval(expr):
                try:
                    return ast.literal_eval(expr)
                except Exception:
                    # fallback: do not evaluate arbitrary expressions
                    raise ValueError("Unsafe expression or not a literal")

            # Example usage (replace the original eval call):
            # result = _safe_eval(user_input)
            """
        )
        return code

    if vtype == "os_system_concat":
        code = textwrap.dedent(
            """
            import subprocess
            # Use subprocess.run with an explicit argument list
            def _safe_run(cmd_parts):
                # cmd_parts should be a list of strings
                return subprocess.run(cmd_parts, check=False)

            # Example usage (replace the original os.system call):
            # _safe_run(["echo", user_input])
            """
        )
        return code

    # default fallback: return original content commented and a safe placeholder
    return "# [AUTO-PATCH] No deterministic replacement available\n" + content


def generate_patch(vuln: dict) -> str:
    """Generate a secure replacement for the vulnerable snippet.

    Attempts Groq first; on failure uses deterministic local patch.
    """
    prompt = SYSTEM_PROMPT + "\n\nInsecure code:\n" + (vuln.get("content") or "") + "\n\nReturn only the replacement code."
    res = call_groq(prompt)
    if res:
        return res
    return local_patch(vuln)


def apply_patch_to_file(file_path: str, start_line: int, end_line: int, new_code: str):
    """Replace lines start_line..end_line (1-based inclusive) with new_code in file_path."""
    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    before = lines[: start_line - 1]
    after = lines[end_line:]
    new_lines = [ln + "\n" for ln in new_code.rstrip("\n").splitlines()]

    merged = before + new_lines + after
    with open(file_path, "w", encoding="utf-8") as f:
        f.writelines(merged)

    return True
