"""Forensics helpers: excavate deleted/high-value functions from git history.

This module provides conservative, read-only heuristics to scan a git
repository's recent commit diffs and surface candidate deleted functions
or high-cyclomatic blocks for manual review.
"""
from __future__ import annotations

import re
import shlex
import subprocess
from dataclasses import dataclass
from typing import List, Dict


@dataclass
class Excavated:
    name: str
    origin_sha: str
    complexity: int
    snippet: str
    capabilities: List[str]


def _entropy(s: str) -> float:
    from math import log2

    if not s:
        return 0.0
    freq = {}
    for ch in s:
        freq[ch] = freq.get(ch, 0) + 1
    ent = 0.0
    L = len(s)
    for v in freq.values():
        p = v / L
        ent -= p * log2(p)
    return ent


def excavate_deleted_functions(repo_path: str, max_commits: int = 100) -> List[Dict]:
    """Scan the last `max_commits` commits in `repo_path` and return
    a list of candidate deleted function snippets with basic metadata.

    Notes:
    - This is heuristic; results are for human review.
    - The function never writes to the repo.
    """
    cmd = ["git", "-C", repo_path, "log", f"-n{max_commits}", "-p", "--no-color"]
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, text=True)
    except subprocess.CalledProcessError:
        return []

    results: List[Dict] = []
    current_sha = ""
    buffer = []
    for line in out.splitlines():
        if line.startswith("commit "):
            current_sha = line.split()[1]
            continue
        # ignore file header lines
        if line.startswith("diff --git") or line.startswith("index ") or line.startswith("--- ") or line.startswith("+++ "):
            continue
        if line.startswith("-") and not line.startswith("---"):
            body = line[1:]
            buffer.append(body)
        else:
            if buffer:
                block = "\n".join(buffer)
                # crude detection for function/class signatures in removed block
                if re.search(r"\b(def |class |function |=>|\bfunc\b)", block):
                    # approximate complexity as heuristic: count branches/loops
                    complexity = sum(len(re.findall(rx, block)) for rx in [r"\bif\b", r"\bfor\b", r"\bwhile\b", r"\bswitch\b", r"&&|\|\|", r"case "]) + 1
                    # detect potential capabilities by keywords
                    caps = []
                    if "matrix" in block or "vector" in block:
                        caps.append("vector_math")
                    if "token" in block or "jwt" in block:
                        caps.append("auth_gates")
                    # entropy-based scrub for secrets
                    if _entropy(block) > 4.5:
                        # replace high-entropy tokens with environment placeholders
                        block = re.sub(r"[A-Za-z0-9_/+=]{20,}", "os.environ.get('SECRET')", block)

                    # guessed name
                    m = re.search(r"(?:def|function|func)\s+([A-Za-z0-9_]+)", block)
                    name = m.group(1) if m else f"deleted_block_{current_sha[:7]}"

                    if complexity >= 2:
                        results.append({
                            "tool_name": name,
                            "origin_sha": current_sha,
                            "complexity": complexity,
                            "capabilities": caps or ["unknown"],
                            "snippet": block[:400],
                        })
                buffer = []

    return results
