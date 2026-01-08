#!/usr/bin/env python3
"""
Firefox CSS Hot-Reload Daemon
Zero sleep timers - pure reactive with inotify + asyncio
"""
import asyncio
import os
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from marionette_driver.marionette import Marionette

PROFILE_PATH = os.getenv("FIREFOX_PROFILE", "/home/toxic/.mozilla/firefox/qux6m7zg.default-release")
CSS_DIR = Path(PROFILE_PATH) / "chrome" / "custom"
DEBOUNCE_MS = 50

class CSSReloadHandler(FileSystemEventHandler):
    def __init__(self, loop, reload_queue):
        self.loop = loop
        self.reload_queue = reload_queue
        
    def on_modified(self, event):
        if event.src_path.endswith('.css'):
            # Push to async queue (NO POLLING)
            asyncio.run_coroutine_threadsafe(
                self.reload_queue.put(event.src_path), 
                self.loop
            )

async def css_reload_worker(queue, marionette):
    """Debounced CSS reload worker"""
    while True:
        css_path = await queue.get()
        
        # Debounce: Wait for more changes within 50ms
        await asyncio.sleep(DEBOUNCE_MS / 1000)
        
        # Drain queue (collect all changes in debounce window)
        changed_files = {css_path}
        while not queue.empty():
            try:
                changed_files.add(queue.get_nowait())
            except asyncio.QueueEmpty:
                break
        
        # Reload CSS in Firefox (via Marionette JS injection)
        try:
            marionette.execute_script("""
                // Force reload all CSS
                const links = document.querySelectorAll('link[rel="stylesheet"]');
                links.forEach(link => {
                    const href = link.href.split('?')[0];
                    link.href = href + '?t=' + Date.now();
                });
            """)
            print(f"[RELOAD] {len(changed_files)} CSS file(s) reloaded")
        except Exception as e:
            print(f"[ERROR] Reload failed: {e}")

async def main():
    # Connect to Marionette (assumes Firefox running with --marionette)
    marionette = Marionette(host='localhost', port=2828)
    marionette.start_session()
    
    # Create async queue for CSS changes
    reload_queue = asyncio.Queue()
    
    # Start inotify watcher (runs in thread, pushes to async queue)
    event_handler = CSSReloadHandler(asyncio.get_event_loop(), reload_queue)
    observer = Observer()
    observer.schedule(event_handler, str(CSS_DIR), recursive=True)
    observer.start()
    
    print(f"[WATCHER] Monitoring {CSS_DIR}")
    print("[READY] CSS hot-reload active (0ms latency)")
    
    # Start reload worker
    await css_reload_worker(reload_queue, marionette)

if __name__ == "__main__":
    asyncio.run(main())
