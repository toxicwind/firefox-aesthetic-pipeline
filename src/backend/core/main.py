#!/usr/bin/env python3
"""Firefox Aesthetic Deep Verification - ULTRA-FAST MODE"""
import sys, time
from pathlib import Path
import monitors, window_manager as wm, verifier, capture, firefox_launcher

BG_URL = "file:///home/toxic/glass_test.html"
FG_URL = "about:support"

def wait_for_window(title_fragment, max_attempts=20, delay=0.1):
    for _ in range(max_attempts):
        w = wm.find_window(title_fragment)
        if w:
            return w
        time.sleep(delay)
    return None

def main():
    print("=== FAST VERIFY ===")
    
    # Detect
    mon_list = sorted(monitors.parse_xrandr(), key=lambda m: m.offset_x)
    target_mon = mon_list[0]  # Monitor 0
    print(f"Target: {target_mon.name} ({target_mon.width}x{target_mon.height})")
    
    # Clean
    firefox_launcher.kill_all_firefox()
    
    # BG
    firefox_launcher.launch_firefox(BG_URL, use_x11=True)
    bg_win = wait_for_window("Verification", max_attempts=30)
    if not bg_win:
        print("ERROR: BG timeout")
        sys.exit(1)
    
    # 2x coords for wmctrl
    wx = target_mon.offset_x * 2
    wy = target_mon.offset_y * 2
    ww = target_mon.width * 2
    wh = target_mon.height * 2
    
    # Position BG (fullscreen-like on Mon 0)
    wm.set_state(bg_win.wid, "remove", "maximized_vert,maximized_horz,fullscreen")
    wm.set_geometry(bg_win.wid, wx, wy, ww, wh, 1.0)
    
    # FG
    firefox_launcher.launch_firefox(FG_URL, use_x11=True)
    fg_win = wait_for_window("Troubleshooting", max_attempts=30)
    if not fg_win:
        print("ERROR: FG timeout")
        sys.exit(1)
    
    # FORCE FG to Mon 0 first (it may have spawned on Mon 1)
    wm.set_state(fg_win.wid, "remove", "maximized_vert,maximized_horz,fullscreen")
    # Move to Mon 0 origin first (coarse)
    wm.set_geometry(fg_win.wid, wx, wy, 800, 600, 1.0)
    time.sleep(0.2)
    
    # Now center it
    fg_w2x = 1000 * 2
    fg_h2x = 600 * 2
    fg_x = wx + (ww - fg_w2x) // 2
    fg_y = wy + (wh - fg_h2x) // 2
    wm.set_geometry(fg_win.wid, fg_x, fg_y, fg_w2x, fg_h2x, 1.0)
    
    # Verify
    time.sleep(0.3)
    bg_win = wm.find_window(bg_win.title)
    fg_win = wm.find_window(fg_win.title)
    
    bounds = (wx, wy, wx + ww, wy + wh)
    
    if not verifier.verify_window_in_bounds(bg_win, bounds, 400):
        print(f"FAIL: BG @ ({bg_win.x},{bg_win.y}) not in {bounds}")
        sys.exit(1)
    
    if not verifier.verify_window_in_bounds(fg_win, bounds, 400):
        print(f"FAIL: FG @ ({fg_win.x},{fg_win.y}) not in {bounds}")
        sys.exit(1)
    
    print(f"✓ BG: ({bg_win.x},{bg_win.y})")
    print(f"✓ FG: ({fg_win.x},{fg_win.y})")
    print("PASS")
    
    # Capture
    out = Path("/tmp/firefox_verified.png")
    capture.capture_monitor(target_mon, str(out))
    print(f"Evidence: {out}")

if __name__ == "__main__":
    main()
