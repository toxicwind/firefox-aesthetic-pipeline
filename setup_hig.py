"""Main orchestrator: setup, apply CSS, and launch Firefox."""
import sys
from pathlib import Path

# Add lib to path
sys.path.insert(0, str(Path(__file__).parent / 'lib'))

from firefox_control import FirefoxControl, ThemeManager, THEMES_DIR, CHROME_DIR
from css_utils import CSSBuilder, CSSPatch


def main():
    print('=== Chronos Firefox Theme Orchestrator ===\n')
    
    # 1. Kill any running Firefox
    print('[1] Stopping Firefox...')
    FirefoxControl.kill()
    
    # 2. Setup directories
    print('[2] Setting up directories...')
    ThemeManager.setup_directories()
    
    # 3. Copy WhiteSur base theme
    print('[3] Copying WhiteSur Firefox theme...')
    try:
        ThemeManager.copy_whitesur_base()
        print('   ✓ WhiteSur files copied to', THEMES_DIR)
    except Exception as e:
        print(f'   ✗ Error copying theme: {e}')
        return 1
    
    # 4. Create chrome symlink
    print('[4] Creating chrome symlink...')
    ThemeManager.create_chrome_symlink(THEMES_DIR)
    print(f'   ✓ {CHROME_DIR} -> {THEMES_DIR}')
    
    # 5. Compile and write HIG CSS
    print('[5] Compiling HIG CSS patches...')
    patches = CSSBuilder.all_foundation_patches()
    css_content = CSSBuilder.compile_to_string(patches)
    css_path = ThemeManager.write_userchromecss(css_content)
    print(f'   ✓ Wrote {len(patches)} patches to {css_path}')
    
    # 6. Clear Firefox cache
    print('[6] Clearing Firefox cache...')
    FirefoxControl.clear_cache()
    print('   ✓ Cache cleared')
    
    # 7. Start Firefox
    print('[7] Starting Firefox with Marionette...')
    FirefoxControl.start(marionette=True, wayland=True)
    
    # 8. Wait for Marionette
    print('[8] Waiting for Marionette (max 30s)...')
    if FirefoxControl.wait_for_marionette():
        print('   ✓ Marionette listening on port 2828')
    else:
        print('   ✗ Marionette did not start')
        return 1
    
    print('\n✅ Setup complete. Firefox running with HIG CSS applied.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
