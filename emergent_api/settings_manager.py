from __future__ import annotations
import json
from pathlib import Path
from typing import Final

class SettingsManager:
    """Manages VS Code and shell environment settings"""
    
    SETTINGS_FILE: Final[Path] = Path("/home/toxic/antigravity-white/user-data/User/settings.json")

    @staticmethod
    def set_shell_mode(mode: str) -> bool:
        """Update AIS_SHELL_MODE in settings.json"""
        if not SettingsManager.SETTINGS_FILE.exists():
            return False
            
        try:
            with open(SettingsManager.SETTINGS_FILE, 'r') as f:
                settings = json.load(f)
            
            # Helper to update env in a profile dict
            def update_env(obj):
                if isinstance(obj, dict) and 'env' in obj:
                    obj['env']['AIS_SHELL_MODE'] = mode
                return obj

            found = False
            # Update Integrated Profiles
            if "terminal.integrated.profiles.linux" in settings:
                profiles = settings["terminal.integrated.profiles.linux"]
                for p_name in profiles:
                    update_env(profiles[p_name])
                found = True

            # Update Automation Profile
            if "terminal.integrated.automationProfile.linux" in settings:
                update_env(settings["terminal.integrated.automationProfile.linux"])
                found = True

            # Update Chat Tools Terminal Profile
            if "chat.tools.terminal.terminalProfile.linux" in settings:
                update_env(settings["chat.tools.terminal.terminalProfile.linux"])
                found = True

            if not found:
                import sys
                print(f"[DEBUG] No terminal profiles found in settings.json to update", file=sys.stderr)

            with open(SettingsManager.SETTINGS_FILE, 'w') as f:
                json.dump(settings, f, indent=4)
            return True
        except Exception as e:
            import sys
            print(f"[DEBUG] SettingsManager error: {e}", file=sys.stderr)
            return False
