import ast
import re

VULN_KEYWORDS = ["API_KEY", "SECRET", "PASSWORD"]


def scan_file(file_path: str):
    """Scan a Python file for three deterministic vulnerability patterns.

    Returns a list of dicts:
      {'type': 'hardcoded_key'|'eval'|'os_system_concat', 'lineno': int, 'end_lineno': int, 'content': str}
    """
    with open(file_path, "r", encoding="utf-8") as f:
        source = f.read()

    tree = ast.parse(source)
    vulns = []

    for node in ast.walk(tree):
        # Hardcoded secrets: Assignments to names containing key words with constant string values
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    name = target.id.upper()
                    if any(k in name for k in VULN_KEYWORDS) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                        content = ast.get_source_segment(source, node) or ""
                        vulns.append({
                            "type": "hardcoded_key",
                            "lineno": node.lineno,
                            "end_lineno": getattr(node, "end_lineno", node.lineno),
                            "content": content,
                        })

        # eval() usage
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "eval":
            content = ast.get_source_segment(source, node) or ""
            vulns.append({
                "type": "eval",
                "lineno": node.lineno,
                "end_lineno": getattr(node, "end_lineno", node.lineno),
                "content": content,
            })

        # os.system with concatenation (BinOp using Add) or format-style building
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            func = node.func
            if isinstance(func.value, ast.Name) and func.value.id == "os" and func.attr == "system":
                # inspect first arg
                if node.args:
                    arg = node.args[0]
                    if isinstance(arg, ast.BinOp) and isinstance(arg.op, ast.Add):
                        content = ast.get_source_segment(source, node) or ""
                        vulns.append({
                            "type": "os_system_concat",
                            "lineno": node.lineno,
                            "end_lineno": getattr(node, "end_lineno", node.lineno),
                            "content": content,
                        })
                    elif isinstance(arg, ast.JoinedStr):
                        content = ast.get_source_segment(source, node) or ""
                        vulns.append({
                            "type": "os_system_concat",
                            "lineno": node.lineno,
                            "end_lineno": getattr(node, "end_lineno", node.lineno),
                            "content": content,
                        })

    # Additionally, heuristic regex scan for assignments like api_key = "..."
    # This helps capture single-line cases with different AST shapes
    pattern = re.compile(r"^(\s*)([A-Za-z0-9_]*?(api_key|secret|password)[A-Za-z0-9_]*)\s*=\s*['\"](.+?)['\"]", re.IGNORECASE | re.MULTILINE)
    for m in pattern.finditer(source):
        lineno = source[: m.start()].count("\n") + 1
        content = m.group(0)
        # avoid duplicates: check if lineno already recorded
        if not any(v["lineno"] == lineno and v["type"] == "hardcoded_key" for v in vulns):
            vulns.append({"type": "hardcoded_key", "lineno": lineno, "end_lineno": lineno, "content": content})

    return sorted(vulns, key=lambda v: v["lineno"]) 
