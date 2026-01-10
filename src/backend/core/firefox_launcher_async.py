#!/usr/bin/env python3
"""
ASYNC-HARDENED Firefox Launcher
================================
Fully async Firefox process management to prevent compositor deadlocks.
"""
import asyncio
from pathlib import Path
from typing import Optional
import os


async def kill_all_firefox():
    """Kill all Firefox processes (async)."""
    print('[ASYNC-FF] Killing all Firefox processes...')
    
    proc = await asyncio.create_subprocess_exec(
        'pkill', '-9', 'firefox',
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    await proc.communicate()
    
    # Wait for processes to die
    await asyncio.sleep(1)
    
    print('[ASYNC-FF] Firefox processes terminated')


async def launch_firefox(
    url: str = 'about:blank',
    use_x11: bool = False,
    profile: Optional[str] = None,
    marionette: bool = True
) -> asyncio.subprocess.Process:
    """Launch Firefox with async process management."""
    
    if profile is None:
        profile = str(Path.home() / '.mozilla/firefox/qux6m7zg.default-release')
    
    env = os.environ.copy()
    
    if not use_x11:
        # Use Wayland
        env['MOZ_ENABLE_WAYLAND'] = '1'
        env['EGL_PLATFORM'] = 'wayland'
    
    # Disable VAAPI to prevent GPU crashes
    env['LIBVA_DRIVER_NAME'] = ''
    env['MOZ_DISABLE_WAAPI'] = '1'
    
    # Force WebRender but with safe settings
    env['MOZ_WEBRENDER'] = '1'
    env['MOZ_ACCELERATED'] = '1'
    
    args = ['/usr/bin/firefox']
    
    if marionette:
        args.extend(['--marionette', '--no-remote', '-remote-allow-system-access'])
    
    args.extend(['-profile', profile, url])
    
    print(f'[ASYNC-FF] Launching Firefox...')
    print(f'  URL: {url}')
    print(f'  Profile: {profile}')
    print(f'  Marionette: {marionette}')
    print(f'  Display: {"X11" if use_x11 else "Wayland"}')
    
    proc = await asyncio.create_subprocess_exec(
        *args,
        env=env,
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.PIPE
    )
    
    # Wait for Firefox to start (check stderr for startup messages)
    await asyncio.sleep(2)
    
    if marionette:
        # Wait for Marionette port
        for i in range(30):
            check_proc = await asyncio.create_subprocess_exec(
                'ss', '-tnlp',
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL
            )
            stdout, _ = await check_proc.communicate()
            
            if b':2828' in stdout:
                print('[ASYNC-FF] Firefox Marionette ready')
                break
            
            await asyncio.sleep(1)
        else:
            print('[ASYNC-FF] Warning: Marionette port not detected')
    
    return proc


async def wait_for_firefox_ready(timeout: int = 30) -> bool:
    """Wait for Firefox to be ready for Marionette connections."""
    for i in range(timeout):
        proc = await asyncio.create_subprocess_exec(
            'ss', '-tnlp',
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL
        )
        stdout, _ = await proc.communicate()
        
        if b':2828' in stdout:
            return True
        
        await asyncio.sleep(1)
    
    return False


async def main():
    """Test Firefox launcher."""
    print('[ASYNC-FF] Testing async Firefox launcher...')
    
    # Kill existing Firefox
    await kill_all_firefox()
    
    # Launch new Firefox
    proc = await launch_firefox(
        url='about:blank',
        use_x11=False,
        marionette=True
    )
    
    print(f'[ASYNC-FF] Firefox PID: {proc.pid}')
    
    # Wait a bit
    await asyncio.sleep(5)
    
    # Check if still running
    if proc.returncode is None:
        print('[ASYNC-FF] Firefox is running')
    else:
        print(f'[ASYNC-FF] Firefox exited with code {proc.returncode}')


if __name__ == '__main__':
    asyncio.run(main())
