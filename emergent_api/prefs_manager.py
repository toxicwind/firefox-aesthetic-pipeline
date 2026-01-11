from __future__ import annotations
import shutil
import subprocess
import os
from pathlib import Path
from typing import Dict, Any, Final, Optional
from .models import FirefoxProfile
from .profile_manager import ProfileManager

class PrefsManager:
    """user.js preferences manipulation"""
    
    BRUTEFORCE_START: Final[str] = "// === bruteforce-start ==="
    BRUTEFORCE_END: Final[str] = "// === bruteforce-end ==="

    @staticmethod
    def apply_prefs(profile: FirefoxProfile, label: str, prefs: Dict[str, Any]) -> None:
        """Apply preference block with label, backing up first"""
        ProfileManager.backup_user_js(profile)
        user_js = ProfileManager.get_user_js(profile)
        
        # Read existing to avoid duplicates if possible, or just append
        # For simplicity and reliability, we append with a label
        with open(user_js, "a") as f:
            f.write(f"\n// --- BEGIN {label} ---\n")
            for key, val in prefs.items():
                if isinstance(val, bool):
                    val_str = "true" if val else "false"
                elif isinstance(val, str):
                    val_str = f'"{val}"'
                else:
                    val_str = str(val)
                f.write(f'user_pref("{key}", {val_str});\n')
            f.write(f"// --- END {label} ---\n")

    @staticmethod
    def enable_marionette(profile: FirefoxProfile) -> None:
        """Enable Marionette for automation"""
        PrefsManager.apply_prefs(profile, "marionette", {
            "marionette.enabled": True,
            "remote.enabled": True,
        })

    @staticmethod
    def disable_vaapi_hwaccel(profile: FirefoxProfile) -> None:
        """Disable hardware acceleration (troubleshooting)"""
        PrefsManager.apply_prefs(profile, "hardware_accel_disabled", {
            "layers.acceleration.disabled": True,
            "gfx.webrender.all": False,
            "media.hardware-video-decoding.enabled": False,
        })

    @staticmethod
    def enable_wayland_nvidia(profile: FirefoxProfile) -> None:
        """Enable Wayland with NVIDIA optimizations and fix common crashes"""
        PrefsManager.apply_prefs(profile, "wayland_nvidia_hardened", {
            "widget.use-xdg-desktop-portal.file-picker": 1,
            # Force WebRender usually causes issues on older 146, so we follow user reset advice
            # "gfx.webrender.all": True, 
            "media.ffmpeg.vaapi.enabled": False,  # NVIDIA logic
            "widget.wayland.use-move-to-rect": True,
            "widget.dmabuf.force-enabled": True,
            "gfx.webrender.compositor": True,
            "gfx.webrender.compositor.force-enabled": True,
            "gfx.x11-egl.force-enabled": True,
            "dom.webgpu.enabled": False,  # Fix for ElementAt(0,0) crash on NVIDIA
            "nglayout.initialpaint.delay": 0,
            "browser.tabs.remote.autostart": True,
        })

    @staticmethod
    def reset_stability_prefs(profile: FirefoxProfile) -> None:
        """
        Reset forced graphics prefs that cause crashes on Firefox 146.0 Wayland/NVIDIA.
        Targets 'ElementAt(0,0)' crash by removing self-inflicted blocklist bypasses.
        """
        user_js = ProfileManager.get_user_js(profile)
        if not user_js.exists():
            return

        ProfileManager.backup_user_js(profile)
        content = user_js.read_text()
        lines = content.split("\n")
        
        # Prefs from Cluster A report to remove/reset to defaults
        targets = [
            "gfx.webrender.all",
            "layers.acceleration.force-enabled",
            "layers.acceleration.disabled",
            "gfx.webrender.compositor",
            "gfx.webrender.compositor.force-enabled",
            "gfx.x11-egl.force-enabled",
            "openglCompositing.status", # If it was somehow forced in user_pref
            "dom.webgpu.enabled"         # Still useful to reset/ensure sane
        ]
        
        cleaned = [
            line for line in lines 
            if not any(f'user_pref("{t}"' in line for t in targets)
        ]
        
        user_js.write_text("\n".join(cleaned))

    @staticmethod
    def auto_detect_gpu() -> str:
        """Detect primary GPU vendor using lspci"""
        try:
            output = subprocess.getoutput("lspci -nn")
            if "nvidia" in output.lower():
                return "nvidia"
            elif "amd" in output.lower() or "ati" in output.lower():
                return "amd"
            elif "intel" in output.lower():
                return "intel"
        except Exception:
            pass
        return "unknown"

    @staticmethod
    def is_wayland() -> bool:
        """Check if running under Wayland"""
        return os.environ.get("WAYLAND_DISPLAY") is not None

    @staticmethod
    def apply_smart_stability(profile: FirefoxProfile) -> str:
        """Intelligently apply stability presets based on hardware/environment"""
        gpu = PrefsManager.auto_detect_gpu()
        wayland = PrefsManager.is_wayland()
        
        prefs = {
            "widget.wayland.fractional-scale.enabled": True, # Optimized for 146+
            "nglayout.initialpaint.delay": 5, # Slight delay for stability
        }

        if gpu == "nvidia":
            if wayland:
                prefs.update({
                    "widget.dmabuf.force-enabled": True,
                    "gfx.x11-egl.force-enabled": True,
                    "media.ffmpeg.vaapi.enabled": False,
                    "dom.webgpu.enabled": False,
                    "gfx.webrender.compositor": True,
                })
                label = "nvidia_wayland_smart"
            else:
                prefs.update({
                    "layers.acceleration.force-enabled": True,
                    "gfx.webrender.all": True,
                })
                label = "nvidia_x11_smart"
        elif gpu == "amd":
            prefs.update({
                "media.ffmpeg.vaapi.enabled": True,
                "gfx.webrender.all": True,
                "widget.dmabuf.force-enabled": True if wayland else False,
            })
            label = "amd_smart"
        else:
            prefs.update({
                "gfx.webrender.all": True,
            })
            label = "generic_smart"

        PrefsManager.apply_prefs(profile, label, prefs)
        return f"Applied {label} presets for {gpu.upper()} on {'Wayland' if wayland else 'X11'}"

    @staticmethod
    def set_baseline(profile: FirefoxProfile) -> None:
        """Capture current user.js as the canonical baseline for this pipeline"""
        user_js = ProfileManager.get_user_js(profile)
        if not user_js.exists():
            return

        content = user_js.read_text()
        # Update header
        if "/** CHRONOS-BROWSER" in content:
            import datetime
            ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            content = content.replace("[UNBASELINED-FIREFOX-RECON]", f"[BASELINED: {ts}]")
            user_js.write_text(content)

        # Store in project-local baselines dir
        baseline_dir = Path(__file__).parent / "data" / "baselines"
        baseline_dir.mkdir(parents=True, exist_ok=True)
        
        baseline_path = baseline_dir / f"{profile.name}_baseline.js"
        shutil.copy2(user_js, baseline_path)
        print(f"✅ Baselined user.js for '{profile.name}' to {baseline_path}")

        # Baseline userChrome.css
        chrome_dir = ProfileManager.get_chrome_dir(profile)
        user_chrome = chrome_dir / "userChrome.css"
        if user_chrome.exists():
            baseline_css = baseline_dir / f"{profile.name}_userChrome_baseline.css"
            shutil.copy2(user_chrome, baseline_css)
            print(f"✅ Baselined userChrome.css for '{profile.name}' to {baseline_css}")
