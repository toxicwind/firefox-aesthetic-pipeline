"""
Theme Deployer - Copy compiled CSS to WhiteSur's customChrome.css
Replaces deploy.sh, apply_*.sh scripts
"""

import shutil
from pathlib import Path
from typing import Dict, Any


class ThemeDeployer:
    """Zero-shell-script theme deployment"""
    
    def __init__(self):
        self.firefox_themes = Path.home() / ".mozilla/firefox/firefox-themes"
        self.compiled_css = Path.home() / "development/firefox-aesthetic-pipeline/css/build/userChrome.css"
        self.custom_chrome = self.firefox_themes / "customChrome.css"
        
        # Backup location
        self.backup_dir = self.firefox_themes / "backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)
    
    async def deploy(self, force: bool = False) -> Dict[str, Any]:
        """
        Deploy compiled CSS to WhiteSur's customChrome.css
        
        WhiteSur's userChrome.css auto-imports customChrome.css, so we can
        inject our theme without modifying WhiteSur's core files.
        
        Replaces:
        - deploy.sh
        - apply_ive_css.sh
        - apply_whitesur_clean.sh
        """
        
        if not self.compiled_css.exists():
            raise FileNotFoundError(f"Compiled CSS not found: {self.compiled_css}")
        
        if not self.firefox_themes.exists():
            raise FileNotFoundError(
                f"WhiteSur theme not installed at {self.firefox_themes}"
            )
        
        # Backup existing customChrome.css
        if self.custom_chrome.exists() and not force:
            backup_path = self.backup_dir / f"customChrome.{int(time.time())}.css"
            shutil.copy(self.custom_chrome, backup_path)
        
        # Deploy
        shutil.copy(self.compiled_css, self.custom_chrome)
        
        return {
            "status": "deployed",
            "target": str(self.custom_chrome),
            "size_bytes": self.custom_chrome.stat().st_size
        }
    
    async def reset(self):
        """
        Revert to WhiteSur default (empty customChrome.css)
        
        Replaces: revert_theme.sh
        """
        
        if self.custom_chrome.exists():
            # Backup current
            backup_path = self.backup_dir / f"customChrome.{int(time.time())}.css"
            shutil.copy(self.custom_chrome, backup_path)
            
            # Clear customChrome.css
            self.custom_chrome.write_text("/* Reset to WhiteSur default */\n")
        
        return {"status": "reset", "backup": str(backup_path)}


import time
