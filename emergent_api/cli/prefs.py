import sys
from emergent_api import ProfileManager, PrefsManager, toggle_prefs

def cmd_prefs(args):
    """Apply preference sets"""
    profile = ProfileManager.find_profile(args.profile)
    if not profile:
        print("ERROR: Profile not found", file=sys.stderr)
        sys.exit(1)
        
    if args.preset:
        toggle_prefs(profile, args.preset)
        print(f"✓ Applied preset: {args.preset}")
    elif args.nvidia:
        PrefsManager.enable_wayland_nvidia(profile)
        print("✓ Applied Wayland/NVIDIA optimizations")

def cmd_reset(args):
    """Reset stability-harming prefs"""
    profile = ProfileManager.find_profile(args.profile)
    if not profile:
        print("ERROR: Profile not found", file=sys.stderr)
        sys.exit(1)
    
    PrefsManager.reset_stability_prefs(profile)
    print("✓ Reset forced graphics prefs (Wayland/NVIDIA stability path)")

def cmd_baseline(args):
    """Set profile as baseline"""
    profile = ProfileManager.find_profile(args.profile)
    if not profile:
        print("ERROR: Profile not found", file=sys.stderr)
        sys.exit(1)
    
    PrefsManager.set_baseline(profile)
