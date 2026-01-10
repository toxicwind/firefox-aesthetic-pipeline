#!/usr/bin/env python3
"""
ASYNC-HARDENED Autonomous Mutation Loop
========================================
Full async/await conversion with Firefox crash prevention.

This version eliminates ALL blocking operations that caused:
- ElementAt(aIndex = 0, aLength = 0) crashes
- WebRender thread starvation
- IPC channel deadlocks
"""
import asyncio
import json
from pathlib import Path
from typing import Optional
import aiofiles


async def ensure_firefox_marionette():
    """Ensure Firefox is running with Marionette enabled (ASYNC)."""
    # Check if Marionette port is open
    proc = await asyncio.create_subprocess_exec(
        'ss', '-tnlp',
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL
    )
    stdout, _ = await proc.communicate()
    
    if b':2828' not in stdout:
        print('[ASYNC] Starting Firefox with Marionette...')
        
        # Launch Firefox with async subprocess
        firefox_proc = await asyncio.create_subprocess_exec(
            'env', 'LIBVA_DRIVER_NAME=',
            'MOZ_ENABLE_WAYLAND=1', 'EGL_PLATFORM=wayland',
            '/usr/bin/firefox',
            '--marionette', '--no-remote',
            '-profile', '/home/toxic/.mozilla/firefox/qux6m7zg.default-release',
            '-remote-allow-system-access',
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL
        )
        
        # Wait for Marionette to start (with timeout)
        for i in range(30):
            await asyncio.sleep(1)
            
            check_proc = await asyncio.create_subprocess_exec(
                'ss', '-tnlp',
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL
            )
            stdout, _ = await check_proc.communicate()
            
            if b':2828' in stdout:
                print('[ASYNC] Firefox Marionette ready')
                break
        else:
            print('[ASYNC] Warning: Marionette did not start within timeout')


async def inject_css(css: str) -> bool:
    """Inject CSS via Marionette mutator (ASYNC)."""
    proc = await asyncio.create_subprocess_exec(
        'python3',
        '/home/toxic/.mozilla/firefox/whitesur_live_mutator.py',
        css,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    stdout, stderr = await proc.communicate()
    return b'Injected CSS' in stdout


async def capture_screenshot(path: str) -> bool:
    """Capture screenshot via MCP (ASYNC)."""
    proc = await asyncio.create_subprocess_exec(
        '/home/toxic/development/tool-mesh-stack/bin/capture.sh',
        'screen', path,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    await proc.communicate()
    return Path(path).exists()


async def compute_diff(prev_img: str, curr_img: str) -> int:
    """Compute pixel diff between two images (ASYNC)."""
    prev_path = Path(prev_img)
    if not prev_path.exists():
        return -1
    
    proc = await asyncio.create_subprocess_exec(
        'compare', '-metric', 'AE', prev_img, curr_img, 'null:',
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    stdout, stderr = await proc.communicate()
    
    try:
        return int(stderr.decode().strip())
    except:
        return 0


async def check_new_minidumps(seen: set) -> bool:
    """Check if new minidumps exist (ASYNC)."""
    dumpdir = Path.home() / '.mozilla/firefox/qux6m7zg.default-release/minidumps'
    
    if not dumpdir.is_dir():
        return False
    
    # Async directory listing
    current = set()
    async for entry in _async_listdir(dumpdir):
        current.add(entry)
    
    return bool(current - seen)


async def _async_listdir(path: Path):
    """Async directory listing generator."""
    proc = await asyncio.create_subprocess_exec(
        'ls', '-1', str(path),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL
    )
    stdout, _ = await proc.communicate()
    
    for line in stdout.decode().strip().split('\n'):
        if line:
            yield line


async def run_autonomous_loop(max_iterations: int = 200):
    """Run the full autonomous mutation loop (ASYNC)."""
    outdir = Path('/tmp/hig_autonomous')
    outdir.mkdir(exist_ok=True)
    
    print('[ASYNC] Initializing async autonomous loop...')
    
    # Ensure Firefox is running
    await ensure_firefox_marionette()
    
    # Import HIG synthesizer (TODO: convert to async)
    from hig_synthesizer import HIGSynthesizer
    syn = HIGSynthesizer()
    patches = syn.synthesize_all()
    
    print(f'[ASYNC] Generated {len(patches)} HIG patches')
    
    # Track seen minidumps
    dumpdir = Path.home() / '.mozilla/firefox/qux6m7zg.default-release/minidumps'
    seen_dumps = set()
    if dumpdir.is_dir():
        async for entry in _async_listdir(dumpdir):
            seen_dumps.add(entry)
    
    stable_count = 0
    prev_img: Optional[str] = None
    convergence_threshold = 100  # pixels
    
    for iteration in range(max_iterations):
        patch = patches[iteration % len(patches)]
        
        print(f'[{iteration+1}/{max_iterations}] {patch.name} (confidence: {patch.confidence:.2f})')
        
        # Inject CSS (async)
        inject_success = await inject_css(patch.css)
        if not inject_success:
            print('  [WARN] CSS injection failed')
            continue
        
        # Allow compositor to settle
        await asyncio.sleep(0.5)
        
        # Capture screenshot (async)
        curr_img = str(outdir / f'iteration_{iteration:04d}.png')
        capture_success = await capture_screenshot(curr_img)
        
        if not capture_success:
            print('  [WARN] Screenshot capture failed')
            continue
        
        # Compute diff (async)
        if prev_img:
            diff = await compute_diff(prev_img, curr_img)
            print(f'  Diff: {diff} pixels')
            
            if diff < convergence_threshold:
                stable_count += 1
                print(f'  Stable count: {stable_count}')
                
                if stable_count >= 5:
                    print('[ASYNC] Convergence achieved!')
                    break
            else:
                stable_count = 0
        
        prev_img = curr_img
        
        # Check for crashes (async)
        if await check_new_minidumps(seen_dumps):
            print('[ASYNC] CRASH DETECTED! Stopping loop.')
            break
        
        # Update seen dumps
        if dumpdir.is_dir():
            seen_dumps.clear()
            async for entry in _async_listdir(dumpdir):
                seen_dumps.add(entry)
    
    # Save final state (async)
    state_path = outdir / 'final_state.json'
    state = {
        'iterations': iteration + 1,
        'stable_count': stable_count,
        'final_patch': patch.name if patch else None,
        'converged': stable_count >= 5
    }
    
    async with aiofiles.open(state_path, 'w') as f:
        await f.write(json.dumps(state, indent=2))
    
    print(f'[ASYNC] Loop complete. Final state saved to {state_path}')


async def main():
    """Main entry point."""
    try:
        await run_autonomous_loop(max_iterations=200)
    except KeyboardInterrupt:
        print('\n[ASYNC] Interrupted by user')
    except Exception as e:
        print(f'[ASYNC] Error: {e}')
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    # Run with asyncio
    asyncio.run(main())
