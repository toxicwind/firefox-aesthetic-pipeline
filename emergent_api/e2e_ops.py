"""End-to-End Testing Operations - Exhumed from test.sh and run_e2e.sh
Hardened, type-safe test orchestration.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Final, List, Optional, Dict, Any

from .models import FirefoxProfile
from .profile_manager import ProfileManager
from .launcher import FirefoxLauncher
from .prefs_manager import PrefsManager
from .settings_manager import SettingsManager
from .css_manager import CSSManager


@dataclass(frozen=True)
class TestResult:
    """Immutable test execution result"""
    test_name: str
    success: bool
    duration_ms: int
    stdout: str
    stderr: str
    artifacts: List[Path]


@dataclass(frozen=True)
class Monitor:
    """Display monitor metadata"""
    name: str
    width: int
    height: int
    offset_x: int
    offset_y: int
    is_primary: bool


class MonitorDetector:
    """X11/Wayland monitor detection"""
    
    @staticmethod
    def parse_xrandr() -> List[Monitor]:
        """Parse xrandr output for monitor configuration"""
        try:
            result = subprocess.run(
                ["xrandr", "--query"],
                capture_output=True,
                text=True,
                check=True
            )
        except (subprocess.CalledProcessError, FileNotFoundError):
            return []
        
        monitors = []
        for line in result.stdout.split("\n"):
            if " connected" in line:
                parts = line.split()
                name = parts[0]
                
                # Parse geometry: 1920x1080+0+0
                for part in parts:
                    if "x" in part and "+" in part:
                        geometry = part.split("+")
                        dims = geometry[0].split("x")
                        width = int(dims[0])
                        height = int(dims[1])
                        offset_x = int(geometry[1])
                        offset_y = int(geometry[2])
                        
                        is_primary = "primary" in line
                        
                        monitors.append(Monitor(
                            name=name,
                            width=width,
                            height=height,
                            offset_x=offset_x,
                            offset_y=offset_y,
                            is_primary=is_primary
                        ))
                        break
        
        return monitors


class WindowManager:
    """X11 window manipulation via wmctrl"""
    
    @staticmethod
    def find_window(title_fragment: str) -> Optional[Dict[str, Any]]:
        """Find window by title fragment"""
        try:
            result = subprocess.run(
                ["wmctrl", "-l", "-G"],
                capture_output=True,
                text=True,
                check=True
            )
        except (subprocess.CalledProcessError, FileNotFoundError):
            return None
        
        for line in result.stdout.split("\n"):
            if title_fragment.lower() in line.lower():
                parts = line.split(None, 7)
                if len(parts) >= 8:
                    return {
                        "wid": parts[0],
                        "desktop": int(parts[1]),
                        "x": int(parts[2]),
                        "y": int(parts[3]),
                        "width": int(parts[4]),
                        "height": int(parts[5]),
                        "host": parts[6],
                        "title": parts[7]
                    }
        return None
    
    @staticmethod
    def set_geometry(wid: str, x: int, y: int, width: int, height: int, scale: float = 1.0) -> bool:
        """Set window geometry (coordinates are 2x for HiDPI)"""
        try:
            subprocess.run(
                ["wmctrl", "-i", "-r", wid, "-e", f"0,{x},{y},{width},{height}"],
                check=True,
                capture_output=True
            )
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    @staticmethod
    def set_state(wid: str, action: str, properties: str) -> bool:
        """Set window state (action: add|remove|toggle, properties: comma-separated)"""
        try:
            subprocess.run(
                ["wmctrl", "-i", "-r", wid, "-b", f"{action},{properties}"],
                check=True,
                capture_output=True
            )
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False


class CaptureManager:
    """Screenshot capture operations"""
    
    @staticmethod
    def capture_monitor(monitor: Monitor, output_path: Path) -> bool:
        """Capture screenshot of specific monitor using scrot"""
        try:
            # scrot geometry format: WIDTHxHEIGHT+XOFFSET+YOFFSET
            geometry = f"{monitor.width}x{monitor.height}+{monitor.offset_x}+{monitor.offset_y}"
            subprocess.run(
                ["scrot", "-a", geometry, str(output_path)],
                check=True,
                capture_output=True
            )
            return output_path.exists()
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    @staticmethod
    def capture_window(wid: str, output_path: Path) -> bool:
        """Capture screenshot of specific window"""
        try:
            subprocess.run(
                ["import", "-window", wid, str(output_path)],
                check=True,
                capture_output=True
            )
            return output_path.exists()
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False


class TestOrchestrator:
    """High-level test execution"""
    
    @staticmethod
    def pre_test_stability_check(profile: Optional[FirefoxProfile] = None):
        """Reset problematic prefs and ensure shell mode is sane before testing"""
        # 1. Ensure shell mode is tee-stream for better test capture/readability
        SettingsManager.set_shell_mode("tee-stream")
        
        # 2. Reset forced graphics prefs if profile is available
        target = profile or ProfileManager.find_profile()
        if target:
            PrefsManager.reset_stability_prefs(target)

    @staticmethod
    def wait_for_window(title_fragment: str, max_attempts: int = 20, delay: float = 0.1) -> Optional[Dict[str, Any]]:
        """Poll for window appearance"""
        for _ in range(max_attempts):
            win = WindowManager.find_window(title_fragment)
            if win:
                return win
            time.sleep(delay)
        return None
    
    @staticmethod
    def verify_window_in_bounds(
        window: Dict[str, Any],
        bounds: tuple[int, int, int, int],
        tolerance: int = 400
    ) -> bool:
        """Verify window is within specified bounds (with tolerance)"""
        x_min, y_min, x_max, y_max = bounds
        wx = window["x"]
        wy = window["y"]
        
        return (
            (x_min - tolerance) <= wx <= (x_max + tolerance) and
            (y_min - tolerance) <= wy <= (y_max + tolerance)
        )
    
    @staticmethod
    def run_dual_monitor_test(
        bg_url: str = "file:///home/toxic/glass_test.html",
        fg_url: str = "about:support"
    ) -> TestResult:
        """Execute dual-monitor positioning test"""
        TestOrchestrator.pre_test_stability_check()
        start = time.time()
        artifacts: List[Path] = []
        
        try:
            # Detect monitors
            monitors = MonitorDetector.parse_xrandr()
            if not monitors:
                return TestResult(
                    test_name="dual_monitor",
                    success=False,
                    duration_ms=int((time.time() - start) * 1000),
                    stdout="",
                    stderr="No monitors detected",
                    artifacts=[]
                )
            
            target_mon = sorted(monitors, key=lambda m: m.offset_x)[0]
            
            # Clean slate
            FirefoxLauncher.kill_all()
            time.sleep(0.5)
            
            # Launch background window
            FirefoxLauncher.launch(bg_url, use_x11=True)
            bg_win = TestOrchestrator.wait_for_window("Verification", max_attempts=30)
            if not bg_win:
                raise RuntimeError("Background window timeout")
            
            # Position background (fullscreen-like)
            wx = target_mon.offset_x * 2
            wy = target_mon.offset_y * 2
            ww = target_mon.width * 2
            wh = target_mon.height * 2
            
            WindowManager.set_state(bg_win["wid"], "remove", "maximized_vert,maximized_horz,fullscreen")
            WindowManager.set_geometry(bg_win["wid"], wx, wy, ww, wh, 1.0)
            
            # Launch foreground window
            FirefoxLauncher.launch(fg_url, use_x11=True)
            fg_win = TestOrchestrator.wait_for_window("Troubleshooting", max_attempts=30)
            if not fg_win:
                raise RuntimeError("Foreground window timeout")
            
            # Position foreground (centered on monitor 0)
            WindowManager.set_state(fg_win["wid"], "remove", "maximized_vert,maximized_horz,fullscreen")
            WindowManager.set_geometry(fg_win["wid"], wx, wy, 800, 600, 1.0)
            time.sleep(0.2)
            
            fg_w2x = 1000 * 2
            fg_h2x = 600 * 2
            fg_x = wx + (ww - fg_w2x) // 2
            fg_y = wy + (wh - fg_h2x) // 2
            WindowManager.set_geometry(fg_win["wid"], fg_x, fg_y, fg_w2x, fg_h2x, 1.0)
            
            # Verify positions
            time.sleep(0.3)
            bg_win = WindowManager.find_window(bg_win["title"])
            fg_win = WindowManager.find_window(fg_win["title"])
            
            bounds = (wx, wy, wx + ww, wy + wh)
            
            if not TestOrchestrator.verify_window_in_bounds(bg_win, bounds, 400):
                raise RuntimeError(f"Background window out of bounds: ({bg_win['x']},{bg_win['y']})")
            
            if not TestOrchestrator.verify_window_in_bounds(fg_win, bounds, 400):
                raise RuntimeError(f"Foreground window out of bounds: ({fg_win['x']},{fg_win['y']})")
            
            # Capture evidence
            output = Path("/tmp/firefox_verified.png")
            CaptureManager.capture_monitor(target_mon, output)
            if output.exists():
                artifacts.append(output)
            
            return TestResult(
                test_name="dual_monitor",
                success=True,
                duration_ms=int((time.time() - start) * 1000),
                stdout=f"✓ BG: ({bg_win['x']},{bg_win['y']})\n✓ FG: ({fg_win['x']},{fg_win['y']})",
                stderr="",
                artifacts=artifacts
            )
            
        except Exception as e:
            return TestResult(
                test_name="dual_monitor",
                success=False,
                duration_ms=int((time.time() - start) * 1000),
                stdout="",
                stderr=str(e),
                artifacts=artifacts
            )
    
    @staticmethod
    def run_playwright_e2e(test_file: Optional[Path] = None) -> TestResult:
        """Execute Playwright E2E tests"""
        TestOrchestrator.pre_test_stability_check()
        start = time.time()
        
        try:
            cmd = ["npx", "playwright", "test"]
            if test_file:
                cmd.append(str(test_file))
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=Path(__file__).parent.parent
            )
            
            return TestResult(
                test_name="playwright_e2e",
                success=result.returncode == 0,
                duration_ms=int((time.time() - start) * 1000),
                stdout=result.stdout,
                stderr=result.stderr,
                artifacts=[]
            )
        except Exception as e:
            return TestResult(
                test_name="playwright_e2e",
                success=False,
                duration_ms=int((time.time() - start) * 1000),
                stdout="",
                stderr=str(e),
                artifacts=[]
            )


class BruteforceRunner:
    """Systematic theme variant testing"""
    
    VARIANTS: Final[List[str]] = ["", "adaptive", "darker", "nord"]
    
    @staticmethod
    def run_variant_sweep(profile: FirefoxProfile, variants: Optional[List[str]] = None) -> List[TestResult]:
        """Test all CSS variants with systematic pref combinations"""
        TestOrchestrator.pre_test_stability_check(profile)
        
        if variants is None:
            variants = BruteforceRunner.VARIANTS
        
        results: List[TestResult] = []
        
        for variant in variants:
            start = time.time()
            
            try:
                # Apply variant
                CSSManager.set_variant(profile, variant)
                
                # Apply test prefs
                PrefsManager.apply_prefs(profile, f"bruteforce_{variant}", {
                    "browser.tabs.drawInTitlebar": True,
                    "toolkit.legacyUserProfileCustomizations.stylesheets": True,
                })
                
                # Launch and capture
                FirefoxLauncher.kill_all()
                time.sleep(0.5)
                
                FirefoxLauncher.launch("about:support", use_x11=True)
                win = TestOrchestrator.wait_for_window("Troubleshooting", max_attempts=30)
                
                if not win:
                    raise RuntimeError("Window launch timeout")
                
                time.sleep(1.0)  # Allow CSS to settle
                
                # Capture
                output = Path(f"/tmp/variant_{variant or 'default'}.png")
                CaptureManager.capture_window(win["wid"], output)
                
                artifacts = [output] if output.exists() else []
                
                results.append(TestResult(
                    test_name=f"variant_{variant or 'default'}",
                    success=True,
                    duration_ms=int((time.time() - start) * 1000),
                    stdout=f"Variant {variant or 'default'} applied",
                    stderr="",
                    artifacts=artifacts
                ))
                
            except Exception as e:
                results.append(TestResult(
                    test_name=f"variant_{variant or 'default'}",
                    success=False,
                    duration_ms=int((time.time() - start) * 1000),
                    stdout="",
                    stderr=str(e),
                    artifacts=[]
                ))
        
        return results
