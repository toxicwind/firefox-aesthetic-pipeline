#!/usr/bin/env python3
"""Universal Shell Script Wrapper - Chronos-Forge Exhumed
All shell scripts consolidated into Python CLI.
Usage: ./fx <command> [args]
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from emergent_api import (
    ProfileManager, FirefoxLauncher, PrefsManager, CSSManager,
    DeployManager, AddonManager, diagnose_firefox, toggle_prefs,
    TestOrchestrator, BruteforceRunner, excavate_deleted_functions
)
import argparse
import json


def cmd_launch(args):
    """Launch Firefox"""
    profile = ProfileManager.find_profile(args.profile)
    if args.safe:
        FirefoxLauncher.launch_safe(args.url)
    elif args.x11:
        FirefoxLauncher.launch(args.url, use_x11=True, profile=profile)
    else:
        FirefoxLauncher.launch(args.url, profile=profile)
    print(f"✓ Launched: {args.url}")


def cmd_kill(args):
    """Kill all Firefox processes"""
    count = FirefoxLauncher.kill_all()
    print(f"✓ Killed Firefox processes (exit code: {count})")


def cmd_profile(args):
    """Show profile info"""
    profile = ProfileManager.find_profile(args.name)
    if not profile:
        print("ERROR: Profile not found", file=sys.stderr)
        sys.exit(1)
    print(json.dumps({
        "name": profile.name,
        "path": str(profile.path),
        "is_default": profile.is_default,
        "chrome_exists": (profile.path / "chrome").exists(),
        "user_js_exists": (profile.path / "user.js").exists()
    }, indent=2))


def cmd_diagnose(args):
    """Run diagnostics"""
    profile = ProfileManager.find_profile(args.profile)
    result = diagnose_firefox(profile)
    print(json.dumps(result, indent=2))


def cmd_prefs(args):
    """Apply preferences"""
    profile = ProfileManager.find_profile(args.profile)
    if not profile:
        print("ERROR: Profile not found", file=sys.stderr)
        sys.exit(1)

    if args.reset_gfx:
        PrefsManager.reset_stability_prefs(profile)
        print("✓ Graphics preferences reset to stability defaults")
    elif hasattr(args, 'auto_fix') and args.auto_fix:
        msg = PrefsManager.apply_smart_stability(profile)
        print(f"✓ {msg}")
    elif hasattr(args, 'fix_crash') and args.fix_crash:
        PrefsManager.enable_wayland_nvidia(profile)
        print("✓ Hardened Wayland/NVIDIA fixes applied (ElementAt fix)")
    elif args.marionette:
        PrefsManager.enable_marionette(profile)
        print("✓ Marionette enabled")
    elif args.disable_hwaccel:
        PrefsManager.disable_vaapi_hwaccel(profile)
        print("✓ Hardware acceleration disabled")
    elif args.wayland_nvidia:
        PrefsManager.enable_wayland_nvidia(profile)
        print("✓ Wayland NVIDIA enabled")
    elif args.baseline:
        PrefsManager.set_baseline(profile)
    elif args.preset:
        toggle_prefs(profile, args.preset)
        print(f"✓ Preset applied: {args.preset}")


def cmd_optimize(args):
    """Auto-optimize for hardware"""
    import os
    # Detect GPU (Simplified)
    gpu = "Unknown"
    lspci_output = os.popen("lspci | grep -i 'vga\\|display'").read()
    print(f"[DEBUG] lspci output: {repr(lspci_output)}", file=sys.stderr)
    if "NVIDIA" in lspci_output:
        gpu = "NVIDIA"
    elif "AMD" in lspci_output:
        gpu = "AMD"

    profile = ProfileManager.find_profile(args.profile)
    if not profile:
        print("ERROR: Profile not found", file=sys.stderr)
        sys.exit(1)

    print(f"[DEBUG] Found profile: {profile.name} at {profile.path}", file=sys.stderr)
    preset = "wayland-nvidia" if gpu == "NVIDIA" else "performance"
    print(f"[DEBUG] Detected GPU: {gpu}", file=sys.stderr)
    print(f"[DEBUG] Selected preset: {preset}", file=sys.stderr)
    print(f"[DEBUG] Calling toggle_prefs with preset={repr(preset)}", file=sys.stderr)
    toggle_prefs(profile, preset)
    print(f"✓ Detected {gpu} GPU. Applied preset: {preset}")


def cmd_css(args):
    """CSS operations"""
    profile = ProfileManager.find_profile(args.profile)
    if not profile:
        print("ERROR: Profile not found", file=sys.stderr)
        sys.exit(1)

    if args.variant:
        CSSManager.set_variant(profile, args.variant)
        print(f"✓ Variant set: {args.variant or 'default'}")
    elif args.apply_whitesur:
        CSSManager.apply_whitesur_clean(profile, args.apply_whitesur)
        print(f"✓ WhiteSur applied: {args.apply_whitesur}")
    elif args.revert:
        if CSSManager.revert_theme(profile):
            print("✓ Theme reverted")
        else:
            print("ERROR: No backup found", file=sys.stderr)
            sys.exit(1)


def cmd_deploy(args):
    """Deploy to remote"""
    profile = ProfileManager.find_profile(args.profile)
    if not profile:
        print("ERROR: Profile not found", file=sys.stderr)
        sys.exit(1)

    print(f"Deploying to {args.remote_host}:{args.remote_path}...")
    result = DeployManager.rsync_deploy(profile, args.remote_host, args.remote_path)
    if result.success:
        print(f"✓ Deployed in {result.duration_ms}ms")
        if result.duration_ms < 10000:
            print("✓ MS-FAST: <10s achieved")
    else:
        print(f"ERROR: {result.stderr}", file=sys.stderr)
        sys.exit(1)


def cmd_test(args):
    """Run tests"""
    profile = ProfileManager.find_profile(args.profile)

    if args.type == "bruteforce":
        variants = args.variants.split(",") if args.variants else None
        runner = BruteforceRunner(profile)
        results = runner.run_bruteforce_suite(variants or ["", "adaptive", "darker"])
        print(f"✓ Bruteforce complete: {len(results)} trials")
        for r in results:
            status = "✓" if r.success else "✗"
            print(f"  {status} {r.test_name}: {r.duration_ms}ms")
    else:
        orchestrator = TestOrchestrator(profile)
        result = orchestrator.run_dual_monitor_test(args.bg_url, args.fg_url)
        if result.success:
            print(f"✓ Test passed: {result.duration_ms}ms")
        else:
            print(f"✗ Test failed:\n{result.stderr}", file=sys.stderr)
            sys.exit(1)


def cmd_excavate(args):
    """Git forensics"""
    results = excavate_deleted_functions(args.repo_path, args.max_commits)
    print(f"✓ Excavated {len(results)} deleted functions")
    for r in results[:10]:  # Show first 10
        print(f"  {r['commit'][:8]} {r['file']} - {r['function_name']}")


def cmd_server(args):
    """Start API server"""
    from emergent_api.server import run_server
    print(f"Starting server on {args.host}:{args.port}")
    print(f"Swagger UI: http://{args.host}:{args.port}/docs")
    run_server(host=args.host, port=args.port, reload=args.reload)


def cmd_dashboard(args):
    """Generate web dashboard"""
    from emergent_api.dashboard_manager import DashboardManager
    state_file = Path("/home/toxic/development/chronos/.chronos/repos/69c40abcae27/state.json")
    output_file = Path(__file__).parent / "dashboard.html"
    result = DashboardManager.generate_dashboard(state_file, output_file)
    print(result)

def cmd_checkpoint(args):
    """Commit current progress to git"""
    from emergent_api.git_manager import GitManager
    state_file = Path("/home/toxic/development/chronos/.chronos/repos/69c40abcae27/state.json")
    print("Staging and committing all changes...")
    result = GitManager.commit_cycle(state_file)
    print(result)

def cmd_bench(args):
    """Run performance benchmark"""
    from emergent_api.benchmark_manager import BenchmarkManager
    print(f"Starting cold benchmark (duration={args.duration}s)...")
    results = BenchmarkManager.run_benchmark(duration=args.duration)
    
    if "error" in results:
        print(f"ERROR: {results['error']}")
    else:
        print("\n--- Benchmark Results ---")
        print(f"Startup Latency: {results['startup_latency_s']}s")
        print(f"Peak CPU: {results['peak_cpu_pct']}%")
        print(f"Peak Memory: {results['peak_mem_mb']} MB")

def cmd_sanitize(args):
    """Sanitize Firefox profile caches"""
    from emergent_api.sanitizer_manager import SanitizerManager
    profile = ProfileManager.find_profile(args.profile)
    if not profile:
        print("ERROR: Profile not found", file=sys.stderr)
        sys.exit(1)
        
    print(f"Sanitizing profile: {profile.name}...")
    size_bytes, cleared = SanitizerManager.sanitize_profile(profile)
    
    if cleared:
        size_mb = round(size_bytes / (1024 * 1024), 2)
        print(f"✓ Freed {size_mb} MB")
        print(f"✓ Targets cleared: {', '.join(cleared)}")
    else:
        print("✓ Profile is already clean.")

def cmd_stats(args):
    """Report Firefox telemetry and hardware usage"""
    from emergent_api.telemetry_manager import TelemetryManager
    report = TelemetryManager.report()
    
    proc = report["proc"]
    gpu = report["gpu"]
    
    print("--- Firefox Telemetry ---")
    if proc["count"] > 0:
        print(f"Processes: {proc['count']}")
        print(f"Total CPU: {proc['cpu']}%")
        print(f"Total RSS: {proc['mem_mb']} MB")
    else:
        print("Status: Inactive (No processes found)")
        
    print(f"\n--- GPU ({gpu['vendor']}) ---")
    print(f"GPU Utilization: {gpu['gpu_util']}")
    if "mem_used" in gpu:
        print(f"VRAM Used: {gpu['mem_used']} ({gpu['mem_util']})")

def cmd_drift(args):
    """Detect drift against baselines"""
    from emergent_api.forensics_manager import ForensicsManager
    profile = ProfileManager.find_profile(args.profile)
    if not profile:
        print("ERROR: Profile not found", file=sys.stderr)
        sys.exit(1)
        
    print(f"Auditing drift for profile: {profile.name}...")
    drift_report = ForensicsManager.audit_drift(profile)
    if not drift_report:
        print("✓ No baselines found. Run --set-baseline first.")
        return
        
    found_any = False
    for filename, diff_lines in drift_report.items():
        if diff_lines:
            found_any = True
            print(f"\n[DRIFT] {filename}:")
            for line in diff_lines[:10]: # Cap output
                print(f"  {line.strip()}")
            if len(diff_lines) > 10:
                print(f"  ... ({len(diff_lines)-10} more lines)")
        else:
            print(f"✓ {filename}: No drift.")
            
    if not found_any:
        print("✓ System is stable and matched to baseline.")

def cmd_ambient(args):
    """Manage background audio"""
    from emergent_api.ambient_manager import AmbientManager
    
    if args.stop:
        AmbientManager.stop()
        print("✓ Ambient audio stopped.")
    elif args.play:
        success = AmbientManager.play(args.play)
        if success:
            print(f"♪ Playing {args.play} flow...")
        else:
            print(f"ERROR: Unknown track '{args.play}'. Available: lofi, synth, noise")

def cmd_restart(args):
    """Restart Firefox with optional audit"""
    from emergent_api.crash_manager import CrashManager
    
    print("Stopping Firefox...")
    CrashManager.kill_all()
    
    if args.audit:
        print("Auditing recent crashes...")
        report = CrashManager.audit_latest()
        if report:
            print(f"⚠ Detected Crash: {report['reason']}")
            print(f"  ID: {report['id']}")
            print(f"  File: {report['path']}")
        else:
            print("✓ No pending crashes found.")
            
    print("Launching Firefox (MOZ_CRASHREPORTER_DISABLE=1)...")
    CrashManager.launch_firefox(headless=args.headless)
    print("✓ Firefox process spawned.")

def main():
    parser = argparse.ArgumentParser(
        prog="fx",
        description="Firefox Aesthetic Pipeline - Unified CLI (Chronos-Forge Exhumed)"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Launch
    launch_p = subparsers.add_parser("launch", help="Launch Firefox")
    launch_p.add_argument("url", nargs="?", default="about:blank")
    launch_p.add_argument("--profile", help="Profile name")
    launch_p.add_argument("--x11", action="store_true", help="Force X11")
    launch_p.add_argument("--safe", action="store_true", help="Safe mode")
    launch_p.set_defaults(func=cmd_launch)

    # Kill
    kill_p = subparsers.add_parser("kill", help="Kill Firefox")
    kill_p.set_defaults(func=cmd_kill)

    # Profile
    profile_p = subparsers.add_parser("profile", help="Profile info")
    profile_p.add_argument("name", nargs="?", help="Profile name")
    profile_p.set_defaults(func=cmd_profile)

    # Diagnose
    diag_p = subparsers.add_parser("diagnose", help="Diagnostics")
    diag_p.add_argument("--profile", help="Profile name")
    diag_p.set_defaults(func=cmd_diagnose)

    # Prefs
    prefs_p = subparsers.add_parser("prefs", help="Preferences")
    prefs_p.add_argument("--profile", help="Profile name")
    prefs_p.add_argument("--marionette", action="store_true")
    prefs_p.add_argument("--disable-hwaccel", action="store_true")
    prefs_p.add_argument("--wayland-nvidia", action="store_true")
    prefs_p.add_argument("--auto-fix", action="store_true", help="Smart hardware-aware stability fix")
    prefs_p.add_argument("--fix-crash", action="store_true", help="Fix common graphics crashes")
    prefs_p.add_argument("--reset-gfx", action="store_true", help="Reset graphics prefs to stability defaults")
    prefs_p.add_argument("--baseline", action="store_true", help="Set current prefs as baseline")
    prefs_p.add_argument("--preset", choices=["performance", "safe", "wayland", "wayland-nvidia"])
    prefs_p.set_defaults(func=cmd_prefs)

    # Optimize
    optimize_p = subparsers.add_parser("optimize", help="Auto-optimize for hardware")
    optimize_p.add_argument("--profile", help="Profile name")
    optimize_p.set_defaults(func=cmd_optimize)

    # CSS
    css_p = subparsers.add_parser("css", help="CSS operations")
    css_p.add_argument("--profile", help="Profile name")
    css_p.add_argument("--variant", help="Variant: adaptive, darker, nord, zen, glass")
    css_p.add_argument("--apply-whitesur", metavar="VARIANT")
    css_p.add_argument("--revert", action="store_true")
    css_p.set_defaults(func=cmd_css)

    # Deploy
    deploy_p = subparsers.add_parser("deploy", help="Deploy to remote")
    deploy_p.add_argument("remote_host")
    deploy_p.add_argument("remote_path")
    deploy_p.add_argument("--profile", help="Profile name")
    deploy_p.set_defaults(func=cmd_deploy)

    # Test
    test_p = subparsers.add_parser("test", help="Run tests")
    test_p.add_argument("--type", choices=["dual_monitor", "bruteforce"], default="dual_monitor")
    test_p.add_argument("--bg-url", default="file:///tmp/glass_test.html")
    test_p.add_argument("--fg-url", default="about:support")
    test_p.add_argument("--variants", help="Comma-separated variants")
    test_p.add_argument("--profile", help="Profile name")
    test_p.set_defaults(func=cmd_test)

    # Excavate
    exc_p = subparsers.add_parser("excavate", help="Git forensics")
    exc_p.add_argument("repo_path")
    exc_p.add_argument("--max-commits", type=int, default=100)
    exc_p.set_defaults(func=cmd_excavate)

    # Server
    server_p = subparsers.add_parser("server", help="API server")
    server_p.add_argument("--host", default="0.0.0.0")
    server_p.add_argument("--port", type=int, default=8000)
    server_p.add_argument("--reload", action="store_true")
    server_p.set_defaults(func=cmd_server)

    # Restart
    restart_p = subparsers.add_parser("restart", help="Kill and restart Firefox")
    restart_p.add_argument("--audit", action="store_true", help="Audit latest crash report before restart")
    restart_p.add_argument("--headless", action="store_true", help="Run in headless mode")
    restart_p.set_defaults(func=cmd_restart)

    # Ambient
    ambient_p = subparsers.add_parser("ambient", help="Background audio control")
    ambient_p.add_argument("--play", choices=["lofi", "synth", "noise"], help="Start track")
    ambient_p.add_argument("--stop", action="store_true", help="Stop all audio")
    ambient_p.set_defaults(func=cmd_ambient)

    # Drift
    drift_p = subparsers.add_parser("drift", help="Detect theme/prefs drift")
    drift_p.add_argument("--profile", help="Profile name")
    drift_p.set_defaults(func=cmd_drift)

    # Stats
    stats_p = subparsers.add_parser("stats", help="Production telemetry")
    stats_p.set_defaults(func=cmd_stats)

    # Sanitize
    sanitize_p = subparsers.add_parser("sanitize", help="Clean profile caches")
    sanitize_p.add_argument("--profile", help="Profile name")
    sanitize_p.set_defaults(func=cmd_sanitize)

    # Bench
    bench_p = subparsers.add_parser("bench", help="Run startup benchmarks")
    bench_p.add_argument("--duration", type=int, default=5, help="Sampling duration (s)")
    bench_p.set_defaults(func=cmd_bench)

    # Checkpoint
    checkpoint_p = subparsers.add_parser("checkpoint", help="Git commit current cycle")
    checkpoint_p.set_defaults(func=cmd_checkpoint)

    # Dashboard
    dash_p = subparsers.add_parser("dashboard", help="Generate HTML dashboard")
    dash_p.set_defaults(func=cmd_dashboard)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
