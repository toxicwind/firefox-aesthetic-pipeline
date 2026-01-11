from __future__ import annotations
import difflib
from pathlib import Path
from typing import List, Tuple, Optional
from .models import FirefoxProfile
from .profile_manager import ProfileManager

class ForensicsManager:
    """Audit visual and preference drift against baselines"""
    
    BASELINES_DIR: Final[Path] = Path(__file__).parent / "data" / "baselines"

    @staticmethod
    def get_diff(p1: Path, p2: Path) -> List[str]:
        """Generate unified diff between two files"""
        if not p1.exists() or not p2.exists():
            return ["ERROR: One or both files missing for comparison"]
        
        with open(p1, "r") as f1, open(p2, "r") as f2:
            lines1 = f1.readlines()
            lines2 = f2.readlines()
            
        return list(difflib.unified_diff(
            lines1, lines2, 
            fromfile=str(p1.name), tofile=str(p2.name),
            n=0
        ))

    @staticmethod
    def audit_drift(profile: FirefoxProfile) -> Dict[str, List[str]]:
        """Audit drift for user.js and userChrome.css"""
        results = {}
        
        # 1. user.js drift
        user_js = ProfileManager.get_user_js(profile)
        baseline_js = ForensicsManager.BASELINES_DIR / f"{profile.name}_baseline.js"
        if baseline_js.exists():
            results["user.js"] = ForensicsManager.get_diff(baseline_js, user_js)
        
        # 2. userChrome.css drift
        chrome_dir = ProfileManager.get_chrome_dir(profile)
        user_chrome = chrome_dir / "userChrome.css"
        baseline_css = ForensicsManager.BASELINES_DIR / f"{profile.name}_userChrome_baseline.css"
        if baseline_css.exists():
            results["userChrome.css"] = ForensicsManager.get_diff(baseline_css, user_chrome)
            
        return results
