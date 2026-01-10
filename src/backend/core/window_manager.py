#!/usr/bin/env python3
"""Window management and positioning."""
import subprocess
import time
from dataclasses import dataclass
from typing import List, Optional

@dataclass
class Window:
    wid: str
    desktop: int
    x: int
    y: int
    w: int
    h: int
    host: str
    title: str

def run_cmd(cmd):
    """Execute command."""
    try:
        return subprocess.check_output(cmd, shell=isinstance(cmd, str), text=True, stderr=subprocess.DEVNULL)
    except:
        return ""

def get_windows() -> List[Window]:
    """Parse wmctrl -lG output."""
    output = run_cmd(["wmctrl", "-lG"])
    windows = []
    
    for line in output.strip().split('\n'):
        if not line:
            continue
        parts = line.split(None, 7)
        if len(parts) >= 8:
            windows.append(Window(
                wid=parts[0],
                desktop=int(parts[1]),
                x=int(parts[2]),
                y=int(parts[3]),
                w=int(parts[4]),
                h=int(parts[5]),
                host=parts[6],
                title=parts[7]
            ))
    
    return windows

def find_window(title_fragment: str) -> Optional[Window]:
    """Find window by title fragment."""
    for w in get_windows():
        if title_fragment.lower() in w.title.lower():
            return w
    return None

def set_geometry(wid: str, x: int, y: int, w: int, h: int, scale: float = 1.0):
    """Set window geometry with optional scaling."""
    sx = int(x * scale)
    sy = int(y * scale)
    sw = int(w * scale)
    sh = int(h * scale)
    
    cmd = ["wmctrl", "-i", "-r", wid, "-e", f"0,{sx},{sy},{sw},{sh}"]
    run_cmd(cmd)
    time.sleep(0.3)  # Allow WM to settle

def set_state(wid: str, action: str, properties: str):
    """Set window state (add/remove/toggle)."""
    cmd = ["wmctrl", "-i", "-r", wid, "-b", f"{action},{properties}"]
    run_cmd(cmd)
    time.sleep(0.2)

def activate_window(wid: str):
    """Raise and focus window."""
    cmd = ["wmctrl", "-i", "-a", wid]
    run_cmd(cmd)
    time.sleep(0.1)

if __name__ == "__main__":
    windows = get_windows()
    print(f"Found {len(windows)} window(s):")
    for w in windows:
        print(f"  {w.wid}: {w.title[:50]} @ ({w.x},{w.y}) {w.w}x{w.h}")
