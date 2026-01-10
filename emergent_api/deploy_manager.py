from __future__ import annotations
import subprocess
from .models import FirefoxProfile
from .profile_manager import ProfileManager

class DeployManager:
    """Remote deployment operations"""
    
    @staticmethod
    def rsync_deploy(profile: FirefoxProfile, remote_host: str, remote_path: str) -> None:
        """Delta-sync chrome/ and user.js to remote via rsync"""
        chrome_dir = ProfileManager.get_chrome_dir(profile)
        user_js = ProfileManager.get_user_js(profile)
        
        # Deploy chrome dir
        subprocess.run([
            "rsync", "-avz", "--delete",
            f"{chrome_dir}/", f"{remote_host}:{remote_path}/chrome/"
        ], check=True)
        
        # Deploy user.js
        if user_js.exists():
            subprocess.run([
                "rsync", "-avz",
                str(user_js), f"{remote_host}:{remote_path}/user.js"
            ], check=True)
