#!/usr/bin/env python3
"""
CHRONOS-FORGE: Async Integration & Testing
===========================================
Quick-start script to test and integrate async modules.
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))


async def test_async_firefox_launcher():
    """Test async Firefox launcher."""
    print('\n' + '='*80)
    print('TEST 1: Async Firefox Launcher')
    print('='*80)
    
    from src.backend.core.firefox_launcher_async import (
        kill_all_firefox, launch_firefox, wait_for_firefox_ready
    )
    
    # Kill existing Firefox
    await kill_all_firefox()
    
    # Launch new Firefox with Marionette
    proc = await launch_firefox(
        url='about:blank',
        use_x11=False,
        marionette=True
    )
    
    print(f'✓ Firefox launched (PID: {proc.pid})')
    
    # Wait for Marionette
    ready = await wait_for_firefox_ready(timeout=30)
    
    if ready:
        print('✓ Marionette ready')
        return True
    else:
        print('✗ Marionette not ready')
        return False


async def test_async_window_manager():
    """Test async window manager."""
    print('\n' + '='*80)
    print('TEST 2: Async Window Manager')
    print('='*80)
    
    from src.backend.core.window_manager_async import (
        get_monitors, get_windows, find_window
    )
    
    # Get monitors
    monitors = await get_monitors()
    print(f'✓ Found {len(monitors)} monitors:')
    for m in monitors:
        print(f'  - {m.name}: {m.width}x{m.height} at ({m.x}, {m.y}) {"[PRIMARY]" if m.primary else ""}')
    
    # Get windows
    windows = await get_windows()
    print(f'✓ Found {len(windows)} windows')
    
    # Find Firefox window
    ff_window = await find_window('Firefox')
    if ff_window:
        print(f'✓ Firefox window found:')
        print(f'  - WID: {ff_window.wid}')
        print(f'  - Position: ({ff_window.x}, {ff_window.y})')
        print(f'  - Size: {ff_window.width}x{ff_window.height}')
        return True
    else:
        print('✗ Firefox window not found')
        return False


async def test_async_mutation_loop():
    """Test async mutation loop (dry run)."""
    print('\n' + '='*80)
    print('TEST 3: Async Mutation Loop (Dry Run)')
    print('='*80)
    
    from src.backend.core.autonomous_mutation_loop_async import (
        ensure_firefox_marionette, check_new_minidumps
    )
    
    # Ensure Firefox is running
    await ensure_firefox_marionette()
    print('✓ Firefox Marionette check complete')
    
    # Check for minidumps
    seen_dumps = set()
    has_new_dumps = await check_new_minidumps(seen_dumps)
    
    if has_new_dumps:
        print('⚠ WARNING: New minidumps detected (Firefox may have crashed)')
        return False
    else:
        print('✓ No crashes detected')
        return True


async def test_all():
    """Run all async tests."""
    print('\n' + '█'*80)
    print('█' + ' '*78 + '█')
    print('█' + '  CHRONOS-FORGE ASYNC INTEGRATION TEST SUITE'.center(78) + '█')
    print('█' + ' '*78 + '█')
    print('█'*80)
    
    results = {}
    
    try:
        # Test 1: Firefox Launcher
        results['firefox_launcher'] = await test_async_firefox_launcher()
        
        # Wait a bit for Firefox to fully start
        await asyncio.sleep(3)
        
        # Test 2: Window Manager
        results['window_manager'] = await test_async_window_manager()
        
        # Test 3: Mutation Loop
        results['mutation_loop'] = await test_async_mutation_loop()
        
    except Exception as e:
        print(f'\n✗ ERROR: {e}')
        import traceback
        traceback.print_exc()
        return False
    
    # Summary
    print('\n' + '='*80)
    print('TEST SUMMARY')
    print('='*80)
    
    for test_name, passed in results.items():
        status = '✓ PASS' if passed else '✗ FAIL'
        print(f'{status} - {test_name}')
    
    all_passed = all(results.values())
    
    print('='*80)
    if all_passed:
        print('✓ ALL TESTS PASSED - Async modules ready for integration')
    else:
        print('✗ SOME TESTS FAILED - Review output above')
    print('='*80)
    
    return all_passed


async def migrate_to_async():
    """Migrate sync modules to async versions."""
    print('\n' + '='*80)
    print('ASYNC MIGRATION: Activating async modules')
    print('='*80)
    
    from shutil import copy2
    
    migrations = [
        ('autonomous_mutation_loop', 'autonomous_mutation_loop'),
        ('window_manager', 'window_manager'),
        ('firefox_launcher', 'firefox_launcher'),
    ]
    
    base_path = Path('src/backend/core')
    
    for old_name, new_name in migrations:
        old_file = base_path / f'{old_name}.py'
        new_file = base_path / f'{new_name}_async.py'
        backup_file = base_path / f'{old_name}.py.sync_backup'
        
        if old_file.exists() and new_file.exists():
            # Create backup
            copy2(old_file, backup_file)
            print(f'✓ Backed up: {old_file.name} → {backup_file.name}')
            
            # Replace with async version
            copy2(new_file, old_file)
            print(f'✓ Activated: {new_file.name} → {old_file.name}')
        else:
            print(f'✗ Skipped: {old_file.name} (files missing)')
    
    print('='*80)
    print('✓ MIGRATION COMPLETE')
    print('='*80)


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='CHRONOS-FORGE Async Integration & Testing'
    )
    parser.add_argument('--test', action='store_true', help='Run async test suite')
    parser.add_argument('--migrate', action='store_true', help='Migrate to async modules')
    parser.add_argument('--quick-test', action='store_true', help='Quick test (launcher only)')
    
    args = parser.parse_args()
    
    if args.test:
        success = asyncio.run(test_all())
        sys.exit(0 if success else 1)
    
    elif args.migrate:
        asyncio.run(migrate_to_async())
    
    elif args.quick_test:
        asyncio.run(test_async_firefox_launcher())
    
    else:
        parser.print_help()
        print('\nExamples:')
        print('  python3 async_integration.py --test        # Run full test suite')
        print('  python3 async_integration.py --quick-test  # Quick launcher test')
        print('  python3 async_integration.py --migrate     # Migrate to async')


if __name__ == '__main__':
    main()
