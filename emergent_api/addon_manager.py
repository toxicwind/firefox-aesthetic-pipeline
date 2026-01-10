from __future__ import annotations
import shutil
from pathlib import Path
from .models import FirefoxProfile

class AddonManager:
    """Extension management"""
    
    @staticmethod
    def install_addon(profile: FirefoxProfile, addon_id: str, xpi_url: str) -> bool:
        """Download and install addon from XPI URL"""
        import tempfile
        import urllib.request
        
        with tempfile.NamedTemporaryFile(suffix=".xpi", delete=False) as tmp:
            try:
                urllib.request.urlretrieve(xpi_url, tmp.name)
                
                # Firefox addon installation requires running instance
                # For now, just copy to extensions directory
                extensions_dir = profile.path / "extensions"
                extensions_dir.mkdir(exist_ok=True)
                
                dest = extensions_dir / f"{addon_id}.xpi"
                shutil.copy2(tmp.name, dest)
                return True
            except Exception:
                return False
            finally:
                Path(tmp.name).unlink(missing_ok=True)
