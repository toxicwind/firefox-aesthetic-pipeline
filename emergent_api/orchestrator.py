from __future__ import annotations
import sys
from typing import Optional, Dict, Any
from .models import FirefoxProfile
from .profile_manager import ProfileManager
from .prefs_manager import PrefsManager

def diagnose_firefox(profile: Optional[FirefoxProfile] = None) -> Dict[str, Any]:
    """Run diagnostics on Firefox installation and profile"""
    if profile is None:
        profile = ProfileManager.find_profile()
    
    if not profile:
        return {"status": "error", "message": "No Firefox profile found"}
    
    chrome_dir = ProfileManager.get_chrome_dir(profile)
    user_js = ProfileManager.get_user_js(profile)
    
    return {
        "status": "ok",
        "profile": {
            "path": str(profile.path),
            "name": profile.name,
            "is_default": profile.is_default,
        },
        "chrome_dir": {
            "exists": chrome_dir.exists(),
            "files": len(list(chrome_dir.rglob("*"))) if chrome_dir.exists() else 0,
        },
        "user_js": {
            "exists": user_js.exists(),
            "size_bytes": user_js.stat().st_size if user_js.exists() else 0,
        }
    }

def toggle_prefs(profile: FirefoxProfile, preset: str) -> None:
    """Toggle between preset configurations"""
    presets = {
        "performance": {
            "gfx.webrender.all": True,
            "layers.acceleration.force-enabled": True,
            "browser.tabs.animate": False,
        },
        "safe": {
            "gfx.webrender.all": False,
            "layers.acceleration.disabled": True,
            "media.hardware-video-decoding.enabled": False,
        },
        "wayland": {
            "widget.use-xdg-desktop-portal.file-picker": 1,
            "gfx.webrender.all": True,
        },
        "wayland-nvidia": {
            "widget.use-xdg-desktop-portal.file-picker": 1,
            # Force WebRender usually causes issues on older 146
            # "gfx.webrender.all": True, 
            "media.ffmpeg.vaapi.enabled": False,  # NVIDIA logic
            "widget.wayland.use-move-to-rect": True,
            "widget.dmabuf.force-enabled": True,
            "gfx.webrender.compositor": True,
            "gfx.webrender.compositor.force-enabled": True,
            "gfx.x11-egl.force-enabled": True,
            "dom.webgpu.enabled": False,  # Fix for ElementAt(0,0) crash
            "nglayout.initialpaint.delay": 0,
            "browser.tabs.remote.autostart": True,
        }
    }
    
    print(f"[DEBUG] toggle_prefs: preset={repr(preset)}", file=sys.stderr)
    
    if preset not in presets:
        raise ValueError(f"Unknown preset: {preset}")
    
    PrefsManager.apply_prefs(profile, f"preset_{preset}", presets[preset])
