"""Emergent API - Dynamic Exhumed Operations Facade
Type-safe, hardened operations for Firefox aesthetic pipeline.
Modularized: January 2026
"""
from pathlib import Path
import json

from .models import FirefoxProfile, ExecutionResult
from .profile_manager import ProfileManager
from .launcher import FirefoxLauncher
from .prefs_manager import PrefsManager
from .css_manager import CSSManager
from .deploy_manager import DeployManager
from .addon_manager import AddonManager
from .orchestrator import diagnose_firefox, toggle_prefs
from .settings_manager import SettingsManager

from .recovered_ops import CSSPatch, merge_css
from .ui_ops import CSSPatch as UiCSSPatch, merge_css as merge_ui_css
from .forensics_ops import excavate_deleted_functions
from .hig_ops import fetch_apple_hig, generate_hig_css_snippet
from .e2e_ops import (
    TestResult, Monitor, MonitorDetector, WindowManager, CaptureManager,
    TestOrchestrator, BruteforceRunner
)

__version__ = "13.0.0-modular"

__all__ = [
    "FirefoxProfile",
    "ExecutionResult",
    "ProfileManager",
    "FirefoxLauncher",
    "PrefsManager",
    "CSSManager",
    "DeployManager",
    "AddonManager",
    "diagnose_firefox",
    "toggle_prefs",
    "SettingsManager",
    "CSSPatch",
    "merge_css",
    "UiCSSPatch",
    "merge_ui_css",
    "excavate_deleted_functions",
    "fetch_apple_hig",
    "generate_hig_css_snippet",
    "TestResult",
    "Monitor",
    "MonitorDetector",
    "WindowManager",
    "CaptureManager",
    "TestOrchestrator",
    "BruteforceRunner",
]
