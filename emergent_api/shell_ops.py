"""Shell Script Operations - Exhumed and Hardened
Consolidates all bash scripts into type-safe Python operations.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Final, List, Optional, Dict, Any
import json


@dataclass(frozen=True)
class FirefoxProfile:
    """Immutable Firefox profile metadata"""
    path: Path
    name: str
    is_default: bool


@dataclass(frozen=True)
class ExecutionResult:
    """Type-safe command execution result"""
    success: bool
    stdout: str
    stderr: str
    exit_code: int
    duration_ms: int


class ProfileManager:
    """Firefox profile discovery and manipulation"""

    @staticmethod
    def get_all_profiles() -> List[FirefoxProfile]:
        """Locate all Firefox profiles using profiles.ini if possible"""
        mozilla_dir = Path.home() / ".mozilla" / "firefox"
        if not mozilla_dir.exists():
            return []

        profiles = []
        profiles_ini = mozilla_dir / "profiles.ini"

        # Fallback to simple directory listing if profiles.ini is missing
        if not profiles_ini.exists():
            for p in mozilla_dir.iterdir():
                if p.is_dir() and (p.name.endswith(".default-release") or p.name.endswith(".default")):
                    profiles.append(FirefoxProfile(p, p.name, "default-release" in p.name))
            return profiles

        # Robust parsing of profiles.ini (Exhumed)
        import configparser
        config = configparser.ConfigParser()
        config.read(profiles_ini)

        for section in config.sections():
            if section.startswith("Profile"):
                name = config.get(section, "Name", fallback=section)
                is_relative = config.getboolean(section, "IsRelative", fallback=True)
                path = config.get(section, "Path", fallback="")

                full_path = mozilla_dir / path if is_relative else Path(path)
                if full_path.exists():
                    is_default = config.getboolean(section, "Default", fallback=False)
                    profiles.append(FirefoxProfile(full_path, name, is_default))

        return sorted(profiles, key=lambda x: x.is_default, reverse=True)

    @staticmethod
    def find_profile(profile_name: Optional[str] = None) -> Optional[FirefoxProfile]:
        """Locate Firefox profile by name or use default-release"""
        profiles = ProfileManager.get_all_profiles()
        if not profiles:
            return None

        if profile_name:
            for p in profiles:
                if profile_name.lower() in p.name.lower():
                    return p

        # Return default or first available
        return profiles[0]

    @staticmethod
    def get_chrome_dir(profile: FirefoxProfile) -> Path:
        """Return chrome/ subdirectory, handling symlinks if present"""
        chrome_dir = profile.path / "chrome"

        # Handle existing symlink or file
        if chrome_dir.exists() or chrome_dir.is_symlink():
            return chrome_dir.resolve() if chrome_dir.is_symlink() else chrome_dir

        # Create if doesn't exist
        chrome_dir.mkdir(parents=True, exist_ok=True)
        return chrome_dir

    @staticmethod
    def get_user_js(profile: FirefoxProfile) -> Path:
        """Return user.js path"""
        return profile.path / "user.js"

    @staticmethod
    def backup_user_js(profile: FirefoxProfile) -> Path:
        """Create timestamped backup of user.js"""
        import time
        user_js = ProfileManager.get_user_js(profile)
        if not user_js.exists():
            return user_js
        backup = profile.path / f"user.js.backup.{int(time.time())}"
        shutil.copy2(user_js, backup)
        return backup


class FirefoxLauncher:
    """Firefox process management"""

    @staticmethod
    def kill_all() -> int:
        """Kill all firefox processes, return count killed"""
        try:
            result = subprocess.run(["pkill", "-9", "firefox"], capture_output=True)
            # pkill returns 0 if processes were killed, 1 if none found
            return 0 if result.returncode in (0, 1) else result.returncode
        except Exception:
            return -1

    @staticmethod
    def launch(url: str, use_x11: bool = False, profile: Optional[FirefoxProfile] = None) -> subprocess.Popen:
        """Launch Firefox with specified URL and display backend"""
        cmd = ["firefox"]

        if profile:
            cmd.extend(["-P", profile.name])

        if use_x11:
            env = os.environ.copy()
            env.pop("WAYLAND_DISPLAY", None)
        else:
            env = os.environ.copy()

        cmd.append(url)

        return subprocess.Popen(
            cmd,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True
        )

    @staticmethod
    def launch_safe(url: str = "about:support") -> subprocess.Popen:
        """Launch in safe mode (X11 fallback)"""
        return FirefoxLauncher.launch(url, use_x11=True)


class PrefsManager:
    """user.js preferences manipulation"""

    BRUTEFORCE_START: Final[str] = "// === bruteforce-start ==="
    BRUTEFORCE_END: Final[str] = "// === bruteforce-end ==="

    @staticmethod
    def apply_prefs(profile: FirefoxProfile, label: str, prefs: Dict[str, Any]) -> Path:
        """Apply preference block with label, backing up first"""
        user_js = ProfileManager.get_user_js(profile)
        backup = ProfileManager.backup_user_js(profile)

        # Read existing content
        if user_js.exists():
            content = user_js.read_text()
        else:
            content = "// Firefox user preferences\n"

        # Remove old bruteforce blocks
        lines = content.split("\n")
        cleaned = []
        skip = False
        for line in lines:
            if PrefsManager.BRUTEFORCE_START in line:
                skip = True
            elif PrefsManager.BRUTEFORCE_END in line:
                skip = False
                continue
            elif not skip:
                cleaned.append(line)

        # Append new block
        cleaned.append(f"\n{PrefsManager.BRUTEFORCE_START}")
        cleaned.append(f"// Label: {label}")
        for key, value in prefs.items():
            if isinstance(value, bool):
                val_str = "true" if value else "false"
            elif isinstance(value, (int, float)):
                val_str = str(value)
            else:
                val_str = f'"{value}"'
            cleaned.append(f'user_pref("{key}", {val_str});')
        cleaned.append(PrefsManager.BRUTEFORCE_END)

        user_js.write_text("\n".join(cleaned))
        return backup

    @staticmethod
    def enable_marionette(profile: FirefoxProfile) -> None:
        """Enable Marionette for automation"""
        PrefsManager.apply_prefs(profile, "marionette", {
            "marionette.enabled": True,
            "marionette.port": 2828
        })

    @staticmethod
    def disable_vaapi_hwaccel(profile: FirefoxProfile) -> None:
        """Disable hardware acceleration (troubleshooting)"""
        PrefsManager.apply_prefs(profile, "disable_hwaccel", {
            "media.ffmpeg.vaapi.enabled": False,
            "media.hardware-video-decoding.enabled": False,
            "layers.acceleration.disabled": True,
            "gfx.webrender.all": False
        })

    @staticmethod
    def enable_wayland_nvidia(profile: FirefoxProfile) -> None:
        """Enable Wayland with NVIDIA optimizations and fix common crashes"""
        PrefsManager.apply_prefs(profile, "wayland_nvidia_hardened", {
            "widget.use-xdg-desktop-portal.file-picker": 1,
            "gfx.webrender.all": True,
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


class CSSManager:
    """userChrome.css manipulation"""

    @staticmethod
    def set_variant(profile: FirefoxProfile, variant: str = "") -> None:
        """Set userChrome.css import variant (empty = default)"""
        chrome_dir = ProfileManager.get_chrome_dir(profile)
        user_chrome = chrome_dir / "userChrome.css"

        if variant:
            import_line = f"@import 'userChrome-WhiteSur-{variant}.css';\n"
        else:
            import_line = "@import 'userChrome-WhiteSur.css';\n"

        if user_chrome.exists():
            content = user_chrome.read_text()
            lines = content.split("\n")
            if lines and lines[0].startswith("@import"):
                lines[0] = import_line.rstrip()
            else:
                lines.insert(0, import_line.rstrip())
            user_chrome.write_text("\n".join(lines))
        else:
            user_chrome.write_text(import_line)

    @staticmethod
    def apply_whitesur_clean(profile: FirefoxProfile, theme_variant: str = "WhiteSur") -> None:
        """Apply WhiteSur theme cleanly"""
        chrome_dir = ProfileManager.get_chrome_dir(profile)

        # Backup existing chrome/
        import time
        if chrome_dir.exists():
            backup_dir = profile.path / f"chrome.backup.{int(time.time())}"
            shutil.copytree(chrome_dir, backup_dir)

        # Copy WhiteSur theme files
        vendor_src = Path(__file__).parent.parent / "vendor" / "WhiteSur-firefox-theme" / "src"
        if not vendor_src.exists():
            raise FileNotFoundError(f"WhiteSur theme source not found at {vendor_src}")

        # Copy all theme files
        for src_file in vendor_src.rglob("*"):
            if src_file.is_file():
                rel_path = src_file.relative_to(vendor_src)
                dest_file = chrome_dir / rel_path
                dest_file.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_file, dest_file)

        # Set variant
        CSSManager.set_variant(profile, theme_variant if theme_variant != "WhiteSur" else "")

    @staticmethod
    def revert_theme(profile: FirefoxProfile) -> bool:
        """Revert to most recent backup"""
        backups = sorted(profile.path.glob("chrome.backup.*"))
        if not backups:
            return False

        latest = backups[-1]
        chrome_dir = ProfileManager.get_chrome_dir(profile)

        # Remove current
        if chrome_dir.exists():
            shutil.rmtree(chrome_dir)

        # Restore backup
        shutil.copytree(latest, chrome_dir)
        return True


class DeployManager:
    """Remote deployment operations"""

    @staticmethod
    def rsync_deploy(profile: FirefoxProfile, remote_host: str, remote_path: str) -> ExecutionResult:
        """Delta-sync chrome/ and user.js to remote via rsync"""
        import time
        start = time.time()

        # SSH control master for connection reuse
        control_path = "/tmp/ssh-firefox-deploy-%r@%h:%p"

        # Ensure control master
        subprocess.run([
            "ssh", "-o", "ControlMaster=auto",
            "-o", f"ControlPath={control_path}",
            "-o", "ControlPersist=10m",
            "-N", "-f", remote_host
        ], capture_output=True)

        # Rsync with delta algorithm
        result = subprocess.run([
            "rsync", "-avz", "--delete",
            "--include=chrome/",
            "--include=chrome/**.css",
            "--include=user.js",
            "--exclude=*",
            "-e", f"ssh -o ControlPath={control_path}",
            f"{profile.path}/",
            f"{remote_host}:{remote_path}/"
        ], capture_output=True, text=True)

        duration_ms = int((time.time() - start) * 1000)

        return ExecutionResult(
            success=result.returncode == 0,
            stdout=result.stdout,
            stderr=result.stderr,
            exit_code=result.returncode,
            duration_ms=duration_ms
        )


class AddonManager:
    """Firefox addon installation"""

    @staticmethod
    def install_addon(profile: FirefoxProfile, addon_id: str, xpi_url: str) -> bool:
        """Download and install addon from XPI URL"""
        import tempfile
        import urllib.request

        with tempfile.NamedTemporaryFile(suffix=".xpi", delete=False) as tmp:
            try:
                urllib.request.urlretrieve(xpi_url, tmp.name)

                # Firefox addon installation requires running instance
                # For now, just copy to extensions directory
                extensions_dir = profile.path / "extensions"
                extensions_dir.mkdir(exist_ok=True)

                dest = extensions_dir / f"{addon_id}.xpi"
                shutil.copy2(tmp.name, dest)
                return True
            except Exception:
                return False
            finally:
                Path(tmp.name).unlink(missing_ok=True)


# High-level orchestration functions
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
            "gfx.webrender.all": True,
            "media.ffmpeg.vaapi.enabled": False,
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

    import sys
    print(f"[DEBUG] toggle_prefs: preset={repr(preset)}", file=sys.stderr)
    print(f"[DEBUG] Available presets: {list(presets.keys())}", file=sys.stderr)

    if preset not in presets:
        print(f"[DEBUG] FAILED: preset {repr(preset)} not in presets!", file=sys.stderr)
        raise ValueError(f"Unknown preset: {preset}")

    print(f"[DEBUG] Applying preset {repr(preset)} with {len(presets[preset])} preferences", file=sys.stderr)
    PrefsManager.apply_prefs(profile, f"preset_{preset}", presets[preset])
    print(f"[DEBUG] Preset {repr(preset)} applied successfully", file=sys.stderr)
