#!/usr/bin/env python3
"""CLI tool for emergent_api operations
Consolidates all shell scripts into unified Python interface.
"""
import argparse
import json
import sys
from pathlib import Path

# Import from local modules
from emergent_api.shell_ops import (
    ProfileManager, FirefoxLauncher, PrefsManager, CSSManager,
    DeployManager, diagnose_firefox, toggle_prefs
)
from emergent_api.e2e_ops import TestOrchestrator, BruteforceRunner
from emergent_api.forensics_ops import excavate_deleted_functions


def cmd_profile(args):
    """Show profile information"""
    profile = ProfileManager.find_profile(args.profile_name)
    if not profile:
        print("ERROR: Firefox profile not found", file=sys.stderr)
        sys.exit(1)
    
    print(f"Profile: {profile.name}")
    print(f"Path: {profile.path}")
    print(f"Default: {profile.is_default}")


def cmd_diagnose(args):
    """Run diagnostics"""
    result = diagnose_firefox()
    print(json.dumps(result, indent=2))


def cmd_kill(args):
    """Kill all Firefox processes"""
    count = FirefoxLauncher.kill_all()
    if count >= 0:
        print("✓ Firefox processes killed")
    else:
        print("ERROR: Failed to kill processes", file=sys.stderr)
        sys.exit(1)


def cmd_launch(args):
    """Launch Firefox"""
    profile = ProfileManager.find_profile(args.profile_name) if args.profile_name else None
    FirefoxLauncher.launch(args.url, args.x11, profile)
    print(f"✓ Launched Firefox: {args.url}")


def cmd_prefs(args):
    """Apply preferences"""
    profile = ProfileManager.find_profile(args.profile_name)
    if not profile:
        print("ERROR: Firefox profile not found", file=sys.stderr)
        sys.exit(1)
    
    if args.marionette:
        PrefsManager.enable_marionette(profile)
        print("✓ Marionette enabled")
    elif args.disable_hwaccel:
        PrefsManager.disable_vaapi_hwaccel(profile)
        print("✓ Hardware acceleration disabled")
    elif args.wayland_nvidia:
        PrefsManager.enable_wayland_nvidia(profile)
        print("✓ Wayland NVIDIA enabled")
    elif args.preset:
        toggle_prefs(profile, args.preset)
        print(f"✓ Preset '{args.preset}' applied")


def cmd_css(args):
    """CSS theme operations"""
    profile = ProfileManager.find_profile(args.profile_name)
    if not profile:
        print("ERROR: Firefox profile not found", file=sys.stderr)
        sys.exit(1)
    
    if args.variant:
        CSSManager.set_variant(profile, args.variant)
        print(f"✓ CSS variant set: {args.variant or 'default'}")
    elif args.apply_whitesur:
        CSSManager.apply_whitesur_clean(profile, args.apply_whitesur)
        print(f"✓ WhiteSur theme applied: {args.apply_whitesur}")
    elif args.revert:
        if CSSManager.revert_theme(profile):
            print("✓ Theme reverted to backup")
        else:
            print("ERROR: No backup found", file=sys.stderr)
            sys.exit(1)


def cmd_deploy(args):
    """Deploy to remote"""
    profile = ProfileManager.find_profile(args.profile_name)
    if not profile:
        print("ERROR: Firefox profile not found", file=sys.stderr)
        sys.exit(1)
    
    print(f"[DEPLOY] Syncing to {args.remote_host}...")
    result = DeployManager.rsync_deploy(profile, args.remote_host, args.remote_path)
    
    if result.success:
        print(f"✅ Completed in {result.duration_ms}ms")
    else:
        print(f"ERROR: Deploy failed (exit code {result.exit_code})", file=sys.stderr)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        sys.exit(1)


def cmd_test(args):
    """Run tests"""
    if args.type == "dual_monitor":
        print("=== DUAL MONITOR TEST ===")
        result = TestOrchestrator.run_dual_monitor_test(args.bg_url, args.fg_url)
    elif args.type == "bruteforce":
        profile = ProfileManager.find_profile(args.profile_name)
        if not profile:
            print("ERROR: Firefox profile not found", file=sys.stderr)
            sys.exit(1)
        
        print("=== BRUTEFORCE VARIANT SWEEP ===")
        variants = args.variants.split(",") if args.variants else None
        results = BruteforceRunner.run_variant_sweep(profile, variants)
        
        for r in results:
            status = "✓" if r.success else "✗"
            print(f"{status} {r.test_name}: {r.duration_ms}ms")
            if r.artifacts:
                for artifact in r.artifacts:
                    print(f"  → {artifact}")
        
        return
    elif args.type == "playwright":
        print("=== PLAYWRIGHT E2E ===")
        result = TestOrchestrator.run_playwright_e2e()
    else:
        print(f"ERROR: Unknown test type: {args.type}", file=sys.stderr)
        sys.exit(1)
    
    status = "✓" if result.success else "✗"
    print(f"{status} {result.test_name}: {result.duration_ms}ms")
    
    if result.stdout:
        print(result.stdout)
    
    if not result.success:
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        sys.exit(1)
    
    if result.artifacts:
        for artifact in result.artifacts:
            print(f"Evidence: {artifact}")


