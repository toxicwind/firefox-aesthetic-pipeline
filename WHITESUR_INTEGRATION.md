# Firefox Aesthetic Pipeline - WhiteSur Integration Strategy

## WhiteSur Architecture

WhiteSur uses a **modular CSS import structure** with the following conventions:

### File Structure
```
~/.mozilla/firefox/firefox-themes/
├── userChrome.css              ← Main entry point (@import statements only)
├── customChrome.css            ← User customizations (optional, auto-imported)
├── WhiteSur/                   ← Base theme variant
│   ├── theme.css               ← Imports all parts + colors
│   ├── theme-darker.css        ← Dark variant
│   ├── theme-adaptive.css      ← Adaptive variant
│   ├── parts/                  ← Individual CSS modules
│   │   ├── toolbox.css
│   │   ├── buttons.css
│   │   ├── tabsbar.css
│   │   ├── headerbar.css
│   │   └── ... (20+ CSS parts)
│   ├── colors/                 ← Color schemes
│   │   ├── light.css
│   │   ├── dark.css
│   │   └── ... (variants)
│   └── icons/                  ← SVG assets
├── Monterey/                   ← Alternative theme variant
├── common/                     ← Shared CSS (used by all variants)
│   ├── icons/
│   ├── titlebuttons/
│   ├── pages/
│   └── parts/                  ← Common modular parts
```

### Modification Pattern

**WhiteSur's convention for customizations:**

1. **DO NOT edit `userChrome.css`** directly (it changes on updates)
2. **Create `customChrome.css`** in the same directory
3. **All @import statements must be at the top** of any CSS file
4. **customChrome.css is auto-imported** at the end of userChrome.css

```css
/* customChrome.css */
/* Your HIG patches and customizations go here */

/* Example: override spacing */
:root {
  --hig-accent: #007AFF;
  --toolbar-padding: 6px;
}

/* Example: custom tabs styling */
.tabbrowser-tab {
  padding: 4px 12px !important;
  border-radius: 6px !important;
}
```

## Our Integration Strategy

### Goal
Apply HIG-inspired CSS patches to WhiteSur **without modifying its files**, following the customChrome.css pattern.

### File Locations

**Source (Pipeline):**
```
~/development/firefox-aesthetic-pipeline/
├── themes/
│   └── whitesur/               ← Copy of WhiteSur files
│       ├── userChrome.css      ← Base (from WhiteSur)
│       ├── customChrome.css    ← Generated HIG patches (OUR WORK)
│       ├── WhiteSur/
│       └── Monterey/
├── css/
│   ├── hig/                    ← HIG patch source files
│   │   ├── foundation.css      ← Core HIG rules
│   │   ├── colors.css          ← Apple color palette
│   │   ├── spacing.css         ← Apple spacing scale
│   │   └── components.css      ← Component overrides
│   └── build/
│       └── customChrome.css    ← Compiled output (generated)
└── src/python/
    ├── hig_compiler.py         ← Compiles CSS patches
    ├── theme_manager.py        ← Deploys to firefox-themes
    └── ...
```

**Deployed (Firefox Profile):**
```
~/.mozilla/firefox/firefox-themes/
├── userChrome.css             ← Unchanged (from WhiteSur)
├── customChrome.css           ← Our compiled HIG patches
└── ... (rest of WhiteSur)
```

### Workflow

1. **Write HIG CSS patches** → `pipeline/css/hig/*.css`
2. **Compile patches** → `pipeline/css/build/customChrome.css`
3. **Deploy to profile** → Copy to `~/.mozilla/firefox/firefox-themes/customChrome.css`
4. **Firefox loads:**
   - Reads `userChrome.css` (WhiteSur base)
   - `userChrome.css` imports `customChrome.css` (our patches)
   - Our patches override base styles

## Python Implementation Pattern

### `lib/paths.py` - Already defined
```python
PIPELINE_ROOT = Path(__file__).parent.parent
FIREFOX_THEMES = Path.home() / ".mozilla/firefox/firefox-themes"
HIG_CSS_SRC = PIPELINE_ROOT / "css/hig"
HIG_CSS_BUILD = PIPELINE_ROOT / "css/build"
WHITESUR_SRC = PIPELINE_ROOT / "themes/whitesur"
```

