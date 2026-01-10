#!/usr/bin/env python3
"""Firefox launch and process management."""
import subprocess
import os
import time
import signal

PROFILE_PATH = "/home/toxic/.mozilla/firefox/qux6m7zg.default-release"

def kill_all_firefox():
    """Kill all Firefox instances."""
    try:
        subprocess.run(["sudo", "killall", "-9", "firefox"], 
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1)
    except:
        pass

def launch_firefox(url: str, use_x11: bool = True) -> subprocess.Popen:
    """Launch Firefox with specific URL."""
    env = os.environ.copy()
    
    if use_x11:
        env["MOZ_ENABLE_WAYLAND"] = "0"
        env["GDK_BACKEND"] = "x11"
    else:
        env["MOZ_ENABLE_WAYLAND"] = "1"
        env["GDK_BACKEND"] = "wayland"
    
    env["MOZ_CRASHREPORTER_DISABLE"] = "1"
    
    proc = subprocess.Popen(
        ["/usr/bin/firefox", "--profile", PROFILE_PATH, "--new-window", url],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    
    return proc

if __name__ == "__main__":
    print("Launcher module ready. Use from main orchestrator.")