def cmd_excavate(args):
    """Git forensics"""
    print(f"[EXCAVATE] Scanning {args.repo_path}...")
    results = excavate_deleted_functions(args.repo_path, args.max_commits)
    
    print(f"Found {len(results)} deleted high-value blocks:")
    for r in results:
        print(f"\n{'='*60}")
        print(f"Tool: {r['tool_name']}")
        print(f"SHA: {r['origin_sha'][:8]}")
        print(f"Complexity: {r['complexity']}")
        print(f"Capabilities: {', '.join(r['capabilities'])}")
        print(f"\nSnippet:\n{r['snippet'][:200]}...")


def main():
    parser = argparse.ArgumentParser(
        description="Firefox Aesthetic Pipeline - Unified CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    # Profile
    profile_parser = subparsers.add_parser("profile", help="Show profile info")
    profile_parser.add_argument("--profile-name", help="Profile name")
    profile_parser.set_defaults(func=cmd_profile)
    
    # Diagnose
    diagnose_parser = subparsers.add_parser("diagnose", help="Run diagnostics")
    diagnose_parser.set_defaults(func=cmd_diagnose)
    
    # Kill
    kill_parser = subparsers.add_parser("kill", help="Kill Firefox processes")
    kill_parser.set_defaults(func=cmd_kill)
    
    # Launch
    launch_parser = subparsers.add_parser("launch", help="Launch Firefox")
    launch_parser.add_argument("url", nargs="?", default="about:support")
    launch_parser.add_argument("--x11", action="store_true", help="Force X11")
    launch_parser.add_argument("--profile-name", help="Profile name")
    launch_parser.set_defaults(func=cmd_launch)
    
    # Prefs
    prefs_parser = subparsers.add_parser("prefs", help="Manage preferences")
    prefs_parser.add_argument("--profile-name", help="Profile name")
    prefs_group = prefs_parser.add_mutually_exclusive_group(required=True)
    prefs_group.add_argument("--marionette", action="store_true")
    prefs_group.add_argument("--disable-hwaccel", action="store_true")
    prefs_group.add_argument("--wayland-nvidia", action="store_true")
    prefs_group.add_argument("--preset", choices=["performance", "safe", "wayland"])
    prefs_parser.set_defaults(func=cmd_prefs)
    
    # CSS
    css_parser = subparsers.add_parser("css", help="CSS theme operations")
    css_parser.add_argument("--profile-name", help="Profile name")
    css_group = css_parser.add_mutually_exclusive_group(required=True)
    css_group.add_argument("--variant", nargs="?", const="", help="Set variant")
    css_group.add_argument("--apply-whitesur", metavar="VARIANT", help="Apply WhiteSur")
    css_group.add_argument("--revert", action="store_true", help="Revert to backup")
    css_parser.set_defaults(func=cmd_css)
    
    # Deploy
    deploy_parser = subparsers.add_parser("deploy", help="Deploy to remote")
    deploy_parser.add_argument("remote_host", help="SSH host")
    deploy_parser.add_argument("remote_path", help="Remote profile path")
    deploy_parser.add_argument("--profile-name", help="Profile name")
    deploy_parser.set_defaults(func=cmd_deploy)
    
    # Test
    test_parser = subparsers.add_parser("test", help="Run tests")
    test_parser.add_argument("--type", default="dual_monitor",
                             choices=["dual_monitor", "bruteforce", "playwright"])
    test_parser.add_argument("--bg-url", default="file:///home/toxic/glass_test.html")
    test_parser.add_argument("--fg-url", default="about:support")
    test_parser.add_argument("--variants", help="Comma-separated variants")
    test_parser.add_argument("--profile-name", help="Profile name")
    test_parser.set_defaults(func=cmd_test)
    
    # Excavate
    excavate_parser = subparsers.add_parser("excavate", help="Git forensics")
    excavate_parser.add_argument("repo_path", help="Repository path")
    excavate_parser.add_argument("--max-commits", type=int, default=100)
    excavate_parser.set_defaults(func=cmd_excavate)
    
    # Server
    server_parser = subparsers.add_parser("server", help="Start API server")
    server_parser.add_argument("--host", default="0.0.0.0")
    server_parser.add_argument("--port", type=int, default=8000)
    server_parser.add_argument("--reload", action="store_true")
    
    args = parser.parse_args()
    
    if args.command == "server":
        from emergent_api.server import run_server
        print(f"Starting server on {args.host}:{args.port}")
        print(f"Swagger UI: http://{args.host}:{args.port}/docs")
        run_server(host=args.host, port=args.port, reload=args.reload)
    else:
        args.func(args)


if __name__ == "__main__":
    main()
