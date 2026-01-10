import sys
from emergent_api import TestOrchestrator, BruteforceRunner, ProfileManager

def cmd_test(args):
    """Run E2E or bruteforce tests"""
    if args.bruteforce:
        profile = ProfileManager.find_profile(args.profile)
        if not profile:
            print("ERROR: Profile not found", file=sys.stderr)
            sys.exit(1)
        BruteforceRunner.run_variant_sweep(profile)
    elif args.dual_monitor:
        TestOrchestrator.run_dual_monitor_test()
    else:
        TestOrchestrator.run_playwright_e2e()
