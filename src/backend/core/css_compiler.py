"""
CSS Compiler - Modern cascade layer compilation
Replaces shell-based CSS concatenation
"""

import asyncio
from pathlib import Path
from typing import Dict, Any, Callable
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class CSSCompiler:
    """Zero-shell-script CSS compilation with @layer support"""
    
    def __init__(self):
        self.css_hig_dir = Path.home() / "development/firefox-aesthetic-pipeline/css/hig"
        self.css_build_dir = Path.home() / "development/firefox-aesthetic-pipeline/css/build"
        self.output_file = self.css_build_dir / "userChrome.css"
        
        self.css_build_dir.mkdir(parents=True, exist_ok=True)
        
        self.last_build: Dict[str, Any] = {}
    
    async def compile(self) -> Dict[str, Any]:
        """
        Compile css/hig/*.css → build/userChrome.css
        
        Uses modern @layer cascade for priority control
        """
        
        start_time = time.perf_counter()
        
        # Layer order (foundation loaded first, utilities last)
        layer_order = ["foundation", "components", "utilities"]
        
        compiled_css = []
        warnings = []
        
        # Header
        compiled_css.append("/* ===== FIREFOX AESTHETIC PIPELINE ===== */")
        compiled_css.append("/* Auto-compiled from css/hig/ */")
        compiled_css.append("/* DO NOT EDIT - Changes will be overwritten */\n")
        
        # Define layer order
        compiled_css.append("@layer foundation, components, utilities;\n")
        
        # Compile each layer
        for layer in layer_order:
            layer_file = self.css_hig_dir / f"{layer}.css"
            
            if not layer_file.exists():
                warnings.append(f"Missing layer: {layer}.css")
                continue
            
            content = layer_file.read_text()
            
            # Wrap in @layer (if not already wrapped)
            if "@layer" not in content:
                compiled_css.append(f"@layer {layer} {{")
                compiled_css.append(content)
                compiled_css.append("}\n")
            else:
                compiled_css.append(content + "\n")
        
        # Write output
        final_css = "\n".join(compiled_css)
        self.output_file.write_text(final_css)
        
        duration_ms = (time.perf_counter() - start_time) * 1000
        
        self.last_build = {
            "output_file": self.output_file,
            "duration_ms": round(duration_ms, 2),
            "warnings": warnings,
            "size_bytes": len(final_css),
            "timestamp": time.time()
        }
        
        return self.last_build
    
    async def get_build_status(self) -> Dict[str, Any]:
        """Get last compilation result"""
        return self.last_build if self.last_build else {"error": "No build yet"}
    
    async def watch_and_compile(self, callback: Callable = None):
        """
        Watch css/hig/ for changes and auto-compile
        
        Args:
            callback: Async function to call after successful compilation
        """
        
        class CSSChangeHandler(FileSystemEventHandler):
            def __init__(self, compiler, callback):
                self.compiler = compiler
                self.callback = callback
            
            def on_modified(self, event):
                if event.src_path.endswith(".css"):
                    asyncio.create_task(self._recompile())
            
            async def _recompile(self):
                await self.compiler.compile()
                if self.callback:
                    await self.callback()
        
        handler = CSSChangeHandler(self, callback)
        observer = Observer()
        observer.schedule(handler, str(self.css_hig_dir), recursive=False)
        observer.start()
        
        # Keep alive
        while True:
            await asyncio.sleep(1)
