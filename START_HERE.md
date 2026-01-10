# Quick Start: Firefox Aesthetic Pipeline Consolidation

This workspace has been consolidated with a **standalone 20-task consolidation prompt** in `CONSOLIDATION_TASKS.md`.

## What's Ready

✅ **CONSOLIDATION_TASKS.md** (13KB)
- 20 actionable tasks organized in 5 phases
- Self-contained (no external context needed)
- Can be given to any model/human without additional setup
- Includes success criteria and integration points

✅ **Directory Structure**
- All Python modules organized in `lib/` and `src/python/`
- Theme files in `pipeline/themes/whitesur/`
- All critical code from `chronos/` integrated

✅ **Core Modules**
- `lib/paths.py` - Central path definitions (PIPELINE_ROOT, FIREFOX_PROFILE, etc.)
- `lib/firefox_control.py` - Firefox process & theme management
- `lib/css_utils.py` - CSS patch generation & compilation

## How to Use This Prompt

**In a fresh context (new model/workspace):**

1. **Read `CONSOLIDATION_TASKS.md` first** - it's self-contained and explains everything
2. Follow the 20 tasks in order (5 phases)
3. Mark tasks complete as you go
4. Run the verification steps to confirm integration

**From command line:**
```bash
cd ~/development/firefox-aesthetic-pipeline
# Review the complete task list:
cat CONSOLIDATION_TASKS.md

# Or jump to a specific section:
grep -A 10 "Phase 1:" CONSOLIDATION_TASKS.md
grep -A 10 "Phase 2:" CONSOLIDATION_TASKS.md
# etc.
```

## Key Constraints (in CONSOLIDATION_TASKS.md)

- **Zero hardcoded `~/.mozilla/firefox/` paths in source code**
  - Verified by: `grep -r "\.mozilla/firefox" ~/development/firefox-aesthetic-pipeline --include="*.py" --include="*.sh"` (should be 0)

- **All paths imported from `lib/paths.py`**
  - Every script in `src/python/` should: `from lib.paths import PIPELINE_ROOT, FIREFOX_PROFILE, ...`

- **Firefox profile is deployment target only**
  - No source files stored there
  - Only symlinks, prefs, cache (which gets cleared)

- **All generated artifacts in pipeline**
  - CSS → `pipeline/css/build/`
  - Theme → `pipeline/themes/whitesur/userChrome.css`
  - Logs → `pipeline/logs/` (if created)

## What Happens Next

Once all 20 tasks are complete:

1. **Unified entry point** - `bin/setup-pipeline` runs the entire workflow
2. **No external state** - everything is self-contained in the pipeline
3. **Reproducible** - same command always produces same result
4. **Maintainable** - clear directory structure, consistent paths

## Files

- **CONSOLIDATION_TASKS.md** - The 20-task prompt (standalone, give to any model)
- **CONSOLIDATION_REPORT.md** - (to be created) Final checklist of completed tasks

---

**Status:** Consolidation structure ready, tasks defined  
**Next:** Execute 20 tasks from CONSOLIDATION_TASKS.md
