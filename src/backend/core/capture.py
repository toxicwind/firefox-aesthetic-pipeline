#!/usr/bin/env python3
"""Screen capture utilities."""
import subprocess
from monitors import Monitor
from pathlib import Path

def run_cmd(cmd):
    """Execute command."""
    try:
        subprocess.run(cmd, shell=isinstance(cmd, str), check=True, 
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except:
        return False

def capture_monitor(monitor: Monitor, output_path: str) -> bool:
    """Capture specific monitor using import."""
    crop = f"{monitor.width}x{monitor.height}+{monitor.offset_x}+{monitor.offset_y}"
    cmd = ["import", "-window", "root", "-crop", crop, output_path]
    return run_cmd(cmd)

def capture_full_desktop(output_path: str) -> bool:
    """Capture entire desktop root window."""
    cmd = ["import", "-window", "root", output_path]
    return run_cmd(cmd)

def capture_window(wid: str, output_path: str) -> bool:
    """Capture specific window by ID."""
    cmd = ["import", "-window", wid, output_path]
    return run_cmd(cmd)

def stitch_horizontal(images: list, output_path: str) -> bool:
    """Stitch multiple images horizontally."""
    cmd = ["convert", "+append"] + images + [output_path]
    return run_cmd(cmd)

if __name__ == "__main__":
    print("Capture module ready. Use from main orchestrator.")
