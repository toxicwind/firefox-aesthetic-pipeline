#!/usr/bin/env python3
"""
ASYNC-HARDENED Window Manager
==============================
Fully async X11/Wayland window operations to prevent Firefox IPC blocking.
"""
import asyncio
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Window:
    """Window metadata."""
    wid: str
    title: str
    x: int
    y: int
    width: int
    height: int
    desktop: int


@dataclass
class Monitor:
    """Monitor metadata."""
    name: str
    x: int
    y: int
    width: int
    height: int
    primary: bool


async def run_cmd(cmd):
    """Run shell command asynchronously."""
    if isinstance(cmd, str):
        proc = await asyncio.create_subprocess_shell(
            cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
    else:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
    
    stdout, stderr = await proc.communicate()
    return stdout.decode()


async def get_windows() -> List[Window]:
    """Get list of all windows (async)."""
    output = await run_cmd(['wmctrl', '-lG'])
    
    windows = []
    for line in output.strip().split('\n'):
        if not line:
            continue
        
        parts = line.split(None, 7)
        if len(parts) < 8:
            continue
        
        wid, desktop, x, y, w, h, host, title = parts
        windows.append(Window(
            wid=wid,
            title=title,
            x=int(x),
            y=int(y),
            width=int(w),
            height=int(h),
            desktop=int(desktop)
        ))
    
    return windows


async def find_window(title_fragment: str) -> Optional[Window]:
    """Find window by title fragment (async)."""
    windows = await get_windows()
    for w in windows:
        if title_fragment.lower() in w.title.lower():
            return w
    return None


async def set_geometry(wid: str, x: int, y: int, w: int, h: int, scale: float = 1.0):
    """Set window geometry (async)."""
    x, y, w, h = int(x * scale), int(y * scale), int(w * scale), int(h * scale)
    
    await run_cmd(['wmctrl', '-i', '-r', wid, '-e', f'0,{x},{y},{w},{h}'])
    
    # Allow WM to settle (async)
    await asyncio.sleep(0.3)


async def set_state(wid: str, action: str, properties: str):
    """Set window state (async)."""
    await run_cmd(['wmctrl', '-i', '-r', wid, '-b', f'{action},{properties}'])
    await asyncio.sleep(0.2)


async def activate_window(wid: str):
    """Activate (focus) window (async)."""
    await run_cmd(['wmctrl', '-i', '-a', wid])


async def get_monitors() -> List[Monitor]:
    """Get list of all monitors (async)."""
    output = await run_cmd(['xrandr', '--current'])
    
    monitors = []
    for line in output.split('\n'):
        if ' connected' in line:
            parts = line.split()
            name = parts[0]
            
            # Parse geometry (e.g., "2560x1440+0+0")
            for part in parts:
                if 'x' in part and '+' in part:
                    res, pos = part.split('+', 1)
                    width, height = map(int, res.split('x'))
                    x, y = map(int, pos.split('+'))
                    
                    primary = 'primary' in line
                    
                    monitors.append(Monitor(
                        name=name,
                        x=x,
                        y=y,
                        width=width,
                        height=height,
                        primary=primary
                    ))
                    break
    
    return monitors


# Example usage
async def main():
    """Test window manager async operations."""
    print('[ASYNC-WM] Testing async window manager...')
    
    # Get all monitors
    monitors = await get_monitors()
    print(f'[ASYNC-WM] Found {len(monitors)} monitors:')
    for m in monitors:
        print(f'  {m.name}: {m.width}x{m.height} at ({m.x}, {m.y})')
    
    # Get all windows
    windows = await get_windows()
    print(f'[ASYNC-WM] Found {len(windows)} windows')
    
    # Find Firefox window
    ff_window = await find_window('Firefox')
    if ff_window:
        print(f'[ASYNC-WM] Firefox window: {ff_window.wid}')
        print(f'  Position: ({ff_window.x}, {ff_window.y})')
        print(f'  Size: {ff_window.width}x{ff_window.height}')


if __name__ == '__main__':
    asyncio.run(main())
