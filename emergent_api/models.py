from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class FirefoxProfile:
    """Immutable Firefox profile metadata"""
    path: Path
    name: str
    is_default: bool

@dataclass(frozen=True)
class ExecutionResult:
    """Type-safe command execution result"""
    success: bool
    stdout: str
    stderr: str
    exit_code: int
    duration_ms: int
