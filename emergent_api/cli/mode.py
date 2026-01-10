import sys
from emergent_api import SettingsManager

def cmd_mode(args):
    """Set shell execution mode"""
    if SettingsManager.set_shell_mode(args.mode):
        print(f"✓ AIS_SHELL_MODE set to: {args.mode}")
        print("Note: Terminal restart may be required for full effect.")
    else:
        print("ERROR: Failed to update settings.json", file=sys.stderr)
        sys.exit(1)
