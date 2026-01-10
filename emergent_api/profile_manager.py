from __future__ import annotations
import configparser
import shutil
from pathlib import Path
from typing import List, Optional
from .models import FirefoxProfile

class ProfileManager:
    """Firefox profile discovery and manipulation"""
    
    @staticmethod
    def get_all_profiles() -> List[FirefoxProfile]:
        """Locate all Firefox profiles using profiles.ini if possible"""
        # Prioritize real system home over redirected/fake home in subshells
        search_roots = []
        toxic_home = Path("/home/toxic")
        if toxic_home.exists():
            search_roots.append(toxic_home)
        
        path_home = Path.home()
        if path_home not in search_roots:
            search_roots.append(path_home)

        all_profiles = []
        seen_paths = set()

        for root in search_roots:
            base_path = root / ".mozilla" / "firefox"
            ini_path = base_path / "profiles.ini"
            
            if not ini_path.exists():
                continue
                
            config = configparser.ConfigParser()
            config.read(ini_path)
            
            for section in config.sections():
                if section.startswith("Profile"):
                    name = config.get(section, "Name", fallback="unknown")
                    rel_path = config.get(section, "Path", fallback="")
                    is_relative = config.get(section, "IsRelative", fallback="1") == "1"
                    is_default = config.get(section, "Default", fallback="0") == "1"
                    
                    path = base_path / rel_path if is_relative else Path(rel_path)
                    if path.exists() and str(path) not in seen_paths:
                        all_profiles.append(FirefoxProfile(path=path, name=name, is_default=is_default))
                        seen_paths.add(str(path))
        return all_profiles

    @staticmethod
    def find_profile(profile_name: Optional[str] = None) -> Optional[FirefoxProfile]:
        """Locate Firefox profile by name or use default-release"""
        profiles = ProfileManager.get_all_profiles()
        if not profiles:
            return None
            
        if profile_name:
            for p in profiles:
                if p.name == profile_name:
                    return p
                    
        # Fallback 1: default profile
        for p in profiles:
            if p.is_default:
                return p
                
        # Fallback 2: first available
        return profiles[0]

    @staticmethod
    def get_chrome_dir(profile: FirefoxProfile) -> Path:
        """Return chrome/ subdirectory, handling symlinks if present"""
        chrome_dir = profile.path / "chrome"
        if chrome_dir.is_symlink():
            return chrome_dir.readlink()
        return chrome_dir

    @staticmethod
    def get_user_js(profile: FirefoxProfile) -> Path:
        """Return user.js path"""
        return profile.path / "user.js"

    @staticmethod
    def backup_user_js(profile: FirefoxProfile) -> Optional[Path]:
        """Create timestamped backup of user.js"""
        user_js = ProfileManager.get_user_js(profile)
        if not user_js.exists():
            return None
            
        import time
        backup_path = user_js.with_suffix(f".js.bak.{int(time.time())}")
        shutil.copy2(user_js, backup_path)
        return backup_path
