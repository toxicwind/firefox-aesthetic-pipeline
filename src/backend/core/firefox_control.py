"""
Firefox Controller - Replaces ALL firefox-launch-*.sh scripts
Handles Wayland, VAAPI, Marionette, addon installation
"""

import asyncio
import subprocess
import signal
import psutil
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass


@dataclass
class FirefoxProcess:
    pid: int
    wayland: bool
    vaapi: bool
    marionette_port: int


class FirefoxController:
    """Zero-shell-script Firefox control"""
    
    def __init__(self):
        self.process: Optional[FirefoxProcess] = None
        self.firefox_binary = self._find_firefox()
        self.profile_path = Path.home() / ".mozilla/firefox/qux6m7zg.default-release"
    
    def _find_firefox(self) -> Path:
        """Locate Firefox binary"""
        candidates = [
            Path("/usr/bin/firefox"),
            Path("/usr/lib/firefox/firefox"),
            Path("/opt/firefox/firefox"),
        ]
        
        for candidate in candidates:
            if candidate.exists():
                return candidate
        
        raise FileNotFoundError("Firefox binary not found")
    
    async def launch(
        self,
        wayland: bool = True,
        vaapi: bool = False,
        marionette: bool = True,
        custom_args: list[str] = None
    ) -> int:
        """
        Launch Firefox with modern flags
        
        Replaces:
        - firefox-launch-safe.sh
        - firefox-launch-wayland-nvidia.sh
        - enable_marionette.sh
        - disable_vaapi_and_hwaccel.sh
        """
        
        # Stop existing instance
        if self.process:
            await self.stop()
        
        # Build environment
        env = {}
        if wayland:
            env["MOZ_ENABLE_WAYLAND"] = "1"
            env["MOZ_WAYLAND_USE_VAAPI"] = "1" if vaapi else "0"
        
        # Build command
        cmd = [str(self.firefox_binary)]
        
        if marionette:
            cmd.extend(["--marionette", "--remote-debugging-port=2828"])
        
        # Disable VAAPI if requested (NVIDIA workaround)
        if not vaapi:
            cmd.append("--disable-gpu")
        
        # Custom args
        if custom_args:
            cmd.extend(custom_args)
        
        # Launch
        proc = subprocess.Popen(
            cmd,
            env={**subprocess.os.environ, **env},
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True
        )
        
        self.process = FirefoxProcess(
            pid=proc.pid,
            wayland=wayland,
            vaapi=vaapi,
            marionette_port=2828 if marionette else 0
        )
        
        # Wait for startup
        await asyncio.sleep(2)
        
        return proc.pid
    
    async def stop(self):
        """Kill Firefox gracefully"""
        if not self.process:
            return
        
        try:
            proc = psutil.Process(self.process.pid)
            proc.send_signal(signal.SIGTERM)
            
            # Wait up to 5s for graceful shutdown
            for _ in range(50):
                if not proc.is_running():
                    break
                await asyncio.sleep(0.1)
            
            # Force kill if still alive
            if proc.is_running():
                proc.kill()
        
        except psutil.NoSuchProcess:
            pass
        
        self.process = None
    
    async def restart(self):
        """Restart Firefox (hot CSS reload)"""
        config = None
        if self.process:
            config = {
                "wayland": self.process.wayland,
                "vaapi": self.process.vaapi,
                "marionette": self.process.marionette_port > 0
            }
        
        await self.stop()
        await asyncio.sleep(1)
        
        if config:
            await self.launch(**config)
    
    async def get_status(self) -> Dict[str, Any]:
        """Get current Firefox state"""
        if not self.process:
            return {"running": False}
        
        try:
            proc = psutil.Process(self.process.pid)
            return {
                "running": True,
                "pid": self.process.pid,
                "wayland": self.process.wayland,
                "vaapi": self.process.vaapi,
                "marionette_port": self.process.marionette_port,
                "memory_mb": proc.memory_info().rss / 1024 / 1024,
                "cpu_percent": proc.cpu_percent(interval=0.1)
            }
        except psutil.NoSuchProcess:
            self.process = None
            return {"running": False}
    
    async def reload_stylesheets(self):
        """Hot-reload CSS without restart (via Marionette)"""
        if not self.process or self.process.marionette_port == 0:
            raise RuntimeError("Marionette not enabled")
        
        # Use playwright to execute Marionette command
        from playwright.async_api import async_playwright
        
        async with async_playwright() as p:
            browser = await p.firefox.connect_over_cdp(
                f"http://localhost:{self.process.marionette_port}"
            )
            
            page = await browser.new_page()
            
            # Force stylesheet reload
            await page.evaluate("""
                const styleSheets = document.styleSheets;
                for (let sheet of styleSheets) {
                    if (sheet.href && sheet.href.includes('userChrome')) {
                        sheet.disabled = true;
                        setTimeout(() => sheet.disabled = false, 100);
                    }
                }
            """)
            
            await browser.close()
    
    async def set_pref(self, key: str, value: Any, user_prefs: bool = True):
        """
        Update about:config preference (replaces toggle_prefs.sh)
        
        Args:
            key: Preference key (e.g., "browser.tabs.drawInTitlebar")
            value: New value (str, int, bool)
            user_prefs: If True, write to user.js (persistent)
        """
        
        if user_prefs:
            # Append to user.js
            user_js = self.profile_path / "user.js"
            
            if isinstance(value, bool):
                pref_line = f'user_pref("{key}", {str(value).lower()});\n'
            elif isinstance(value, int):
                pref_line = f'user_pref("{key}", {value});\n'
            else:
                pref_line = f'user_pref("{key}", "{value}");\n'
            
            with user_js.open("a") as f:
                f.write(pref_line)
        
        else:
            # Live update via Marionette
            await self._marionette_execute(f"""
                Services.prefs.set{type(value).__name__.capitalize()}Pref(
                    "{key}",
                    {value}
                );
            """)
    
    async def install_addon(self, xpi_path: str) -> str:
        """
        Install Firefox addon (replaces install_addons.sh)
        
        Returns: Addon ID
        """
        xpi = Path(xpi_path)
        if not xpi.exists():
            raise FileNotFoundError(f"XPI not found: {xpi_path}")
        
        # Use Marionette to install
        result = await self._marionette_execute(f"""
            const {{ AddonManager }} = ChromeUtils.import(
                "resource://gre/modules/AddonManager.jsm"
            );
            
            const install = await AddonManager.getInstallForFile(
                new File("{xpi.absolute()}")
            );
            
            await install.install();
            return install.addon.id;
        """)
        
        return result
    
    async def _marionette_execute(self, script: str) -> Any:
        """Execute JavaScript via Marionette"""
        if not self.process or self.process.marionette_port == 0:
            raise RuntimeError("Marionette not enabled")
        
        from playwright.async_api import async_playwright
        
        async with async_playwright() as p:
            browser = await p.firefox.connect_over_cdp(
                f"http://localhost:{self.process.marionette_port}"
            )
            
            page = await browser.new_page()
            result = await page.evaluate(script)
            await browser.close()
            
            return result
