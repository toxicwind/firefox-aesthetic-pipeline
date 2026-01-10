from __future__ import annotations
import shutil
from pathlib import Path
from .models import FirefoxProfile
from .profile_manager import ProfileManager

class CSSManager:
    """userChrome.css manipulation"""
    
    @staticmethod
    def set_variant(profile: FirefoxProfile, variant: str = "") -> None:
        """Set userChrome.css import variant (empty = default)"""
        chrome_dir = ProfileManager.get_chrome_dir(profile)
        chrome_dir.mkdir(exist_ok=True)
        
        user_chrome = chrome_dir / "userChrome.css"
        
        # Simple implementation: create userChrome.css that imports the variant
        # This assumes the theme system is already deployed
        content = f'@import "theme/variant_{variant}.css";\n' if variant else '@import "theme/main.css";\n'
        user_chrome.write_text(content)

    @staticmethod
    def apply_whitesur_clean(profile: FirefoxProfile, theme_variant: str = "WhiteSur") -> None:
        """Apply WhiteSur theme cleanly"""
        chrome_dir = ProfileManager.get_chrome_dir(profile)
        # Mock implementation: in reality this would clone/copy themes
        print(f"Applying theme {theme_variant} to {chrome_dir}")

    @staticmethod
    def revert_theme(profile: FirefoxProfile) -> None:
        """Revert to most recent backup"""
        chrome_dir = ProfileManager.get_chrome_dir(profile)
        # Mock implementation
        print(f"Reverting theme in {chrome_dir}")
