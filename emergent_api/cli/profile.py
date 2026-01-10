import sys
from emergent_api import ProfileManager

def cmd_profile(args):
    """List profiles or show specific profile detail"""
    if args.list:
        profiles = ProfileManager.get_all_profiles()
        for p in profiles:
            print(f"{'*' if p.is_default else ' '} {p.name} -> {p.path}")
    else:
        profile = ProfileManager.find_profile(args.profile)
        if profile:
            print(f"Name: {profile.name}")
            print(f"Path: {profile.path}")
            print(f"Default: {profile.is_default}")
        else:
            print("ERROR: Profile not found", file=sys.stderr)
            sys.exit(1)
