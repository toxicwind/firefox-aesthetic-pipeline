from __future__ import annotations
import subprocess
import os
import signal
from typing import Final, Dict, Optional

class AmbientManager:
    """Manage background ambient audio for focus sessions"""
    
    STREAMS: Final[Dict[str, str]] = {
        "lofi": "https://stream.zeno.fm/0r0xa792kwzuv", # Example 2025 Lo-Fi stream
        "synth": "https://stream.zeno.fm/hvbe78262vzuv", # Example Synthwave
        "noise": "https://stream.zeno.fm/7679y7c42vzuv"  # Brown Noise
    }
    
    LOCK_FILE: Final[str] = "/tmp/fx_ambient.pid"

    @staticmethod
    def play(track: str) -> bool:
        """Play ambient track in background using ffplay"""
        url = AmbientManager.STREAMS.get(track)
        if not url:
            return False
            
        AmbientManager.stop() # Kill existing
        
        # Launch ffplay in background, no UI, no console output
        # -nodisp: no display window
        # -autoexit: exit on end (not likely for streams)
        process = subprocess.Popen(
            ["ffplay", "-nodisp", "-loglevel", "quiet", url],
            start_new_session=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        
        with open(AmbientManager.LOCK_FILE, "w") as f:
            f.write(str(process.pid))
            
        return True

    @staticmethod
    def stop() -> None:
        """Stop current ambient audio"""
        if os.path.exists(AmbientManager.LOCK_FILE):
            try:
                with open(AmbientManager.LOCK_FILE, "r") as f:
                    pid = int(f.read().strip())
                os.kill(pid, signal.SIGTERM)
            except Exception:
                # System-wide backup: killall
                subprocess.run(["killall", "ffplay"], capture_output=True, check=False)
            finally:
                if os.path.exists(AmbientManager.LOCK_FILE):
                    os.remove(AmbientManager.LOCK_FILE)
        else:
            subprocess.run(["killall", "ffplay"], capture_output=True, check=False)
