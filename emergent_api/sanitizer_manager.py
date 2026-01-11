from __future__ import annotations
import shutil
import os
from pathlib import Path
from typing import List, Tuple
from .models import FirefoxProfile

class SanitizerManager:
    """Safely clear Firefox profile caches and temporary bloat"""
    
    CACHE_ROOT: Final[Path] = Path.home() / ".cache" / "mozilla" / "firefox"

    @staticmethod
    def get_dir_size(path: Path) -> int:
        """Get size of directory in bytes"""
        total = 0
        try:
            for entry in os.scandir(path):
                if entry.is_file():
                    total += entry.stat().st_size
                elif entry.is_dir():
                    total += SanitizerManager.get_dir_size(Path(entry.path))
        except (PermissionError, FileNotFoundError):
            pass
        return total

    @staticmethod
    def sanitize_profile(profile: FirefoxProfile) -> Tuple[int, List[str]]:
        """Wipe cache directories for a profile"""
        # Firefox generates cache dirs matching the profile name/slug
        # Search for dirs in CACHE_ROOT that contain the profile name fragment if it's a slug
        # Or just match by profile name
        
        target_cache_dir = SanitizerManager.CACHE_ROOT / profile.path.name
        
        if not target_cache_dir.exists():
            return 0, [f"No cache found at {target_cache_dir}"]
            
        initial_size = SanitizerManager.get_dir_size(target_cache_dir)
        cleared_paths = []
        
        # Targets for deletion
        subdirs = ["cache2", "startupCache", "OfflineCache", "JumpListCache", "shader-cache"]
        
        for sd in subdirs:
            p = target_cache_dir / sd
            if p.exists():
                try:
                    if p.is_dir():
                        shutil.rmtree(p)
                    else:
                        p.unlink()
                    cleared_paths.append(sd)
                except Exception as e:
                    cleared_paths.append(f"Failed {sd}: {str(e)}")
                    
        return initial_size, cleared_paths
