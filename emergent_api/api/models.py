from __future__ import annotations
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, ConfigDict

class ProfileResponse(BaseModel):
    """Firefox profile metadata"""
    model_config = ConfigDict(frozen=True)
    path: str
    name: str
    is_default: bool

class DiagnosticsResponse(BaseModel):
    """System diagnostics"""
    status: str
    profile: Optional[Dict[str, Any]] = None
    chrome_dir: Optional[Dict[str, Any]] = None
    user_js: Optional[Dict[str, Any]] = None
    message: Optional[str] = None

class PrefsRequest(BaseModel):
    """User preferences update request"""
    label: str = Field(..., description="Label for this pref block")
    prefs: Dict[str, Any] = Field(..., description="Preferences key-value map")

class CSSVariantRequest(BaseModel):
    """CSS variant selection"""
    variant: str = Field("", description="Variant name: '', 'adaptive', 'darker', 'nord'")

class DeployRequest(BaseModel):
    """Remote deployment request"""
    remote_host: str = Field(..., description="SSH hostname")
    remote_path: str = Field(..., description="Remote Firefox profile path")

class TestRequest(BaseModel):
    """E2E test execution request"""
    test_type: str = Field("dual_monitor", description="Test type: dual_monitor, playwright, bruteforce")
    variants: Optional[List[str]] = Field(None, description="CSS variants for bruteforce")

class TestResultResponse(BaseModel):
    """Test execution result"""
    test_name: str
    success: bool
    duration_ms: int
    stdout: str
    stderr: str
    artifacts: List[str]

class ExcavationRequest(BaseModel):
    """Git forensics request"""
    repo_path: str = Field(..., description="Path to git repository")
    max_commits: int = Field(100, ge=1, le=1000, description="Max commits to scan")

class ModeRequest(BaseModel):
    """Shell mode update request"""
    mode: str = Field(..., description="Execution mode: json-wrapped, tee-stream, bash-raw, optimized")
