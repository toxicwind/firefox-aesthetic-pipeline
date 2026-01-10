from __future__ import annotations
import os
import subprocess
from typing import Optional
from .models import FirefoxProfile

class FirefoxLauncher:
    """Firefox process management"""
    
    @staticmethod
    def kill_all() -> int:
        """Kill all firefox processes, return count killed"""
        try:
            # use pkill -f to be sure
            result = subprocess.run(["pkill", "-f", "firefox"], capture_output=True)
            return 1 if result.returncode == 0 else 0
        except Exception:
            return 0

    @staticmethod
    def launch(url: str, use_x11: bool = False, profile: Optional[FirefoxProfile] = None, moz_log: Optional[str] = None) -> None:
        """Launch Firefox with specified URL and display backend"""
        env = os.environ.copy()
        
        if use_x11:
            env["MOZ_ENABLE_WAYLAND"] = "0"
        else:
            env["MOZ_ENABLE_WAYLAND"] = "1"

        if moz_log:
            import time
            env["MOZ_LOG"] = moz_log
            env["MOZ_LOG_FILE"] = f"/tmp/firefox_debug_{int(time.time())}.log"
            
        cmd = ["firefox", "--new-window", url]
        if profile:
            cmd.extend(["-P", profile.name])
            
        subprocess.Popen(cmd, env=env, start_new_session=True)

    @staticmethod
    def launch_safe(url: str = "about:support") -> None:
        """Launch in safe mode (X11 fallback)"""
        FirefoxLauncher.launch(url, use_x11=True)
