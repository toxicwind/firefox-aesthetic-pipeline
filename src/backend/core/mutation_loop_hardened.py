#!/usr/bin/env python3
"""Autonomous HIG-CSS Mutation Loop (Hardened).

Direct subprocess runners, high-confidence opinionated iteration.
"""
import os
import json
import subprocess
import time
from pathlib import Path

# Hardcoded HIG patches (self-contained)
HIG_PATCHES = [
    ("toolbar_flatten", """
#navigator-toolbox, #titlebar {
  backdrop-filter: none !important;
  background-color: #FFFFFF !important;
  border-bottom: 1px solid rgba(0, 0, 0, 0.06) !important;
  padding: 4px 8px !important;
}
""", 0.95),
    
    ("tab_simplify", """
.tab-background, .tab-background[selected] {
  border-radius: 6px !important;
  box-shadow: none !important;
  background-clip: padding-box !important;
  border: 1px solid rgba(0, 0, 0, 0.06) !important;
}
.tabbrowser-tab[selected] .tab-background {
  background-color: rgba(0, 122, 255, 0.08) !important;
  border-color: #007AFF !important;
}
.tabbrowser-tab {
  padding: 4px 12px !important;
  height: 36px !important;
  min-height: 36px !important;
}
""", 0.93),
    
    ("accent_subtle", """
:root {
  --hig-accent: #007AFF !important;
}
.toolbarbutton-1:hover {
  background-color: rgba(0, 122, 255, 0.08) !important;
  border-radius: 8px !important;
}
""", 0.92),
    
    ("spacing_harmony", """
#TabsToolbar, .toolbar {
  padding: 4px 8px !important;
  gap: 4px !important;
}
.toolbarbutton-1 {
  padding: 4px !important;
}
""", 0.88),
    
    ("shadows_none", """
* {
  box-shadow: none !important;
  text-shadow: none !important;
}
""", 0.90),
    
    ("corners_rounded", """
.tab-background {
  border-radius: 6px !important;
}
.toolbarbutton-1 {
  border-radius: 8px !important;
}
""", 0.87),
    
    ("titlebar_minimal", """
#titlebar {
  padding-top: 4px !important;
  padding-bottom: 4px !important;
}
.titlebar-label {
  font-weight: 500 !important;
  font-size: 12px !important;
  letter-spacing: 0.2px !important;
}
""", 0.85),
    
    ("button_hover", """
.toolbarbutton-1:hover:not([disabled]) {
  background-color: rgba(0, 122, 255, 0.08) !important;
  border-radius: 8px !important;
}
""", 0.84),
    
    ("border_separators", """
#navigator-toolbox {
  border-bottom: 1px solid rgba(0, 0, 0, 0.06) !important;
}
""", 0.82),
]

def run_loop(max_iter: int = 100):
    """Run full mutation loop."""
    outdir = Path('/tmp/hig_autonomous')
    outdir.mkdir(exist_ok=True)
    
    mutator_path = os.path.expanduser('~/.mozilla/firefox/whitesur_live_mutator.py')
    capture_path = os.path.expanduser('~/development/tool-mesh-stack/bin/capture.sh')
    
    prev_img = None
    stable_count = 0
    
    for i in range(max_iter):
        name, css, conf = HIG_PATCHES[i % len(HIG_PATCHES)]
        
        # Inject
        proc = subprocess.run(
            ['python3', mutator_path, css],
            capture_output=True, text=True, timeout=10
        )
        injected = 'Injected CSS' in proc.stdout
        print(f'[{i+1}] {name} (conf={conf}) ... {"OK" if injected else "FAIL"}')
        
        if not injected:
            continue
        
        # Capture
        img = str(outdir / f'iter_{i+1:04d}_{int(time.time())}.png')
        try:
            subprocess.run(
                [capture_path, 'screen', img],
                timeout=15, capture_output=True
            )
            if os.path.exists(img):
                size = os.path.getsize(img)
                print(f'  captured {size} bytes')
        except Exception as e:
            print(f'  capture error: {e}')
            continue
        
        # Diff
        if prev_img:
            try:
                proc = subprocess.run(
                    ['compare', '-metric', 'AE', prev_img, img, 'null:'],
                    capture_output=True, text=True, timeout=5
                )
                diff = int(proc.stderr.strip())
                print(f'  diff: {diff} pixels')
                if diff == 0:
                    stable_count += 1
                else:
                    stable_count = 0
                if stable_count >= 5:
                    print(f'Converged at iteration {i+1}')
                    break
            except:
                pass
        
        prev_img = img
        time.sleep(0.5)
    
    print(f'\nDone. Output: {outdir}')

if __name__ == '__main__':
    run_loop()
