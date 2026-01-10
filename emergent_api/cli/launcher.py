import sys
from emergent_api import FirefoxLauncher, ProfileManager

def cmd_launch(args):
    """Launch Firefox with stability safety"""
    profile = ProfileManager.find_profile(args.profile)
    url = args.url or "about:newtab"
    
    print(f"🚀 Launching Firefox (Profile: {profile.name if profile else 'default'})...")
    FirefoxLauncher.launch(
        url=url,
        use_x11=args.x11,
        profile=profile,
        moz_log=args.moz_log
    )
    print("✨ Firefox started in a new session.")
