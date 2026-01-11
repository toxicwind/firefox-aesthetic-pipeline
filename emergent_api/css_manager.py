from __future__ import annotations
import shutil
from pathlib import Path
from typing import Final
from .models import FirefoxProfile
from .profile_manager import ProfileManager

class CSSManager:
    """userChrome.css manipulation"""
    
    ZEN_CSS: Final[str] = """
/* Zen Mode - Vertical Tabs + Autohide URL */
#TabsToolbar { visibility: collapse !important; }

/* Autohide Navigation Bar */
:root:not([customizing]) #nav-bar {
  min-height: 0px !important;
  height: 0px !important;
  overflow: hidden !important;
  opacity: 0 !important;
  transition: all 0.2s ease !important;
  z-index: 100 !important;
  margin-top: -40px !important;
}

:root:not([customizing]) #navigator-toolbox:hover #nav-bar,
:root:not([customizing]) #navigator-toolbox:focus-within #nav-bar,
:root:not([customizing]) #nav-bar:focus-within {
  height: auto !important;
  opacity: 1 !important;
  margin-top: 0 !important;
}
"""

    GLASS_CSS: Final[str] = """
/* Hyper-Glass 2025 - Frosted Glass Aesthetics */
:root {
  --glass-background: rgba(255, 255, 255, 0.1) !important;
  --glass-blur: blur(20px) !important;
}

:root[brighttext="true"] {
  --glass-background: rgba(20, 20, 20, 0.4) !important;
}

#nav-bar, #PersonalToolbar, #sidebar-box, .sidebar-panel {
  background-color: var(--glass-background) !important;
  backdrop-filter: var(--glass-blur) !important;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05) !important;
  box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1) !important;
}

#urlbar-background {
  background-color: rgba(255, 255, 255, 0.05) !important;
  backdrop-filter: blur(5px) !important;
  border: 1px solid rgba(255, 255, 255, 0.1) !important;
}
"""

    @staticmethod
    def set_variant(profile: FirefoxProfile, variant: str = "") -> None:
        """Set userChrome.css import variant (empty = default)"""
        chrome_dir = ProfileManager.get_chrome_dir(profile)
        chrome_dir.mkdir(exist_ok=True)
        
        # Ensure theme dir exists
        (chrome_dir / "theme").mkdir(exist_ok=True)

        if variant == "zen":
            (chrome_dir / "theme" / "variant_zen.css").write_text(CSSManager.ZEN_CSS)
        elif variant == "glass":
            (chrome_dir / "theme" / "variant_glass.css").write_text(CSSManager.GLASS_CSS)
        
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