### `src/python/hig_compiler.py` - New
```python
"""Compile HIG CSS patches into customChrome.css"""
from lib.paths import HIG_CSS_SRC, HIG_CSS_BUILD, WHITESUR_SRC
from pathlib import Path

def compile_hig_css() -> Path:
    """Read all HIG CSS files and compile into single customChrome.css"""
    # 1. Read all .css files from pipeline/css/hig/
    # 2. Combine in order (foundation → colors → spacing → components)
    # 3. Add header: /* HIG-Derived Customizations for Firefox WhiteSur */
    # 4. Write to pipeline/css/build/customChrome.css
    # 5. Return path
    
def deploy_customchrome() -> bool:
    """Copy compiled customChrome.css to Firefox profile"""
    # Copy from pipeline/css/build/customChrome.css 
    # To ~/.mozilla/firefox/firefox-themes/customChrome.css
    # (This is where WhiteSur's userChrome.css looks for it)
```

### `src/python/theme_manager.py` - Updated
```python
"""Manage WhiteSur theme deployment"""
from lib.paths import WHITESUR_SRC, FIREFOX_THEMES, HIG_CSS_BUILD

class WhiteSurManager:
    @staticmethod
    def setup_whitesur():
        """Copy WhiteSur base files to profile (like install.sh does)"""
        # Copy all files from WHITESUR_SRC to FIREFOX_THEMES
        
    @staticmethod
    def apply_hig_patches():
        """Apply HIG customizations (compile + deploy)"""
        # 1. hig_compiler.compile_hig_css()
        # 2. Copy HIG_CSS_BUILD/customChrome.css to FIREFOX_THEMES/customChrome.css
        
    @staticmethod
    def deploy_all():
        """Full setup: WhiteSur base + HIG patches"""
        # 1. setup_whitesur()
        # 2. apply_hig_patches()
        # 3. Ensure chrome symlink exists
        # 4. Report success
```

## CSS Organization

### `css/hig/foundation.css`
```css
/* Core HIG rules - hierarchy, spacing, colors */
:root {
  --hig-accent: #007AFF;
  --hig-white: #FFFFFF;
  --hig-separator: rgba(0, 0, 0, 0.06);
  --hig-spacing-xs: 4px;
  --hig-spacing-sm: 8px;
  --hig-spacing-md: 12px;
}
```

### `css/hig/components.css`
```css
/* Component-specific overrides (tabs, toolbar, buttons, etc.) */
.tabbrowser-tab { /* tab styling */ }
#navigator-toolbox { /* toolbar styling */ }
.toolbarbutton-1 { /* button styling */ }
```

## Deployment Sequence

1. **Initial Setup** (run once):
   ```
   python3 src/python/theme_manager.py setup
   ```
   - Copy WhiteSur files → `~/.mozilla/firefox/firefox-themes/`
   - Create profile chrome symlink

2. **Apply HIG Patches** (run whenever HIG CSS changes):
   ```
   python3 src/python/theme_manager.py apply-hig
   ```
   - Compile `css/hig/*.css` → `css/build/customChrome.css`
   - Copy to `~/.mozilla/firefox/firefox-themes/customChrome.css`

3. **Full Pipeline** (fresh start):
   ```
   python3 src/python/orchestrator.py --setup --apply-hig --launch
   ```
   - Kill Firefox
   - Setup WhiteSur base
   - Apply HIG patches
   - Start Firefox

## Key Advantages

✅ **Follows WhiteSur convention** - Uses customChrome.css pattern  
✅ **Non-destructive** - Never modifies base WhiteSur files  
✅ **Updateable** - Can re-run install.sh, then re-apply HIG patches  
✅ **Modular** - CSS patches are separate from theme base  
✅ **Clear separation** - Pipeline (source) vs Firefox (deployed)

## Next Steps

1. Create `css/hig/foundation.css` (core rules)
2. Create `css/hig/components.css` (component overrides)
3. Create `src/python/hig_compiler.py` (compile logic)
4. Update `src/python/theme_manager.py` (deployment)
5. Test: compile → deploy → launch → verify visual

---

**Status:** Strategy defined, ready for implementation
