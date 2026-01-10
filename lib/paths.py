"""Central path definitions for the pipeline."""
from pathlib import Path

# Pipeline root (source of truth for all work)
PIPELINE_ROOT = Path(__file__).parent.parent
assert PIPELINE_ROOT.name == "firefox-aesthetic-pipeline"

# Pipeline subdirectories
THEMES_DIR = PIPELINE_ROOT / "themes"
WHITESUR_DIR = THEMES_DIR / "whitesur"
CSS_BUILD_DIR = PIPELINE_ROOT / "css" / "build"
CSS_HIG_DIR = PIPELINE_ROOT / "css" / "hig"
CONFIG_DIR = PIPELINE_ROOT / "config"
BIN_DIR = PIPELINE_ROOT / "bin"

# Firefox profile (read/write only here - no source files)
FIREFOX_PROFILE = Path.home() / ".mozilla/firefox/qux6m7zg.default-release"
FIREFOX_CHROME_LINK = FIREFOX_PROFILE / "chrome"
FIREFOX_THEMES = Path.home() / ".mozilla/firefox/firefox-themes"  # WhiteSur convention

# Ensure build directories exist
CSS_BUILD_DIR.mkdir(parents=True, exist_ok=True)
CSS_HIG_DIR.mkdir(parents=True, exist_ok=True)

__all__ = [
    'PIPELINE_ROOT',
    'THEMES_DIR',
    'WHITESUR_DIR',
    'CSS_BUILD_DIR',
    'CSS_HIG_DIR',
    'CONFIG_DIR',
    'BIN_DIR',
    'FIREFOX_PROFILE',
    'FIREFOX_CHROME_LINK',
    'FIREFOX_THEMES',
]
