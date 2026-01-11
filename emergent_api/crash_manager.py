from __future__ import annotations
import json
import os
import subprocess
from pathlib import Path
from typing import List, Dict, Any, Optional

class CrashManager:
    """Detect and audit Firefox crash reports"""
    
    CRASH_PATH: Final[Path] = Path.home() / ".mozilla" / "firefox" / "Crash Reports"

    @staticmethod
    def kill_all() -> None:
        """Kill all firefox and crashreporter instances"""
        subprocess.run(["killall", "-9", "firefox", "crashreporter"], 
                       capture_output=True, check=False)

    @staticmethod
    def get_pending_reports() -> List[Path]:
        """Get list of pending crash report JSONs"""
        pending_dir = CrashManager.CRASH_PATH / "pending"
        if not pending_dir.exists():
            return []
        return list(pending_dir.glob("*.json"))

    @staticmethod
    def audit_latest() -> Optional[Dict[str, Any]]:
        """Audit the most recent crash report"""
        reports = CrashManager.get_pending_reports()
        if not reports:
            return None
        
        # Sort by mtime
        reports.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        latest = reports[0]
        
        try:
            data = json.loads(latest.read_text())
            return {
                "id": data.get("CrashID"),
                "reason": data.get("MozCrashReason"),
                "time": data.get("CrashTime"),
                "version": data.get("Version"),
                "path": str(latest)
            }
        except Exception:
            return None

    @staticmethod
    def launch_firefox(headless: bool = False) -> None:
        """Launch Firefox with stability environment flags"""
        env = os.environ.copy()
        env["MOZ_CRASHREPORTER_DISABLE"] = "1" # Don't show the UI on crash
        
        cmd = ["firefox"]
        if headless:
            cmd.append("--headless")
            
        subprocess.Popen(cmd, env=env, start_new_session=True, 
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
