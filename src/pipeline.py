#!/usr/bin/env python3
"""
Integrated Hot-Reload Pipeline
Connects CSS watcher + Marionette + WebSocket dashboard
"""
import asyncio
import os
import json
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from marionette_driver.marionette import Marionette
import websockets

PROFILE_PATH = os.getenv("FIREFOX_PROFILE", "/home/toxic/.mozilla/firefox/qux6m7zg.default-release")
CSS_DIR = Path(PROFILE_PATH) / "chrome" / "custom"
DASHBOARD_WS = "ws://localhost:3000"
DEBOUNCE_MS = 50

class IntegratedReloadHandler(FileSystemEventHandler):
    def __init__(self, loop, reload_queue):
        self.loop = loop
        self.reload_queue = reload_queue
        
    def on_modified(self, event):
        if event.src_path.endswith('.css'):
            asyncio.run_coroutine_threadsafe(
                self.reload_queue.put(event.src_path), 
                self.loop
            )

async def reload_worker(queue, marionette, ws_uri):
    """Integrated reload + screenshot + dashboard update"""
    while True:
        css_path = await queue.get()
        
        # Debounce
        await asyncio.sleep(DEBOUNCE_MS / 1000)
        
        # Collect all changes
        changed_files = {css_path}
        while not queue.empty():
            try:
                changed_files.add(queue.get_nowait())
            except asyncio.QueueEmpty:
                break
        
        # 1. Reload CSS in Firefox
        try:
            marionette.execute_script("""
                const links = document.querySelectorAll('link[rel="stylesheet"]');
                links.forEach(link => {
                    const href = link.href.split('?')[0];
                    link.href = href + '?t=' + Date.now();
                });
            """)
            
            # 2. Take screenshot
            screenshot_path = "/tmp/firefox_live_preview.png"
            screenshot_b64 = marionette.screenshot(format='binary')
            Path(screenshot_path).write_bytes(screenshot_b64)
            
            # 3. Broadcast to dashboard
            try:
                async with websockets.connect(ws_uri) as websocket:
                    await websocket.send(json.dumps({
                        "type": "reload",
                        "files": len(changed_files),
                        "timestamp": asyncio.get_event_loop().time()
                    }))
                    
                    await websocket.send(json.dumps({
                        "type": "screenshot",
                        "url": f"/tmp/firefox_live_preview.png"
                    }))
            except:
                pass  # Dashboard not running, continue anyway
            
            print(f"[RELOAD] {len(changed_files)} CSS file(s) → Firefox updated + screenshot captured")
            
        except Exception as e:
            print(f"[ERROR] {e}")
            try:
                async with websockets.connect(ws_uri) as websocket:
                    await websocket.send(json.dumps({
                        "type": "error",
                        "message": str(e)
                    }))
            except:
                pass

async def main():
    # Connect Marionette
    print("[INIT] Connecting to Firefox Marionette...")
    marionette = Marionette(host='localhost', port=2828)
    marionette.start_session()
    print("[READY] Marionette connected")
    
    # Create queue
    reload_queue = asyncio.Queue()
    
    # Start file watcher
    handler = IntegratedReloadHandler(asyncio.get_event_loop(), reload_queue)
    observer = Observer()
    observer.schedule(handler, str(CSS_DIR), recursive=True)
    observer.start()
    
    print(f"[WATCHER] Monitoring {CSS_DIR}")
    print("[PIPELINE] Full hot-reload active (CSS → Marionette → Screenshot → Dashboard)")
    print("[INFO] Dashboard: http://localhost:3000")
    
    # Start worker
    await reload_worker(reload_queue, marionette, DASHBOARD_WS)

if __name__ == "__main__":
    asyncio.run(main())
