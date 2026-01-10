"""Core utilities for Firefox theme management using pipeline paths."""
import subprocess
import time
import os
from pathlib import Path
from typing import Optional
import shutil

from .paths import FIREFOX_PROFILE, FIREFOX_CHROME_LINK, WHITESUR_DIR, CSS_BUILD_DIR


class FirefoxControl:
    """Manage Firefox process and Marionette."""
    
    @staticmethod
    def kill() -> None:
        """Kill all Firefox processes."""
        subprocess.run(['pkill', '-9', 'firefox'], capture_output=True)
        time.sleep(1)
    
    @staticmethod
    def start(marionette: bool = True, wayland: bool = True) -> None:
        """Start Firefox with optional Marionette and Wayland."""
        env = os.environ.copy()
        env['LIBVA_DRIVER_NAME'] = ''
        if wayland:
            env['MOZ_ENABLE_WAYLAND'] = '1'
            env['EGL_PLATFORM'] = 'wayland'
        
        args.extend(['-profile', str(FIREFOX_PROFILE)])
        
        subprocess.Popen(
            args, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
    
    @staticmethod
    def wait_for_marionette(timeout: int = 30) -> bool:
        """Wait for Marionette to listen on port 2828."""
        for _ in range(timeout):
            result = subprocess.run(
                ['ss', '-tnlp'],
                capture_output=True, text=True
            )
            if ':2828' in result.stdout:
                return True
            time.sleep(1)
        return False
    
    @staticmethod
    def clear_cache() -> None:
        """Clear Firefox caches."""
        for pattern in ['startupCache', 'cache*', 'OfflineCache']:
            subprocess.run(
                ['sh', '-c', f'rm -rf {FIREFOX_PROFILE}/{pattern}'],
                capture_output=True
            )


class ThemeManager:
    """Manage Firefox theme files and CSS from pipeline."""
    
    @staticmethod
    def setup_profile_chrome() -> None:
        """Ensure Firefox profile exists and chrome directory is ready."""
        FIREFOX_PROFILE.mkdir(parents=True, exist_ok=True)
        
        # Handle chrome symlink/directory
        if FIREFOX_CHROME_LINK.exists() or FIREFOX_CHROME_LINK.is_symlink():
            if FIREFOX_CHROME_LINK.is_dir() and not FIREFOX_CHROME_LINK.is_symlink():
                shutil.rmtree(FIREFOX_CHROME_LINK)
            else:
                FIREFOX_CHROME_LINK.unlink()
    
    @staticmethod
    def link_theme_to_profile() -> None:
        """Create symlink from profile/chrome to pipeline whitesur theme."""
        ThemeManager.setup_profile_chrome()
        FIREFOX_CHROME_LINK.symlink_to(WHITESUR_DIR)
    
    @staticmethod
    def write_userchrome_css(rules: str) -> Path:
        """Write userChrome.css to the WhiteSur theme directory in pipeline."""
        css_path = WHITESUR_DIR / "userChrome.css"
        
        # Backup old version if it exists
        if css_path.exists():
            import time
            backup = CSS_BUILD_DIR / f"userChrome.css.backup_{int(time.time())}"
            backup.write_text(css_path.read_text())
        
        css_path.write_text(rules)
        return css_path
