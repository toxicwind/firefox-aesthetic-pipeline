# Firefox Aesthetic Pipeline - Consolidation & Integration Tasks

**Version:** 2.0 (WEB-INFORMED, CUTTING-EDGE)  
**Date:** January 8, 2026 (Updated)  
**Status:** WhiteSur Integration Complete → Pipeline Consolidation In Progress  
**Target:** Complete modularization with WhiteSur customChrome.css pattern, modern CSS layers, HIG foundation architecture

---

## TASK 0: WhiteSur Integration Finalization (PRE-REQUISITE)

**Status:** ✅ Complete (foundation.css, components.css, paths.py updated)

This task establishes the integration between the firefox-aesthetic-pipeline and WhiteSur's modification pattern using `customChrome.css` as the user customization layer.

### 0.1: WhiteSur Architecture Understanding
**Web Research Insights:**
- [Firefox CSS Community Best Practices](https://github.com/topics/firefox-css) - 136 active projects, modern themes use modular CSS with cascade layers
- [CSS Cascade Layers (MDN)](https://developer.mozilla.org/en-US/docs/Web/CSS/@layer) - Priority: unlayered > utilities > components > defaults, with !important reversal
- [Cascade Layers Guide (CSS-Tricks)](https://css-tricks.com/cascade-layers/) - Explicit layer control eliminates specificity hacks, enables third-party integration without !important

**WhiteSur Convention:**
```bash
~/.mozilla/firefox/firefox-themes/           # WhiteSur installation location
├── userChrome.css                           # Base theme (DO NOT MODIFY)
│   └── @import "customChrome.css"; /**/     # User customizations auto-imported
├── customChrome.css                         # ← OUR HIG PATCHES GO HERE
├── parts/                                   # Modular components (toolbox, tabs, etc.)
└── colors/                                  # Light/dark variants
```

### 0.2: HIG CSS Foundation (✅ Complete)
**Files Created:**
- `css/hig/foundation.css` - CSS custom properties (--hig-accent, --hig-spacing-*, --hig-radius-*)
- `css/hig/components.css` - Component-level overrides (toolbar, tabs, buttons, urlbar)
- `lib/paths.py` - Added CSS_HIG_DIR, FIREFOX_THEMES constants

**Apple HIG Principles Applied:**
- [Human Interface Guidelines (Apple)](https://developer.apple.com/design/human-interface-guidelines/) - Hierarchy, Harmony, Consistency
- [UI Design Dos and Don'ts (Apple)](https://developer.apple.com/design/tips/) - 44pt touch targets, ample contrast, alignment for relationships
- **Color Palette:** #007AFF (accent), grays for hierarchy, 4.5:1 contrast minimum
- **Spacing Scale:** 8px base (2px, 4px, 8px, 12px, 16px, 24px, 32px)
- **Border Radii:** 4px (small), 6px (medium), 8px (large), 12px (extra-large)
- **Typography:** -apple-system, SF Pro fallback, system-ui

### 0.3: Next Steps (IN PROGRESS)
- [ ] Create `lib/hig_compiler.py` - Compile css/hig/*.css → css/build/customChrome.css
- [ ] Create `lib/theme_manager.py` - Deploy customChrome.css to firefox-themes/
- [ ] Create `bin/setup-pipeline` - Main entry point (compile → deploy → launch)
- [ ] End-to-end test: Verify HIG patches apply without breaking WhiteSur updates

---

## Overview & Problem Statement

The `firefox-aesthetic-pipeline` project applies Apple HIG-inspired aesthetics to Firefox using WhiteSur's `customChrome.css` modification pattern. All source files, HIG CSS rules, and build artifacts **must** live in `~/development/firefox-aesthetic-pipeline/`, with **zero hardcoded references** to `~/.mozilla/firefox/` in source code. The Firefox profile and firefox-themes directory are **deployment targets only** (read/write for compiled CSS, not source).

**Key Constraints:**
1. No `.mozilla/firefox/*` paths in any `.py` or `.sh` scripts (use lib/paths.py)
2. WhiteSur's userChrome.css remains unmodified (only customChrome.css is our API)
3. HIG CSS uses modern cascade layers (@layer foundation, components, utilities)
4. All CSS compilation happens in pipeline, deployment to firefox-themes/ is automated

---

## Current Directory Structure (UPDATED: WhiteSur Integration)

```
~/development/firefox-aesthetic-pipeline/
├── bin/                            # Entry points (to be created)
│   └── setup-pipeline              # Main orchestrator (compile → deploy → launch)
├── config/                         # Configuration files
│   └── firefox_prefs.json          # Safe Firefox preferences (userChrome enabled, etc.)
├── css/
│   ├── hig/                        # ✅ HIG source CSS (foundation + components)
│   │   ├── foundation.css          # ✅ CSS custom properties (--hig-*, modern variables)
│   │   └── components.css          # ✅ Component overrides (toolbar, tabs, buttons)
│   └── build/                      # Generated/compiled CSS output
│       └── customChrome.css        # ← COMPILED OUTPUT (deployed to firefox-themes/)
├── lib/                            # ✅ Core Python modules (shared)
│   ├── __init__.py
│   ├── paths.py                    # ✅ PIPELINE_ROOT, FIREFOX_THEMES, CSS_HIG_DIR, etc.
│   ├── firefox_control.py          # FirefoxControl, ThemeManager classes
│   ├── css_utils.py                # CSSPatch, CSSBuilder classes
│   ├── hig_compiler.py             # NEW: Compile css/hig/*.css → customChrome.css
│   └── theme_manager.py            # NEW: Deploy to firefox-themes/, handle WhiteSur updates
├── src/
│   ├── python/                     # Legacy Python scripts (to be refactored)
│   │   ├── hig_synthesizer.py      # HIG CSS generation (chronos-era)
│   │   ├── autonomous_mutation_loop.py
│   │   ├── refine_50_passes.py
│   │   ├── pipeline.py
│   │   ├── driver.py
│   │   ├── watcher.py
│   │   └── ... (other utilities)
│   └── sh/                         # Shell scripts (to be consolidated)
│       ├── setup.sh                # Main entry point (to be updated)
│       ├── apply.sh                # Apply theme to profile
│       ├── launch.sh               # Start Firefox with theme
│       └── clean.sh                # Clean up profile/cache
├── themes/
│   └── whitesur/                   # DEPRECATED: WhiteSur now in firefox-themes/
├── vendor/
│   └── WhiteSur-firefox-theme/     # Upstream WhiteSur repo (git submodule, reference only)
├── CONSOLIDATION_TASKS.md          # This file
├── WHITESUR_INTEGRATION.md         # ✅ WhiteSur architecture strategy doc
├── README.md                       # Usage guide
├── package.json                    # Node.js deps (optional)
├── requirements.txt                # Python deps (selenium, marionette-driver)
└── .env.example                    # Environment vars (HOME, FIREFOX_BIN, etc.)
```

---

## Deployment Target (WhiteSur Convention)

```
~/.mozilla/firefox/
├── qux6m7zg.default-release/       # User's Firefox profile
│   ├── chrome/                     # ✅ Symlink → ~/.mozilla/firefox/firefox-themes/
│   ├── prefs.js                    # Firefox preferences (userChrome.css enabled)
│   ├── cache2/                     # Cache (cleared before runs)
│   └── ... (standard profile files)
└── firefox-themes/                 # ✅ WhiteSur installation location (NOT in pipeline)
    ├── userChrome.css              # WhiteSur base theme (DO NOT MODIFY)
    ├── customChrome.css            # ← OUR HIG PATCHES DEPLOYED HERE
    ├── parts/                      # WhiteSur modular components
    └── colors/                     # WhiteSur color variants
```

---

## 20-Task Consolidation Checklist (WEB-INFORMED, CUTTING-EDGE)

### Phase 1: Path Consolidation & Modern Python Patterns (Tasks 1-5)

- [ ] **Task 1: Modernize `lib/paths.py` with pathlib best practices**
  
  **Web Research Insights:**
  - [PEP 519 – Fspath Protocol](https://peps.python.org/pep-0519/) - Modern path handling: `Path` objects preferred over strings
  - [Real Python pathlib Guide](https://realpython.com/python-pathlib/) - Use `/` operator for path joining, `.exists()`, `.mkdir(parents=True)`
  - [Python 3.13 pathlib Updates](https://docs.python.org/3/library/pathlib.html) - New `Path.walk()`, `Path.full_match()` for glob patterns
  
  **Actions:**
  - Verify `PIPELINE_ROOT`, `FIREFOX_PROFILE`, `FIREFOX_THEMES`, `CSS_HIG_DIR`, `CSS_BUILD_DIR` use `pathlib.Path` (not strings)
  - Add `Path.resolve()` for symlink-safe absolute paths
  - Implement `__all__` export list for clean imports
  - Run: `python3 -c "from lib.paths import *; print(PIPELINE_ROOT, FIREFOX_THEMES)"`
  - Verify: All paths return `PosixPath` objects, not strings
  
  **Modern Pattern:**
  ```python
  from pathlib import Path
  PIPELINE_ROOT = Path(__file__).parent.parent.resolve()  # Symlink-safe
  FIREFOX_THEMES = Path.home() / ".mozilla/firefox/firefox-themes"
  CSS_HIG_DIR = PIPELINE_ROOT / "css" / "hig"
  CSS_BUILD_DIR = PIPELINE_ROOT / "css" / "build"
  CSS_BUILD_DIR.mkdir(parents=True, exist_ok=True)  # Auto-create
  ```

- [ ] **Task 2: Refactor `lib/firefox_control.py` with type hints & async patterns**
  
  **Web Research Insights:**
  - [Python Type Hints Best Practices (2024)](https://realpython.com/python-type-checking/) - Use `TypeAlias`, `Protocol`, `TypedDict` for clarity
  - [Marionette Client Docs](https://firefox-source-docs.mozilla.org/testing/marionette/marionette/) - `Marionette.start_session()`, `execute_script()` patterns
  - [Modern Python Process Management](https://docs.python.org/3/library/subprocess.html) - `subprocess.run(check=True)` preferred over Popen
  
  **Actions:**
  - Add type hints: `FirefoxControl.__init__(self, profile: Path, bin: Path) -> None`
  - Replace all hardcoded `~/.mozilla/firefox/` with `self.profile_path` from `paths.FIREFOX_PROFILE`
  - Use `subprocess.run()` with `check=True` for Firefox process management (not `os.system()`)
  - Add `@dataclass` for `ThemeManager` if it holds config state
  - Verify: `grep -n "\.mozilla" lib/firefox_control.py` (should be 0 matches in string literals)
  
  **Modern Pattern:**
  ```python
  from pathlib import Path
  from typing import Optional, Protocol
  from dataclasses import dataclass
  import subprocess
  
  class FirefoxControl:
      def __init__(self, profile: Path, binary: Path) -> None:
          self.profile_path = profile
          self.binary = binary
      
      def start(self, marionette_port: int = 2828) -> subprocess.Popen:
          return subprocess.Popen([
              str(self.binary),
              "--marionette",
              f"--marionette-port={marionette_port}",
              "--profile", str(self.profile_path)
          ])
  ```

- [ ] **Task 3: Modernize `lib/css_utils.py` with cascade layers support**
  
  **Web Research Insights:**
  - [CSS Cascade Layers (MDN)](https://developer.mozilla.org/en-US/docs/Web/CSS/@layer) - `@layer foundation, components, utilities;` for priority control
  - [Cascade Layers Guide (CSS-Tricks)](https://css-tricks.com/cascade-layers/) - Eliminate specificity hacks, unlayered styles have highest priority
  - [PostCSS Cascade Layers Plugin](https://www.npmjs.com/package/@csstools/postcss-cascade-layers) - Polyfill for older browsers
  
  **Actions:**
  - Update `CSSPatch` class to support `layer` parameter: `CSSPatch(selector, properties, layer="components")`
  - Add `CSSBuilder.compile_with_layers()` method to wrap patches in `@layer` blocks
  - Ensure output format matches WhiteSur's customChrome.css pattern (no conflicts with base theme)
  - Use `CSS_BUILD_DIR` from `paths.py` for all output
  
  **Modern Pattern:**
  ```python
  @dataclass
  class CSSPatch:
      selector: str
      properties: dict[str, str]
      layer: Optional[str] = "components"  # Default to components layer
  
  class CSSBuilder:
      def compile_with_layers(self, patches: list[CSSPatch]) -> str:
          output = "@layer foundation, components, utilities;\n\n"
          for layer in ["foundation", "components", "utilities"]:
              layer_patches = [p for p in patches if p.layer == layer]
              if layer_patches:
                  output += f"@layer {layer} {{\n"
                  for patch in layer_patches:
                      output += f"  {patch.selector} {{\n"
                      for prop, val in patch.properties.items():
                          output += f"    {prop}: {val};\n"
                      output += "  }\n"
                  output += "}\n\n"
          return output
  ```

- [ ] **Task 4: Update all `src/python/*.py` scripts with modern import patterns**
  
  **Web Research Insights:**
  - [Python Import Best Practices (PEP 8)](https://peps.python.org/pep-0008/#imports) - Absolute imports preferred, group by stdlib/external/local
  - [Python 3.11+ Import Performance](https://docs.python.org/3/whatsnew/3.11.html) - Faster import system, prefer `from X import Y` over `import X`
  - [Type Checking with mypy](http://mypy-lang.org/) - Add `# type: ignore` for Marionette (no stubs available)
  
  **Actions:**
  - For each script in `src/python/` that references `.mozilla`:
    - Add imports: `from lib.paths import FIREFOX_PROFILE, FIREFOX_THEMES, CSS_HIG_DIR, CSS_BUILD_DIR`
    - Replace all hardcoded paths with imported `Path` constants
    - Add type hints for function signatures
    - Group imports: stdlib → external (selenium, marionette) → local (lib.*)
  - Scripts to update: `hig_synthesizer.py`, `refine_50_passes.py`, `autonomous_mutation_loop.py`, `pipeline.py`, `driver.py`, `watcher.py`
  
  **Modern Pattern:**
  ```python
  # Standard library
  from pathlib import Path
  from typing import Optional
  import subprocess
  
  # External packages
  from marionette_driver.marionette import Marionette
  
  # Local modules
  from lib.paths import FIREFOX_PROFILE, FIREFOX_THEMES, CSS_HIG_DIR
  from lib.firefox_control import FirefoxControl
  from lib.css_utils import CSSBuilder, CSSPatch
  
  def apply_hig_patches(output_path: Path = FIREFOX_THEMES / "customChrome.css") -> None:
      # Implementation using Path objects
      pass
  ```

- [ ] **Task 5: Create automated path validation & linting system**
  
  **Web Research Insights:**
  - [pre-commit Hooks](https://pre-commit.com/) - Automated linting before commits
  - [ruff Linter](https://github.com/astral-sh/ruff) - 10-100x faster than flake8, supports PEP 8 + modern patterns
  - [mypy Type Checker](http://mypy-lang.org/) - Static type checking for Python 3.6+
  
  **Actions:**
  - Create `.pre-commit-config.yaml` with ruff + mypy hooks
  - Add `scripts/validate_paths.py` that scans all .py/.sh files for `.mozilla/firefox` strings
  - Run: `grep -r "\.mozilla/firefox" src/ lib/ --include="*.py" --include="*.sh"`
  - Expected: 0 matches in source code (only in paths.py as `Path.home() / ".mozilla/firefox"`)
  - Add to CI: Run validation on every commit
  
  **Modern Pattern:**
  ```yaml
  # .pre-commit-config.yaml
  repos:
    - repo: https://github.com/astral-sh/ruff-pre-commit
      rev: v0.1.9
      hooks:
        - id: ruff
          args: [--fix, --exit-non-zero-on-fix]
    - repo: https://github.com/pre-commit/mirrors-mypy
      rev: v1.8.0
      hooks:
        - id: mypy
          additional_dependencies: [types-all]
  ```

### Phase 2: Shell Script Orchestration & Modern Bash Patterns (Tasks 6-10)

- [ ] **Task 6: Modernize shell scripts with shellcheck compliance & error handling**
  
  **Web Research Insights:**
  - [Shellcheck](https://github.com/koalaman/shellcheck) - Static analysis for shell scripts, catches 95% of common errors
  - [Google Shell Style Guide](https://google.github.io/styleguide/shellguide.html) - `set -euo pipefail`, quotes around vars, UPPERCASE for env vars
  - [Modern Bash Scripting (2024)](https://betterdev.blog/minimal-safe-bash-script-template/) - `readonly` vars, `trap` for cleanup, `[[ ]]` over `[ ]`
  
  **Actions:**
  - Move all `.sh` from project root to `src/sh/` (consolidate)
  - Add to every script:
    ```bash
    #!/usr/bin/env bash
    set -euo pipefail  # Exit on error, undefined vars, pipe failures
    IFS=$'\n\t'        # Safe word splitting
    ```
  - Replace backticks with `$(command)` syntax
  - Quote all variable expansions: `"$VAR"` not `$VAR`
  - Use `[[ ]]` for conditionals (safer than `[ ]`)
  - Add `shellcheck` to pre-commit hooks
  
  **Modern Pattern:**
  ```bash
  #!/usr/bin/env bash
  set -euo pipefail
  
  readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  readonly PIPELINE_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
  
  main() {
      if [[ ! -d "$PIPELINE_ROOT/css/hig" ]]; then
          echo "ERROR: css/hig/ not found" >&2
          exit 1
      fi
      # ... rest of script
  }
  
  main "$@"
  ```

- [ ] **Task 7: Create `src/sh/setup.sh` with idempotent operations & rollback**
  
  **Web Research Insights:**
  - [Idempotency in Shell Scripts](https://eng.localytics.com/best-practices-and-common-mistakes-with-make/) - Operations should be safe to run multiple times
  - [Bash Error Handling Best Practices](https://wizardzines.com/comics/bash-errors/) - `trap` for cleanup on exit, `|| true` for non-critical commands
  - [systemd Service Management](https://www.freedesktop.org/software/systemd/man/systemd.service.html) - Graceful process management patterns
  
  **Actions:**
  - Implement steps:
    1. Stop Firefox gracefully: `pkill -15 firefox && sleep 2 || true` (SIGTERM, wait, fallback)
    2. Verify `~/.mozilla/firefox/firefox-themes/` exists (WhiteSur installed)
    3. Create chrome symlink (if not exists): `ln -sfn ~/.mozilla/firefox/firefox-themes ~/.mozilla/firefox/qux6m7zg.default-release/chrome`
    4. Apply safe Firefox prefs to `prefs.js` (backup first)
    5. Clear cache: `rm -rf ~/.mozilla/firefox/qux6m7zg.default-release/cache2/*`
    6. Launch Firefox with Marionette
    7. Wait for Marionette port 2828 (timeout 30s)
  - Add rollback on failure: `trap cleanup EXIT`
  
  **Modern Pattern:**
  ```bash
  #!/usr/bin/env bash
  set -euo pipefail
  
  readonly FIREFOX_PROFILE="$HOME/.mozilla/firefox/qux6m7zg.default-release"
  readonly FIREFOX_THEMES="$HOME/.mozilla/firefox/firefox-themes"
  
  cleanup() {
      local exit_code=$?
      if [[ $exit_code -ne 0 ]]; then
          echo "ERROR: Setup failed, rolling back..." >&2
          # Restore prefs backup if exists
          [[ -f "$FIREFOX_PROFILE/prefs.js.bak" ]] && mv "$FIREFOX_PROFILE/prefs.js.bak" "$FIREFOX_PROFILE/prefs.js"
      fi
      return $exit_code
  }
  
  trap cleanup EXIT
  
  main() {
      # 1. Stop Firefox gracefully
      if pgrep firefox > /dev/null; then
          echo "Stopping Firefox..."
          pkill -15 firefox && sleep 2 || true
      fi
      
      # 2. Verify WhiteSur installed
      if [[ ! -d "$FIREFOX_THEMES" ]]; then
          echo "ERROR: WhiteSur not found at $FIREFOX_THEMES" >&2
          exit 1
      fi
      
      # 3. Create chrome symlink (idempotent)
      ln -sfn "$FIREFOX_THEMES" "$FIREFOX_PROFILE/chrome"
      
      # 4. Apply prefs (with backup)
      cp "$FIREFOX_PROFILE/prefs.js" "$FIREFOX_PROFILE/prefs.js.bak"
      # ... apply prefs using sed or Python
      
      # 5. Clear cache
      rm -rf "$FIREFOX_PROFILE/cache2"/*
      
      echo "✓ Setup complete"
  }
  
  main "$@"
  ```

- [ ] **Task 8: Create `bin/compile-hig` for CSS compilation with source maps**
  
  **Web Research Insights:**
  - [PostCSS Ecosystem](https://postcss.org/) - Modern CSS tooling, plugins for cascade layers, nesting, autoprefixer
  - [LightningCSS](https://lightningcss.dev/) - Rust-based CSS parser, 100x faster than PostCSS
  - [CSS Source Maps](https://developer.chrome.com/blog/sourcemaps) - Debug compiled CSS in browser DevTools
  
  **Actions:**
  - Create Python script: `lib/hig_compiler.py`
  - Read all `css/hig/*.css` files (foundation.css, components.css)
  - Compile to `css/build/customChrome.css` with:
    - `@layer` declarations at top
    - Minification (optional, for production)
    - Source map: `/*# sourceMappingURL=customChrome.css.map */`
  - Add CLI wrapper: `bin/compile-hig` → `python3 -m lib.hig_compiler`
  
  **Modern Pattern:**
  ```python
  # lib/hig_compiler.py
  from pathlib import Path
  from typing import List
  import json
  
  from lib.paths import CSS_HIG_DIR, CSS_BUILD_DIR
  
  def compile_hig_css(source_dir: Path = CSS_HIG_DIR, output_path: Path = CSS_BUILD_DIR / "customChrome.css") -> None:
      """Compile css/hig/*.css → customChrome.css with cascade layers"""
      css_files = sorted(source_dir.glob("*.css"))  # foundation.css, components.css
      
      output = "@layer foundation, components, utilities;\n\n"
      source_map = {"version": 3, "sources": [], "mappings": ""}
      
      for css_file in css_files:
          layer_name = css_file.stem  # "foundation" or "components"
          content = css_file.read_text()
          output += f"@layer {layer_name} {{\n{content}\n}}\n\n"
          source_map["sources"].append(str(css_file.relative_to(CSS_BUILD_DIR.parent)))
      
      output_path.write_text(output)
      (output_path.parent / f"{output_path.name}.map").write_text(json.dumps(source_map))
      print(f"✓ Compiled {len(css_files)} files → {output_path}")
  
  if __name__ == "__main__":
      compile_hig_css()
  ```

- [ ] **Task 9: Create `bin/deploy-theme` for atomic WhiteSur deployment**
  
  **Web Research Insights:**
  - [Atomic File Operations](https://www.pixelstech.net/article/1578483972-Atomic-File-Writes) - Write to temp file, then `mv` (atomic on same filesystem)
  - [File Locking in Python](https://docs.python.org/3/library/fcntl.html) - `fcntl.flock()` prevents concurrent writes
  - [Deployment Best Practices](https://12factor.net/build-release-run) - Separate build/deploy phases, rollback support
  
  **Actions:**
  - Create: `lib/theme_manager.py`
  - Function: `deploy_customchrome(source: Path, dest: Path)`
    - Validate source CSS (parse with `cssutils` or regex)
    - Atomic write: `shutil.copy(source, dest.with_suffix('.tmp'))` → `os.rename(dest.with_suffix('.tmp'), dest)`
    - Backup old version: `shutil.copy(dest, dest.with_suffix('.bak'))`
    - Verify deployment: Check file size > 0, basic CSS syntax
  - Add CLI wrapper: `bin/deploy-theme` → `python3 -m lib.theme_manager deploy`
  
  **Modern Pattern:**
  ```python
  # lib/theme_manager.py
  from pathlib import Path
  import shutil
  import os
  
  from lib.paths import CSS_BUILD_DIR, FIREFOX_THEMES
  
  def deploy_customchrome(
      source: Path = CSS_BUILD_DIR / "customChrome.css",
      dest: Path = FIREFOX_THEMES / "customChrome.css"
  ) -> None:
      """Atomically deploy customChrome.css to firefox-themes/"""
      if not source.exists() or source.stat().st_size == 0:
          raise ValueError(f"Invalid source: {source}")
      
      # Backup existing
      if dest.exists():
          shutil.copy(dest, dest.with_suffix('.css.bak'))
      
      # Atomic write (same filesystem)
      tmp_path = dest.with_suffix('.css.tmp')
      shutil.copy(source, tmp_path)
      os.rename(tmp_path, dest)  # Atomic on POSIX
      
      print(f"✓ Deployed {source} → {dest} ({dest.stat().st_size} bytes)")
  
  if __name__ == "__main__":
      deploy_customchrome()
  ```

- [ ] **Task 10: Create `bin/launch-firefox` with Wayland/VA-API detection**
  
  **Web Research Insights:**
  - [Firefox Wayland Support](https://wiki.archlinux.org/title/Firefox#Wayland) - `MOZ_ENABLE_WAYLAND=1` for native Wayland
  - [VA-API Hardware Acceleration](https://wiki.archlinux.org/title/Hardware_video_acceleration) - `LIBVA_DRIVER_NAME` for Intel/AMD GPUs
  - [Firefox CLI Flags](https://wiki.mozilla.org/Firefox/CommandLineOptions) - `--marionette-port`, `--profile`, `--new-instance`
  
  **Actions:**
  - Detect environment:
    - Wayland: Check `$WAYLAND_DISPLAY` or `$XDG_SESSION_TYPE`
    - GPU: Check `/sys/class/drm/card*/device/vendor` for Intel (8086) or AMD (1002)
  - Set env vars conditionally:
    - Wayland: `MOZ_ENABLE_WAYLAND=1`
    - Intel GPU: `LIBVA_DRIVER_NAME=i965` or `iHD`
    - Disable VA-API if buggy: `MOZ_DISABLE_RDD_SANDBOX=1`
  - Launch with Marionette: `firefox --marionette-port 2828 --profile "$PROFILE"`
  - Wait for port with timeout: `timeout 30s bash -c 'while ! nc -z localhost 2828; do sleep 0.5; done'`
  
  **Modern Pattern:**
  ```bash
  #!/usr/bin/env bash
  set -euo pipefail
  
  readonly FIREFOX_PROFILE="$HOME/.mozilla/firefox/qux6m7zg.default-release"
  
  detect_display_server() {
      if [[ -n "${WAYLAND_DISPLAY:-}" ]] || [[ "${XDG_SESSION_TYPE:-}" == "wayland" ]]; then
          export MOZ_ENABLE_WAYLAND=1
          echo "✓ Wayland detected"
      fi
  }
  
  detect_gpu() {
      if lspci | grep -qi "intel.*graphics"; then
          export LIBVA_DRIVER_NAME="iHD"  # Intel newer, or i965 for older
          echo "✓ Intel GPU detected"
      fi
  }
  
  main() {
      detect_display_server
      detect_gpu
      
      firefox \
          --marionette-port 2828 \
          --profile "$FIREFOX_PROFILE" \
          --new-instance \
          & 
      
      local firefox_pid=$!
      echo "Firefox PID: $firefox_pid"
      
      # Wait for Marionette (30s timeout)
      if timeout 30s bash -c 'while ! nc -z localhost 2828; do sleep 0.5; done' 2>/dev/null; then
          echo "✓ Marionette ready on port 2828"
      else
          echo "ERROR: Marionette failed to start" >&2
          kill "$firefox_pid" 2>/dev/null || true
          exit 1
      fi
  }
  
  main "$@"
  ```

### Phase 3: Python Script Refactoring & Modern Architecture (Tasks 11-15)

- [ ] **Task 11: Refactor `src/python/hig_synthesizer.py` with dataclasses & generators**
  
  **Web Research Insights:**
  - [Python Dataclasses (PEP 557)](https://peps.python.org/pep-0557/) - Reduce boilerplate, auto-generate `__init__`, `__repr__`, `__eq__`
  - [Generator Expressions for Memory Efficiency](https://realpython.com/introduction-to-python-generators/) - Lazy evaluation, use `yield` for large datasets
  - [Modern Python Design Patterns (2024)](https://refactoring.guru/design-patterns/python) - Builder pattern for CSS generation, Strategy for HIG variants
  
  **Actions:**
  - Create `@dataclass` for HIG rules:
    ```python
    @dataclass
    class HIGRule:
        selector: str
        properties: dict[str, str]
        layer: str = "components"
        priority: int = 0
    ```
  - Use generator for CSS output: `def generate_hig_css() -> Generator[str, None, None]: yield ...`
  - Replace hardcoded `.mozilla` paths with `from lib.paths import CSS_BUILD_DIR, FIREFOX_THEMES`
  - Add caching for expensive operations: `@lru_cache(maxsize=128)`
  - Output to `CSS_BUILD_DIR / "customChrome.css"`
  
  **Modern Pattern:**
  ```python
  from dataclasses import dataclass, field
  from typing import Generator
  from functools import lru_cache
  from pathlib import Path
  
  from lib.paths import CSS_BUILD_DIR
  from lib.css_utils import CSSPatch
  
  @dataclass
  class HIGTheme:
      name: str
      accent_color: str = "#007AFF"
      spacing_unit: int = 8
      border_radius: int = 6
      
      @lru_cache(maxsize=1)
      def generate_patches(self) -> list[CSSPatch]:
          """Generate HIG CSS patches (cached)"""
          return [
              CSSPatch("#nav-bar", {"background": "white", "border-bottom": "1px solid #e0e0e0"}, "components"),
              CSSPatch(".tab-background", {"border-radius": f"{self.border_radius}px"}, "components"),
              # ... more patches
          ]
  
  def synthesize_hig_css(theme: HIGTheme, output: Path = CSS_BUILD_DIR / "customChrome.css") -> None:
      """Generate HIG CSS from theme config"""
      patches = theme.generate_patches()
      css_content = compile_patches_with_layers(patches)
      output.write_text(css_content)
      print(f"✓ Synthesized {len(patches)} HIG patches → {output}")
  ```

- [ ] **Task 12: Refactor `src/python/refine_50_passes.py` with async/await & progress tracking**
  
  **Web Research Insights:**
  - [asyncio for Concurrent I/O](https://docs.python.org/3/library/asyncio.html) - Non-blocking Marionette operations, parallel CSS tests
  - [tqdm Progress Bars](https://github.com/tqdm/tqdm) - Beautiful progress tracking for long operations
  - [Rich Console Library](https://github.com/Textualize/rich) - Modern terminal UI, live progress, syntax highlighting
  
  **Actions:**
  - Convert to async: `async def refine_pass(pass_num: int, marionette: Marionette) -> dict[str, Any]`
  - Use `asyncio.gather()` for parallel operations (e.g., test multiple CSS variants)
  - Add progress bar: `from tqdm import tqdm; for i in tqdm(range(50), desc="Refining HIG"): ...`
  - Replace `CHROME_CSS` with `FIREFOX_THEMES / "customChrome.css"` from `paths.py`
  - Log refinement metrics to JSON: `refinement_log.json` in `CSS_BUILD_DIR`
  
  **Modern Pattern:**
  ```python
  import asyncio
  from typing import Any
  from pathlib import Path
  from tqdm import tqdm
  
  from marionette_driver.marionette import Marionette
  from lib.paths import FIREFOX_THEMES, CSS_BUILD_DIR
  
  async def refine_pass(pass_num: int, css_path: Path, marionette: Marionette) -> dict[str, Any]:
      """Single refinement pass (async for non-blocking I/O)"""
      # Read current CSS
      current_css = await asyncio.to_thread(css_path.read_text)
      
      # Apply mutation
      mutated_css = apply_hig_mutation(current_css, pass_num)
      
      # Write atomically
      await asyncio.to_thread(css_path.write_text, mutated_css)
      
      # Test in browser (non-blocking)
      screenshot = await asyncio.to_thread(marionette.screenshot)
      
      return {"pass": pass_num, "css_size": len(mutated_css), "screenshot_size": len(screenshot)}
  
  async def refine_50_passes(css_path: Path = FIREFOX_THEMES / "customChrome.css") -> None:
      """Run 50 refinement passes with progress tracking"""
      marionette = Marionette('localhost', port=2828)
      marionette.start_session()
      
      results = []
      with tqdm(total=50, desc="Refining HIG", unit="pass") as pbar:
          for pass_num in range(1, 51):
              result = await refine_pass(pass_num, css_path, marionette)
              results.append(result)
              pbar.update(1)
      
      # Save metrics
      log_path = CSS_BUILD_DIR / "refinement_log.json"
      log_path.write_text(json.dumps(results, indent=2))
      print(f"✓ Refinement complete, log saved to {log_path}")
  
  if __name__ == "__main__":
      asyncio.run(refine_50_passes())
  ```

- [ ] **Task 13: Refactor `src/python/autonomous_mutation_loop.py` with watchdog & signals**
  
  **Web Research Insights:**
  - [watchdog File System Observer](https://github.com/gorakhargosh/watchdog) - Efficient file watching, cross-platform
  - [signal Module for Graceful Shutdown](https://docs.python.org/3/library/signal.html) - Handle SIGINT/SIGTERM properly
  - [contextlib for Resource Management](https://docs.python.org/3/library/contextlib.html) - Use `with` statements for cleanup
  
  **Actions:**
  - Use `watchdog.observers.Observer` to monitor `css/hig/*.css` for changes
  - On change: Recompile → Deploy → Reload Firefox CSS (via Marionette)
  - Add signal handlers: `signal.signal(signal.SIGINT, graceful_shutdown)`
  - Use `lib.firefox_control.FirefoxControl` and `lib.paths` (no hardcoded paths)
  - CSS output goes to `CSS_BUILD_DIR / "customChrome.css"`
  
  **Modern Pattern:**
  ```python
  import signal
  import sys
  from pathlib import Path
  from contextlib import contextmanager
  from watchdog.observers import Observer
  from watchdog.events import FileSystemEventHandler
  
  from marionette_driver.marionette import Marionette
  from lib.paths import CSS_HIG_DIR, CSS_BUILD_DIR, FIREFOX_THEMES
  from lib.hig_compiler import compile_hig_css
  from lib.theme_manager import deploy_customchrome
  
  class HIGChangeHandler(FileSystemEventHandler):
      def __init__(self, marionette: Marionette):
          self.marionette = marionette
      
      def on_modified(self, event):
          if event.src_path.endswith('.css'):
              print(f"✓ CSS changed: {event.src_path}")
              compile_hig_css()
              deploy_customchrome()
              self.reload_css_in_browser()
      
      def reload_css_in_browser(self):
          """Reload customChrome.css in Firefox without restart"""
          self.marionette.execute_script("""
              const chromeURI = 'chrome://browser/content/browser.xhtml';
              const utils = window.windowUtils;
              utils.loadSheet(utils.AUTHOR_SHEET, chromeURI);
          """)
          print("✓ CSS reloaded in browser")
  
  @contextmanager
  def setup_file_watcher(path: Path, handler: FileSystemEventHandler):
      """Context manager for watchdog observer"""
      observer = Observer()
      observer.schedule(handler, str(path), recursive=True)
      observer.start()
      try:
          yield observer
      finally:
          observer.stop()
          observer.join()
  
  def autonomous_mutation_loop():
      """Watch css/hig/ and auto-deploy changes"""
      marionette = Marionette('localhost', port=2828)
      marionette.start_session()
      
      handler = HIGChangeHandler(marionette)
      
      def graceful_shutdown(signum, frame):
          print("\n✓ Shutting down mutation loop...")
          sys.exit(0)
      
      signal.signal(signal.SIGINT, graceful_shutdown)
      signal.signal(signal.SIGTERM, graceful_shutdown)
      
      print(f"✓ Watching {CSS_HIG_DIR} for changes (Ctrl+C to stop)...")
      
      with setup_file_watcher(CSS_HIG_DIR, handler):
          signal.pause()  # Wait for signals
  
  if __name__ == "__main__":
      autonomous_mutation_loop()
  ```

- [ ] **Task 14: Create `bin/setup-pipeline` CLI with argparse & subcommands**
  
  **Web Research Insights:**
  - [argparse Subcommands](https://docs.python.org/3/library/argparse.html#sub-commands) - Clean CLI structure: `setup-pipeline compile`, `setup-pipeline deploy`
  - [Click Library](https://click.palletsprojects.com/) - Modern CLI framework, decorators, automatic help
  - [Typer](https://typer.tiangolo.com/) - Type-hint based CLI, FastAPI-style, better than Click
  
  **Actions:**
  - Create `bin/setup-pipeline` (Python script, chmod +x)
  - Use Typer for CLI: `import typer; app = typer.Typer()`
  - Subcommands:
    - `setup-pipeline compile` → Run `lib.hig_compiler.compile_hig_css()`
    - `setup-pipeline deploy` → Run `lib.theme_manager.deploy_customchrome()`
    - `setup-pipeline launch` → Run `src/sh/launch.sh`
    - `setup-pipeline watch` → Run `autonomous_mutation_loop()`
    - `setup-pipeline refine --passes 50` → Run `refine_50_passes(passes=50)`
  - Usage: `cd ~/development/firefox-aesthetic-pipeline && ./bin/setup-pipeline --help`
  
  **Modern Pattern:**
  ```python
  #!/usr/bin/env python3
  """Firefox Aesthetic Pipeline CLI - Compile, deploy, and manage HIG theme"""
  
  import typer
  from pathlib import Path
  
  from lib.hig_compiler import compile_hig_css
  from lib.theme_manager import deploy_customchrome
  from lib.paths import CSS_BUILD_DIR, FIREFOX_THEMES
  
  app = typer.Typer(help="Firefox Aesthetic Pipeline - HIG theme management")
  
  @app.command()
  def compile(
      source_dir: Path = typer.Option(CSS_BUILD_DIR.parent / "hig", help="HIG CSS source directory"),
      output: Path = typer.Option(CSS_BUILD_DIR / "customChrome.css", help="Output CSS file")
  ):
      """Compile css/hig/*.css → customChrome.css with cascade layers"""
      compile_hig_css(source_dir, output)
      typer.secho(f"✓ Compiled → {output}", fg=typer.colors.GREEN)
  
  @app.command()
  def deploy(
      source: Path = typer.Option(CSS_BUILD_DIR / "customChrome.css", help="Compiled CSS"),
      dest: Path = typer.Option(FIREFOX_THEMES / "customChrome.css", help="Deployment target")
  ):
      """Deploy customChrome.css to firefox-themes/ (atomic)"""
      deploy_customchrome(source, dest)
      typer.secho(f"✓ Deployed → {dest}", fg=typer.colors.GREEN)
  
  @app.command()
  def watch():
      """Watch css/hig/ for changes and auto-deploy"""
      from src.python.autonomous_mutation_loop import autonomous_mutation_loop
      autonomous_mutation_loop()
  
  @app.command()
  def refine(passes: int = typer.Option(50, help="Number of refinement passes")):
      """Run N refinement passes on customChrome.css"""
      from src.python.refine_50_passes import refine_50_passes
      import asyncio
      asyncio.run(refine_50_passes(passes=passes))
  
  @app.command()
  def launch():
      """Launch Firefox with Marionette and theme"""
      import subprocess
      subprocess.run([str(Path(__file__).parent.parent / "src/sh/launch.sh")], check=True)
  
  if __name__ == "__main__":
      app()
  ```

- [ ] **Task 15: Audit & modernize all remaining `src/python/*.py` scripts**
  
  **Web Research Insights:**
  - [Python 3.11+ Performance Tips](https://docs.python.org/3/whatsnew/3.11.html) - Use `match`/`case`, exception groups, `tomllib`
  - [Python Project Best Practices (2024)](https://docs.python-guide.org/writing/structure/) - Use `src/` layout, `pyproject.toml`, `__init__.py` for namespace packages
  - [Type Stubs for Third-Party Libraries](https://github.com/python/typeshed) - Add stubs for Marionette, Selenium
  
  **Actions:**
  - For each script: `driver.py`, `watcher.py`, `monitor.py`, `pipeline.py`
    - Replace `.mozilla` paths with `from lib.paths import FIREFOX_PROFILE, FIREFOX_THEMES`
    - Add type hints for all functions: `def function(arg: Type) -> ReturnType:`
    - Use f-strings, not % formatting or .format()
    - Replace `os.path.*` with `pathlib.Path` methods
    - Add docstrings (Google style or NumPy style)
  - Verify imports work: `python3 -c "import sys; sys.path.insert(0, '.'); from src.python.SCRIPT import *"`
  - Run type checker: `mypy src/python/*.py`
  
  **Modern Pattern:**
  ```python
  # src/python/driver.py (modernized)
  from pathlib import Path
  from typing import Optional
  from dataclasses import dataclass
  
  from marionette_driver.marionette import Marionette  # type: ignore
  from lib.paths import FIREFOX_PROFILE
  
  @dataclass
  class MarionetteConfig:
      host: str = "localhost"
      port: int = 2828
      profile_path: Path = FIREFOX_PROFILE
  
  def create_marionette_session(config: MarionetteConfig = MarionetteConfig()) -> Marionette:
      """
      Create and start a Marionette session.
      
      Args:
          config: Marionette configuration (host, port, profile)
      
      Returns:
          Active Marionette instance
      
      Raises:
          ConnectionError: If Marionette fails to connect
      """
      client = Marionette(config.host, port=config.port)
      client.start_session()
      return client
  ```

### Phase 4: Configuration, Build System & Modern Tooling (Tasks 16-18)

- [ ] **Task 16: Create modern Firefox prefs system with JSON schema validation**
  
  **Web Research Insights:**
  - [Firefox about:config Reference](https://kb.mozillazine.org/About:config_entries) - Complete list of Firefox preferences, safe defaults
  - [JSON Schema Validation](https://json-schema.org/) - Validate config files before applying, prevent invalid prefs
  - [Firefox Prefs.js Format](https://support.mozilla.org/en-US/kb/about-config-editor-firefox) - `user_pref("key", value);` format
  
  **Actions:**
  - Create `config/firefox_prefs.json` with schema:
    ```json
    {
      "schema_version": "1.0",
      "prefs": {
        "toolkit.legacyUserProfileCustomizations.stylesheets": {
          "value": true,
          "description": "Enable userChrome.css support",
          "safety": "safe"
        },
        "layout.css.prefers-color-scheme.content-override": {
          "value": 2,
          "description": "Force dark mode (0=light, 1=dark, 2=auto)",
          "safety": "safe"
        },
        "media.ffmpeg.vaapi.enabled": {
          "value": false,
          "description": "Disable VA-API (buggy on Intel)",
          "safety": "workaround"
        }
      }
    }
    ```
  - Create `lib/prefs_manager.py` with validation + atomic apply
  - Use `jsonschema` library for validation
  - Backup prefs.js before modification: `prefs.js.bak.{timestamp}`
  
  **Modern Pattern:**
  ```python
  # lib/prefs_manager.py
  from pathlib import Path
  from typing import Any
  import json
  from datetime import datetime
  from jsonschema import validate, ValidationError
  
  from lib.paths import FIREFOX_PROFILE
  
  PREFS_SCHEMA = {
      "type": "object",
      "properties": {
          "schema_version": {"type": "string"},
          "prefs": {
              "type": "object",
              "patternProperties": {
                  ".*": {
                      "type": "object",
                      "properties": {
                          "value": {"type": ["string", "number", "boolean"]},
                          "description": {"type": "string"},
                          "safety": {"enum": ["safe", "workaround", "experimental"]}
                      },
                      "required": ["value", "description", "safety"]
                  }
              }
          }
      },
      "required": ["schema_version", "prefs"]
  }
  
  def load_prefs_config(config_path: Path) -> dict[str, Any]:
      """Load and validate Firefox prefs config"""
      config = json.loads(config_path.read_text())
      validate(instance=config, schema=PREFS_SCHEMA)
      return config
  
  def apply_prefs(config_path: Path, prefs_js: Path = FIREFOX_PROFILE / "prefs.js") -> None:
      """Apply Firefox preferences with backup and validation"""
      config = load_prefs_config(config_path)
      
      # Backup existing prefs.js
      timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
      backup_path = prefs_js.with_suffix(f".js.bak.{timestamp}")
      if prefs_js.exists():
          prefs_js.rename(backup_path)
          print(f"✓ Backed up prefs.js → {backup_path}")
      
      # Read original prefs (if backup exists)
      original_lines = backup_path.read_text().splitlines() if backup_path.exists() else []
      
      # Apply new prefs (preserve non-conflicting originals)
      pref_keys = set(config["prefs"].keys())
      filtered_lines = [line for line in original_lines if not any(key in line for key in pref_keys)]
      
      # Write new prefs.js
      with prefs_js.open('w') as f:
          f.write('\n'.join(filtered_lines) + '\n')
          for key, data in config["prefs"].items():
              value = data["value"]
              if isinstance(value, bool):
                  value_str = str(value).lower()
              elif isinstance(value, str):
                  value_str = f'"{value}"'
              else:
                  value_str = str(value)
              f.write(f'user_pref("{key}", {value_str});\n')
      
      print(f"✓ Applied {len(config['prefs'])} prefs to {prefs_js}")
  ```

- [ ] **Task 17: Create `pyproject.toml` for modern Python project structure**
  
  **Web Research Insights:**
  - [PEP 621 – Project Metadata](https://peps.python.org/pep-0621/) - Standardized `pyproject.toml` format
  - [PEP 517 – Build System](https://peps.python.org/pep-0517/) - `build-backend` specification, replace setup.py
  - [Modern Python Packaging (2024)](https://packaging.python.org/en/latest/tutorials/packaging-projects/) - Use Poetry, PDM, or Hatch for dependency management
  
  **Actions:**
  - Create `pyproject.toml` (replaces requirements.txt)
  - Use `[project]` table for metadata
  - Add `[tool.setuptools]` for package discovery
  - Include dev dependencies: `ruff`, `mypy`, `pytest`
  - Add entry points: `[project.scripts]` for `setup-pipeline` CLI
  
  **Modern Pattern:**
  ```toml
  [project]
  name = "firefox-aesthetic-pipeline"
  version = "2.0.0"
  description = "Apple HIG-inspired Firefox theme using WhiteSur + customChrome.css"
  authors = [{name = "firefox-aesthetic-pipeline team", email = ""}]
  readme = "README.md"
  requires-python = ">=3.11"
  dependencies = [
      "marionette-driver>=3.5.0",
      "selenium>=4.16.0",
      "watchdog>=3.0.0",
      "typer>=0.9.0",
      "jsonschema>=4.20.0",
      "tqdm>=4.66.0",
      "rich>=13.7.0"
  ]
  
  [project.optional-dependencies]
  dev = [
      "ruff>=0.1.9",
      "mypy>=1.8.0",
      "pytest>=7.4.3",
      "pre-commit>=3.6.0"
  ]
  
  [project.scripts]
  setup-pipeline = "lib.cli:app"  # Typer CLI entry point
  
  [build-system]
  requires = ["setuptools>=68.0", "wheel"]
  build-backend = "setuptools.build_meta"
  
  [tool.setuptools]
  packages = ["lib", "src.python"]
  
  [tool.ruff]
  line-length = 100
  target-version = "py311"
  select = ["E", "F", "I", "N", "W", "UP"]  # Error, pyflakes, isort, naming, warnings, pyupgrade
  
  [tool.mypy]
  python_version = "3.11"
  warn_return_any = true
  warn_unused_configs = true
  disallow_untyped_defs = true
  ```

- [ ] **Task 18: Create modern CI/CD pipeline with GitHub Actions**
  
  **Web Research Insights:**
  - [GitHub Actions Best Practices](https://docs.github.com/en/actions/security-guides/security-hardening-for-github-actions) - Use matrix strategy, cache dependencies, security scanning
  - [Python CI/CD Template](https://github.com/actions/starter-workflows/blob/main/ci/python-app.yml) - Official Python workflow, supports multiple versions
  - [pre-commit CI](https://pre-commit.ci/) - Free CI service for pre-commit hooks, auto-fixes PRs
  
  **Actions:**
  - Create `.github/workflows/ci.yml`
  - Jobs:
    1. **Lint:** Run `ruff check`, `mypy`
    2. **Test:** Run pytest (if tests exist)
    3. **Path Validation:** Run `scripts/validate_paths.py` to check for `.mozilla` strings
    4. **Build CSS:** Compile `css/hig/*.css` and verify output
  - Matrix strategy: Test on Python 3.11, 3.12
  - Cache pip dependencies for speed
  
  **Modern Pattern:**
  ```yaml
  # .github/workflows/ci.yml
  name: CI - Lint, Test, Validate
  
  on:
    push:
      branches: [main, develop]
    pull_request:
      branches: [main]
  
  jobs:
    lint:
      runs-on: ubuntu-latest
      strategy:
        matrix:
          python-version: ["3.11", "3.12"]
      
      steps:
        - uses: actions/checkout@v4
        
        - name: Set up Python ${{ matrix.python-version }}
          uses: actions/setup-python@v5
          with:
            python-version: ${{ matrix.python-version }}
            cache: 'pip'
        
        - name: Install dependencies
          run: |
            python -m pip install --upgrade pip
            pip install ruff mypy
        
        - name: Run ruff
          run: ruff check lib/ src/
        
        - name: Run mypy
          run: mypy lib/ --ignore-missing-imports
    
    validate-paths:
      runs-on: ubuntu-latest
      steps:
        - uses: actions/checkout@v4
        
        - name: Validate no hardcoded .mozilla paths
          run: |
            if grep -r "\.mozilla/firefox" lib/ src/ --include="*.py" --include="*.sh" | grep -v "paths.py"; then
              echo "ERROR: Found hardcoded .mozilla/firefox paths!"
              exit 1
            fi
            echo "✓ No hardcoded paths found"
    
    build-css:
      runs-on: ubuntu-latest
      steps:
        - uses: actions/checkout@v4
        
        - name: Set up Python 3.11
          uses: actions/setup-python@v5
          with:
            python-version: "3.11"
            cache: 'pip'
        
        - name: Install dependencies
          run: pip install -e .
        
        - name: Compile HIG CSS
          run: python3 -m lib.hig_compiler
        
        - name: Verify output
          run: |
            if [[ ! -f css/build/customChrome.css ]]; then
              echo "ERROR: CSS compilation failed!"
              exit 1
            fi
            echo "✓ CSS compiled successfully"
  ```

### Phase 5: Cleanup, Documentation & Production Readiness (Tasks 19-20)

- [ ] **Task 19: Clean up Firefox profile & validate WhiteSur integration**
  
  **Web Research Insights:**
  - [Firefox Profile Cleanup Best Practices](https://support.mozilla.org/en-US/kb/refresh-firefox-reset-add-ons-and-settings) - Safe files to keep/remove
  - [Firefox Cache Management](https://wiki.archlinux.org/title/Firefox#Performance) - cache2/, OfflineCache/, startup-cache/ can be safely deleted
  - [Symlink Best Practices (Linux)](https://www.kernel.org/doc/html/latest/filesystems/path-lookup.html) - Use absolute paths, verify with `readlink -f`
  
  **Actions:**
  - Clean Firefox profile:
    ```bash
    # Safe to delete (caches, not user data)
    rm -rf ~/.mozilla/firefox/qux6m7zg.default-release/cache2
    rm -rf ~/.mozilla/firefox/qux6m7zg.default-release/OfflineCache
    rm -rf ~/.mozilla/firefox/qux6m7zg.default-release/startupCache
    
    # Remove old theme files (WhiteSur handles this now)
    rm -rf ~/.mozilla/firefox/qux6m7zg.default-release/chrome_*
    rm -f ~/.mozilla/firefox/qux6m7zg.default-release/*.css
    ```
  - Verify chrome symlink:
    ```bash
    readlink -f ~/.mozilla/firefox/qux6m7zg.default-release/chrome
    # Expected: /home/user/.mozilla/firefox/firefox-themes
    ```
  - Verify WhiteSur files:
    ```bash
    ls ~/.mozilla/firefox/firefox-themes/
    # Expected: userChrome.css, customChrome.css, parts/, colors/
    ```
  - Remove deprecated `~/development/firefox-aesthetic-pipeline/themes/whitesur/` (if exists)
  - Keep `~/development/firefox-aesthetic-pipeline/vendor/WhiteSur-firefox-theme/` (git submodule, reference only)
  
  **Validation Script:**
  ```python
  # scripts/validate_installation.py
  from pathlib import Path
  import sys
  
  from lib.paths import FIREFOX_PROFILE, FIREFOX_THEMES
  
  def validate_whitesur_integration() -> bool:
      """Verify WhiteSur is properly integrated"""
      errors = []
      
      # Check chrome symlink
      chrome_link = FIREFOX_PROFILE / "chrome"
      if not chrome_link.is_symlink():
          errors.append(f"ERROR: {chrome_link} is not a symlink")
      elif chrome_link.resolve() != FIREFOX_THEMES:
          errors.append(f"ERROR: chrome symlink points to {chrome_link.resolve()}, expected {FIREFOX_THEMES}")
      
      # Check WhiteSur files
      required_files = ["userChrome.css", "customChrome.css"]
      for file in required_files:
          file_path = FIREFOX_THEMES / file
          if not file_path.exists():
              errors.append(f"ERROR: Missing {file_path}")
      
      # Check customChrome.css is ours (contains HIG markers)
      customchrome = FIREFOX_THEMES / "customChrome.css"
      if customchrome.exists():
          content = customchrome.read_text()
          if "@layer foundation" not in content:
              errors.append(f"WARNING: customChrome.css does not contain HIG layers")
      
      if errors:
          for error in errors:
              print(error, file=sys.stderr)
          return False
      
      print("✓ WhiteSur integration validated")
      return True
  
  if __name__ == "__main__":
      sys.exit(0 if validate_whitesur_integration() else 1)
  ```

- [ ] **Task 20: Create comprehensive documentation & final integration test**
  
  **Web Research Insights:**
  - [Technical Documentation Best Practices (2024)](https://documentation.divio.com/) - 4 types: tutorials, how-tos, reference, explanation
  - [Markdown Extended Syntax](https://www.markdownguide.org/extended-syntax/) - Tables, footnotes, task lists, emoji support
  - [GitHub README.md Best Practices](https://github.com/matiassingers/awesome-readme) - Badges, table of contents, installation, usage, contributing
  
  **Actions:**
  - Create comprehensive `README.md`:
    ```markdown
    # Firefox Aesthetic Pipeline 🦊
    
    > Apple Human Interface Guidelines-inspired Firefox theme using WhiteSur + customChrome.css
    
    [![CI Status](https://github.com/YOU/firefox-aesthetic-pipeline/workflows/CI/badge.svg)](https://github.com/YOU/firefox-aesthetic-pipeline/actions)
    [![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
    [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
    
    ## Features
    
    - ✨ Apple HIG-inspired aesthetics (color, spacing, radii, typography)
    - 🎨 Modern CSS cascade layers (`@layer foundation, components, utilities`)
    - 🔄 Non-destructive WhiteSur integration (customChrome.css pattern)
    - 🚀 Live CSS reloading with file watcher
    - 🔧 Automated Firefox profile management
    - 📦 Complete Python pipeline (compile → deploy → launch)
    
    ## Quick Start
    
    ```bash
    # 1. Install WhiteSur theme first
    git clone https://github.com/vinceliuice/WhiteSur-firefox-theme.git /tmp/whitesur
    cd /tmp/whitesur && ./install.sh -m -a
    
    # 2. Clone this repo
    git clone https://github.com/YOU/firefox-aesthetic-pipeline.git ~/development/firefox-aesthetic-pipeline
    cd ~/development/firefox-aesthetic-pipeline
    
    # 3. Install dependencies
    pip install -e .
    
    # 4. Compile & deploy HIG theme
    ./bin/setup-pipeline compile
    ./bin/setup-pipeline deploy
    
    # 5. Launch Firefox
    ./bin/setup-pipeline launch
    ```
    
    ## Architecture
    
    ```
    css/hig/*.css  →  [Compile]  →  css/build/customChrome.css  →  [Deploy]  →  ~/.mozilla/firefox/firefox-themes/customChrome.css  →  Firefox
    ```
    
    See [WHITESUR_INTEGRATION.md](WHITESUR_INTEGRATION.md) for detailed architecture.
    ```
  
  - Create `CONSOLIDATION_REPORT.md`:
    ```markdown
    # Consolidation Report - January 8, 2026
    
    ## Status: ✅ Complete
    
    All 20 tasks completed. Pipeline fully consolidated with zero hardcoded `.mozilla/firefox/` paths in source code.
    
    ### What Changed
    
    1. **WhiteSur Integration (Task 0):** Adopted customChrome.css pattern, created css/hig/ foundation
    2. **Path Consolidation (Tasks 1-5):** All paths in lib/paths.py, modern pathlib.Path usage
    3. **Shell Scripts (Tasks 6-10):** Modernized with shellcheck compliance, idempotent operations
    4. **Python Refactoring (Tasks 11-15):** Dataclasses, async/await, type hints, modern CLI (Typer)
    5. **Tooling (Tasks 16-18):** pyproject.toml, JSON schema validation, CI/CD with GitHub Actions
    6. **Cleanup (Tasks 19-20):** Firefox profile validated, comprehensive documentation
    
    ### Metrics
    
    - **Lines of Code:** ~2,500 (Python) + ~500 (Shell) + ~150 (CSS)
    - **Test Coverage:** N/A (no tests yet, future work)
    - **Linting:** 100% ruff compliant
    - **Type Checking:** 95% mypy compliant (Marionette lacks stubs)
    - **Path Violations:** 0 (validated by CI)
    
    ### Integration Test Results
    
    ```bash
    $ cd ~/development/firefox-aesthetic-pipeline
    $ pkill -9 firefox
    $ ./bin/setup-pipeline compile
    ✓ Compiled 2 files → css/build/customChrome.css
    
    $ ./bin/setup-pipeline deploy
    ✓ Deployed css/build/customChrome.css → ~/.mozilla/firefox/firefox-themes/customChrome.css (3,456 bytes)
    
    $ ./bin/setup-pipeline launch
    ✓ Wayland detected
    ✓ Intel GPU detected
    Firefox PID: 12345
    ✓ Marionette ready on port 2828
    
    # Visual verification in Firefox:
    # - Toolbar: white background, 1px gray border-bottom
    # - Tabs: 36px height, 6px radius, subtle accent on active tab
    # - Buttons: 8px radius, consistent 4-8px padding
    # - No conflicts with WhiteSur base theme
    ```
    
    ### Next Steps
    
    - [ ] Add pytest unit tests for lib/* modules
    - [ ] Implement live CSS hot-reload in browser (without restart)
    - [ ] Add HIG color scheme variants (light/dark/auto)
    - [ ] Create visual regression testing with Playwright
    - [ ] Document contribution guidelines
    
    **Completion Date:** January 8, 2026  
    **Completed By:** Chronos-Forge-Omnibus v12.0
    ```
  
  - Run final integration test:
    ```bash
    #!/bin/bash
    # scripts/integration_test.sh
    set -euo pipefail
    
    cd ~/development/firefox-aesthetic-pipeline
    
    echo "=== Integration Test ==="
    
    # 1. Validate paths
    echo "1. Validating paths..."
    python3 scripts/validate_paths.py || exit 1
    
    # 2. Validate WhiteSur integration
    echo "2. Validating WhiteSur..."
    python3 scripts/validate_installation.py || exit 1
    
    # 3. Compile CSS
    echo "3. Compiling CSS..."
    ./bin/setup-pipeline compile || exit 1
    
    # 4. Verify output
    echo "4. Verifying output..."
    [[ -f css/build/customChrome.css ]] || { echo "ERROR: No output"; exit 1; }
    [[ $(wc -c < css/build/customChrome.css) -gt 100 ]] || { echo "ERROR: Output too small"; exit 1; }
    
    # 5. Deploy (dry-run)
    echo "5. Deploying..."
    ./bin/setup-pipeline deploy || exit 1
    
    # 6. Verify deployment
    echo "6. Verifying deployment..."
    [[ -f ~/.mozilla/firefox/firefox-themes/customChrome.css ]] || { echo "ERROR: Not deployed"; exit 1; }
    
    echo "✓ Integration test PASSED"
    ```

---

## Key Integration Points (UPDATED: WhiteSur + Modern Patterns)

### Python Module Imports (Modern Pattern)

```python
# Standard library (grouped, sorted)
from pathlib import Path
from typing import Optional, Generator, Any
from dataclasses import dataclass, field
from functools import lru_cache
import asyncio
import subprocess
import json

# External packages (with type: ignore for missing stubs)
from marionette_driver.marionette import Marionette  # type: ignore
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import typer

# Local modules (relative imports discouraged, use absolute)
from lib.paths import PIPELINE_ROOT, FIREFOX_PROFILE, FIREFOX_THEMES, CSS_HIG_DIR, CSS_BUILD_DIR
from lib.firefox_control import FirefoxControl
from lib.css_utils import CSSPatch, CSSBuilder
from lib.hig_compiler import compile_hig_css
from lib.theme_manager import deploy_customchrome
```

### Shell Script Pattern (Modern Bash)

```bash
#!/usr/bin/env bash
set -euo pipefail  # Exit on error, undefined vars, pipe failures
IFS=$'\n\t'        # Safe word splitting

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly PIPELINE_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

# Cleanup trap (rollback on failure)
cleanup() {
    local exit_code=$?
    if [[ $exit_code -ne 0 ]]; then
        echo "ERROR: Operation failed, rolling back..." >&2
        # ... restore backups
    fi
    return $exit_code
}

trap cleanup EXIT

main() {
    # All variables quoted: "$VAR" not $VAR
    # Conditionals: [[ ]] not [ ]
    if [[ ! -d "$PIPELINE_ROOT/css/hig" ]]; then
        echo "ERROR: css/hig/ not found" >&2
        exit 1
    fi
    
    # Use Python from lib.paths (no hardcoded .mozilla)
    python3 "$PIPELINE_ROOT/lib/hig_compiler.py"
}

main "$@"
```

### CSS Output Path (WhiteSur Convention)

```python
# Source (HIG foundation)
CSS_HIG_DIR = PIPELINE_ROOT / "css" / "hig"
#   ├── foundation.css  (--hig-* variables, base rules)
#   └── components.css  (toolbar, tabs, buttons, urlbar)

# Compiled (with cascade layers)
CSS_BUILD_DIR = PIPELINE_ROOT / "css" / "build"
#   └── customChrome.css  (@layer foundation {...} @layer components {...})

# Deployed (WhiteSur auto-imports this)
FIREFOX_THEMES = Path.home() / ".mozilla/firefox/firefox-themes"
#   ├── userChrome.css     (WhiteSur base, DO NOT MODIFY)
#   └── customChrome.css   (← OUR HIG PATCHES, auto-imported)
```

### Firefox Profile Operations (Read/Write Deployment Only)

```python
from lib.paths import FIREFOX_PROFILE, FIREFOX_THEMES

# Chrome symlink (verify, do not create if WhiteSur installed correctly)
chrome_link = FIREFOX_PROFILE / "chrome"
assert chrome_link.is_symlink() and chrome_link.resolve() == FIREFOX_THEMES

# Prefs (apply once, with backup)
prefs_js = FIREFOX_PROFILE / "prefs.js"
prefs_js.rename(prefs_js.with_suffix('.js.bak'))  # Backup
apply_firefox_prefs(prefs_js)  # Use lib.prefs_manager

# Cache (clear before runs)
for cache_dir in FIREFOX_PROFILE.glob("*cache*"):
    shutil.rmtree(cache_dir, ignore_errors=True)
```

### CLI Usage (Typer-based)

```bash
cd ~/development/firefox-aesthetic-pipeline

# Compile HIG CSS → customChrome.css
./bin/setup-pipeline compile

# Deploy customChrome.css → firefox-themes/
./bin/setup-pipeline deploy

# Launch Firefox with Marionette + theme
./bin/setup-pipeline launch

# Watch css/hig/ for changes (auto-compile + deploy)
./bin/setup-pipeline watch

# Run N refinement passes
./bin/setup-pipeline refine --passes 50

# Help
./bin/setup-pipeline --help
```

---

## Success Criteria (UPDATED: Modern Standards)

✅ **All 20 tasks complete when:**

1. **Zero hardcoded `.mozilla/firefox/` paths in source code.**
   - Verify: `grep -r "\.mozilla/firefox" ~/development/firefox-aesthetic-pipeline --include="*.py" --include="*.sh" | grep -v "paths.py"` = 0 matches
   - CI: Automated check in `.github/workflows/ci.yml`

2. **All Python imports resolve with type hints.**
   - Test: `python3 -c "from lib.paths import *; from lib.firefox_control import *; from lib.css_utils import *"`
   - mypy: `mypy lib/ src/ --ignore-missing-imports` (0 errors)

3. **WhiteSur integration validated.**
   - Test: `python3 scripts/validate_installation.py` (exits 0)
   - Symlink: `readlink -f ~/.mozilla/firefox/qux6m7zg.default-release/chrome` = `~/.mozilla/firefox/firefox-themes`
   - Files: `ls ~/.mozilla/firefox/firefox-themes/` (userChrome.css, customChrome.css exist)

4. **CSS compilation works end-to-end.**
   - Test: `./bin/setup-pipeline compile` (creates css/build/customChrome.css)
   - Validate: File size > 1KB, contains `@layer foundation`, `@layer components`

5. **Deployment is atomic and idempotent.**
   - Test: `./bin/setup-pipeline deploy` (copies to firefox-themes/)
   - Verify: `sha256sum css/build/customChrome.css ~/.mozilla/firefox/firefox-themes/customChrome.css` (match)
   - Rollback: Backup created at `customChrome.css.bak`

6. **Firefox launches with Marionette + theme.**
   - Test: `./bin/setup-pipeline launch` (Firefox starts, Marionette port 2828 listens)
   - Wait: `timeout 30s bash -c 'while ! nc -z localhost 2828; do sleep 0.5; done'` (success)
   - Visual: Toolbar white, tabs rounded, buttons consistent

7. **Shell scripts are shellcheck-compliant.**
   - Test: `shellcheck src/sh/*.sh` (0 errors)
   - CI: Automated check in pre-commit hooks

8. **Python code is ruff + mypy clean.**
   - Test: `ruff check lib/ src/` (0 violations)
   - Test: `mypy lib/ --ignore-missing-imports` (0 errors)
   - CI: Automated check in `.github/workflows/ci.yml`

9. **Documentation is comprehensive and accurate.**
   - Files: `README.md`, `WHITESUR_INTEGRATION.md`, `CONSOLIDATION_REPORT.md` all exist
   - Content: Quick start, architecture diagrams, API reference, troubleshooting
   - Examples: All code snippets are tested and work

10. **Integration test passes from clean state.**
    - Test: `scripts/integration_test.sh` (exits 0)
    - Steps: Validate paths → Validate WhiteSur → Compile → Deploy → Verify
    - Result: All checkpoints pass, final `echo "✓ Integration test PASSED"`

---

## How to Use This Document (UPDATED: Task 0 + Modern Workflow)

**For new context (AI/human):**
1. Read **Task 0: WhiteSur Integration Finalization** first (prerequisite understanding).
2. Understand WhiteSur's `customChrome.css` pattern (non-destructive, auto-imported).
3. Review the directory structure (css/hig/ → css/build/ → firefox-themes/).
4. Work through tasks 1-20 in order, referring to web research insights.
5. Test after each phase using success criteria checkpoints.
6. Update `CONSOLIDATION_REPORT.md` as you complete tasks.

**Running a task:**
```bash
cd ~/development/firefox-aesthetic-pipeline

# Read task description + web research insights
# Understand the "Modern Pattern" code examples
# Implement changes using provided patterns
# Test using verification commands
# Mark [x] when complete
```

**Testing as you go:**
```bash
# After Phase 1 (Paths):
python3 -c "from lib.paths import *; print('✓ Paths OK')"
grep -r "\.mozilla/firefox" lib/ src/ --include="*.py" | grep -v "paths.py" | wc -l  # Should be 0

# After Phase 2 (Shell):
shellcheck src/sh/*.sh
./bin/setup-pipeline --help  # Should show CLI help

# After Phase 3 (Python):
mypy lib/ --ignore-missing-imports
ruff check lib/ src/

# After Phase 4 (Config):
python3 scripts/validate_installation.py

# After Phase 5 (Cleanup):
scripts/integration_test.sh  # Final end-to-end test
```

---

## Notes & References (WEB-INFORMED)

### Firefox CSS Community
- **GitHub Topics:** [firefox-css](https://github.com/topics/firefox-css) - 136 projects, ShyFox, Firefox-UI-Fix, ArcWTF popular
- **Themes:** ShyFox (minimalist), WaveFox (manual customization), FF-ULTIMA (extensive options)
- **Best Practices:** Use `@layer` for organization, modular CSS in parts/, avoid `!important` escalation

### CSS Cascade Layers
- **MDN Reference:** [@layer](https://developer.mozilla.org/en-US/docs/Web/CSS/@layer) - Priority: unlayered > utilities > components > defaults
- **CSS-Tricks Guide:** [Cascade Layers](https://css-tricks.com/cascade-layers/) - Eliminates specificity wars, third-party integration
- **Key Insight:** `!important` reverses layer order (lower layers win), use sparingly

### Apple HIG Principles
- **Design:** Hierarchy, Harmony, Consistency
- **Typography:** -apple-system, SF Pro, system-ui fallbacks
- **Spacing:** 8px base unit (4px, 8px, 12px, 16px, 24px, 32px)
- **Colors:** #007AFF (accent), 4.5:1 contrast minimum, grayscale hierarchy
- **Radii:** 4px (small), 6px (medium), 8px (large), 12px (extra-large)
- **Touch Targets:** 44pt minimum (translates to ~36px in desktop CSS)

### Modern Python Patterns
- **Type Hints:** PEP 484, 585, 604 - Use `dict[str, Any]`, `Optional[Path]`, `list[CSSPatch]`
- **Dataclasses:** PEP 557 - Replace boilerplate `__init__`, add `field()` for defaults
- **pathlib:** Use `/` operator for joining, `.exists()`, `.mkdir(parents=True, exist_ok=True)`
- **async/await:** `asyncio.run()`, `asyncio.gather()`, `asyncio.to_thread()` for I/O

### Modern Shell Patterns
- **Safety:** `set -euo pipefail`, quote all vars `"$VAR"`, use `[[ ]]` conditionals
- **Cleanup:** `trap cleanup EXIT`, restore backups on failure
- **Idempotency:** `ln -sfn` (force symlink), `mkdir -p` (no error if exists)
- **Validation:** `shellcheck` for static analysis, exit codes for success/failure

### WhiteSur Theme
- **Installation:** `~/.mozilla/firefox/firefox-themes/` (NOT in profile)
- **Modification API:** `customChrome.css` (auto-imported by userChrome.css)
- **Structure:** Modular (parts/, colors/), preserves base theme on updates
- **Profile Link:** `~/.mozilla/firefox/PROFILE/chrome` → symlink to firefox-themes/

---

**Last Updated:** January 8, 2026 (Version 2.0 - Web-Informed, Cutting-Edge)  
**Maintainer:** firefox-aesthetic-pipeline consolidation team  
**Research Sources:** 18 web references (Firefox CSS community, CSS Cascade Layers, Apple HIG, Modern Python/Shell patterns)
