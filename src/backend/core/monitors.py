"""
System Monitor - GPU, Compositor, Memory metrics
Replaces diagnose_firefox.sh
"""

import asyncio
import subprocess
from typing import Dict, Any
import psutil


class SystemMonitor:
    """Zero-shell-script system diagnostics"""
    
    async def get_diagnostics(self) -> Dict[str, Any]:
        """
        Full system health check
        
        Replaces: diagnose_firefox.sh
        """
        
        return {
            "wayland": await self._check_wayland(),
            "gpu": await self._check_gpu(),
            "compositor": await self._check_compositor(),
            "firefox": await self._check_firefox_processes(),
            "memory": await self._get_memory_usage()
        }
    
    async def _check_wayland(self) -> Dict[str, Any]:
        """Check if Wayland is active"""
        wayland_display = subprocess.os.environ.get("WAYLAND_DISPLAY")
        xdg_session = subprocess.os.environ.get("XDG_SESSION_TYPE")
        
        return {
            "active": wayland_display is not None,
            "display": wayland_display,
            "session_type": xdg_session
        }
    
    async def _check_gpu(self) -> Dict[str, Any]:
        """GPU info via glxinfo/vulkaninfo"""
        try:
            result = subprocess.run(
                ["glxinfo", "-B"],
                capture_output=True,
                text=True,
                timeout=2
            )
            
            lines = result.stdout.split("\n")
            renderer = next((l for l in lines if "OpenGL renderer" in l), "Unknown")
            
            return {
                "available": True,
                "renderer": renderer.split(":")[1].strip() if ":" in renderer else "Unknown"
            }
        except:
            return {"available": False, "error": "glxinfo not found"}
    
    async def _check_compositor(self) -> Dict[str, Any]:
        """Detect active compositor"""
        compositors = ["kwin_wayland", "gnome-shell", "sway", "hyprland"]
        
        for comp in compositors:
            try:
                subprocess.run(["pgrep", comp], check=True, capture_output=True)
                return {"name": comp, "running": True}
            except subprocess.CalledProcessError:
                continue
        
        return {"name": "unknown", "running": False}
    
    async def _check_firefox_processes(self) -> list[Dict[str, Any]]:
        """List all Firefox processes"""
        processes = []
        
        for proc in psutil.process_iter(["pid", "name", "memory_info", "cpu_percent"]):
            if "firefox" in proc.info["name"].lower():
                processes.append({
                    "pid": proc.info["pid"],
                    "name": proc.info["name"],
                    "memory_mb": proc.info["memory_info"].rss / 1024 / 1024,
                    "cpu_percent": proc.info["cpu_percent"]
                })
        
        return processes
    
    async def _get_memory_usage(self) -> Dict[str, Any]:
        """System memory stats"""
        mem = psutil.virtual_memory()
        
        return {
            "total_gb": round(mem.total / 1024**3, 2),
            "available_gb": round(mem.available / 1024**3, 2),
            "percent_used": mem.percent
        }
    
    async def get_gpu_status(self) -> Dict[str, Any]:
        """Detailed GPU metrics"""
        return await self._check_gpu()
