#!/usr/bin/env python3
"""Autonomous HIG-CSS Mutation Loop.

Runs a recursive cycle of:
1. Synthesize HIG CSS patches
2. Apply via Marionette to running Firefox
3. Capture screenshots & compute diffs
4. Detect crashes (minidumps)
5. Stop on convergence or crash

No rollbacks — always forward.
"""
import os
import json
import subprocess
import time
from pathlib import Path
from hig_synthesizer import HIGSynthesizer

def ensure_firefox_marionette():
    """Ensure Firefox is running with Marionette enabled."""
    if not os.popen("ss -tnlp 2>/dev/null | grep -q ':2828'").read():
        print('Starting Firefox with Marionette...')
        subprocess.Popen([
            'env', 'LIBVA_DRIVER_NAME=',
            'MOZ_ENABLE_WAYLAND=1', 'EGL_PLATFORM=wayland',
            '/usr/bin/firefox',
            '--marionette', '--no-remote',
            '-profile', os.path.expanduser('~/.mozilla/firefox/qux6m7zg.default-release'),
            '-remote-allow-system-access'
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for i in range(30):
            if os.popen("ss -tnlp 2>/dev/null | grep -q ':2828'").read():
                break
            time.sleep(1)

def inject_css(css: str) -> bool:
    """Inject CSS via Marionette mutator."""
    result = subprocess.run([
        'python3',
        os.path.expanduser('~/.mozilla/firefox/whitesur_live_mutator.py'),
        css
    ], capture_output=True, text=True)
    return 'Injected CSS' in result.stdout

def capture_screenshot(path: str) -> bool:
    """Capture screenshot via MCP."""
    result = subprocess.run([
        os.path.expanduser('~/development/tool-mesh-stack/bin/capture.sh'),
        'screen', path
    ], capture_output=True)
    return os.path.exists(path)

def compute_diff(prev_img: str, curr_img: str) -> int:
    """Compute pixel diff between two images."""
    if not os.path.exists(prev_img):
        return -1
    result = subprocess.run([
        'compare', '-metric', 'AE', prev_img, curr_img, 'null:'
    ], capture_output=True, text=True)
    try:
        return int(result.stderr.strip())
    except:
        return 0

def check_new_minidumps(seen: set) -> bool:
    """Check if new minidumps exist."""
    dumpdir = os.path.expanduser(
        '~/.mozilla/firefox/qux6m7zg.default-release/minidumps'
    )
    if not os.path.isdir(dumpdir):
        return False
    current = set(os.listdir(dumpdir))
    return bool(current - seen)

def run_autonomous_loop(max_iterations: int = 200):
    """Run the full autonomous mutation loop."""
    outdir = Path('/tmp/hig_autonomous')
    outdir.mkdir(exist_ok=True)
    
    ensure_firefox_marionette()
    
    syn = HIGSynthesizer()
    patches = syn.synthesize_all()
    
    dumpdir = os.path.expanduser(
        '~/.mozilla/firefox/qux6m7zg.default-release/minidumps'
    )
    seen_dumps = set(os.listdir(dumpdir)) if os.path.isdir(dumpdir) else set()
    
    stable_count = 0
    prev_img = None
    
    for iteration in range(max_iterations):
        patch = patches[iteration % len(patches)]
        
        print(f'[{iteration+1}] {patch.name} (confidence: {patch.confidence})')
        
        # Inject CSS
        if not inject_css(patch.css):
            print(f'  ! injection failed, skipping')
            continue
        
        # Capture screenshot
        img_path = str(outdir / f'iter_{iteration+1:04d}_{int(time.time())}.png')
        if not capture_screenshot(img_path):
            print(f'  ! capture failed')
            continue
        
        # Compute diff
        if prev_img:
            diff = compute_diff(prev_img, img_path)
            print(f'  ~ diff: {diff} pixels')
            if diff == 0:
                stable_count += 1
            else:
                stable_count = 0
        else:
            stable_count = 0
        
        # Check for crashes
        current_dumps = set(os.listdir(dumpdir)) if os.path.isdir(dumpdir) else set()
        new = current_dumps - seen_dumps
        if new:
            print(f'  !! CRASH DETECTED: {new}')
            (outdir / 'CRASH_DETECTED.json').write_text(
                json.dumps({'iteration': iteration, 'new_dumps': list(new)})
            )
            break
        
        prev_img = img_path
        
        # Convergence check
        if stable_count >= 5:
            print(f'Converged after {iteration+1} iterations')
            break
        
        time.sleep(0.5)
    
    print(f'Loop completed. Artifacts: {outdir}')
    return outdir

if __name__ == '__main__':
    run_autonomous_loop()
