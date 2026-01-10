# ASYNC MIGRATION AUDIT — CHRONOS EMERGENCY PATCH v13.1

**Initiated:** 2026-01-09T00:00:00Z  
**Status:** CRITICAL — Firefox crash correlated with sync/async mismatch  
**MozCrashReason:** `ElementAt(aIndex = 0, aLength = 0)` — index violation from race condition

---

## THREAT MATRIX

### Critical Synchronous Blockers (MUST PATCH)

1. **`autonomous_mutation_loop.py`** — ALL subprocess calls blocking
   - `inject_css()` → subprocess.run (BLOCKS)
   - `capture_screenshot()` → subprocess.run (BLOCKS)
   - `compute_diff()` → subprocess.run (BLOCKS)
   - `check_new_minidumps()` → os.listdir (BLOCKS I/O)

2. **`firefox_launcher.py`** 
   - `kill_all_firefox()` → subprocess.run (BLOCKS)
   - `launch_firefox()` → subprocess.Popen without async wrapper

3. **`capture.py`**
   - `run_cmd()` → subprocess.run (BLOCKS)
   - `capture_monitor()` → subprocess.run (BLOCKS)
   - `stitch_horizontal()` → subprocess.run (BLOCKS)

4. **`window_manager.py`**
   - `run_cmd()` → subprocess.run (BLOCKS)
   - `get_windows()` → subprocess.run (BLOCKS)

5. **`driver.py` (Marionette)**
   - `inject_css()` → synchronous marionette client
   - `screenshot()` → synchronous marionette client

---

## ASYNC MIGRATION STRATEGY

### Phase 1: Core Infrastructure (IMMEDIATE)
- [x] Create `async_patches/` directory
- [ ] Wrap subprocess calls with `asyncio.create_subprocess_exec()`
- [ ] Convert file I/O to `aiofiles`
- [ ] Wrap Marionette client in async executor pool

### Phase 2: Critical Path Conversion
- [ ] `autonomous_mutation_loop.py` → full async/await
- [ ] `firefox_launcher.py` → async launch/kill
- [ ] `capture.py` → async capture pipeline
- [ ] `window_manager.py` → async X11/Wayland calls

### Phase 3: Integration
- [ ] Update `emergent_api/` FastAPI endpoints to use async ops
- [ ] Convert `./fx` CLI to async click commands
- [ ] Add asyncio event loop to all entry points

---

## TECHNICAL DEBT IDENTIFIED

**Subprocess Pattern (SYNC):**
```python
subprocess.run(['command'], capture_output=True)  # BLOCKS EVENT LOOP
```

**Correct Pattern (ASYNC):**
```python
proc = await asyncio.create_subprocess_exec(
    'command',
    stdout=asyncio.subprocess.PIPE,
    stderr=asyncio.subprocess.PIPE
)
stdout, stderr = await proc.communicate()
```

**File I/O Pattern (SYNC):**
```python
with open('file.txt', 'r') as f:  # BLOCKS
    data = f.read()
```

**Correct Pattern (ASYNC):**
```python
async with aiofiles.open('file.txt', 'r') as f:
    data = await f.read()
```

---

## FIREFOX CRASH CORRELATION

Your crash shows:
- `GraphicsNumActiveRenderers: 4` — multiple render threads
- `EventLoopNestingLevel: 1` — nested event loop (BAD)
- `WR! WR+` — WebRender forced but unstable
- `GpuSandboxLevel: 0` — GPU sandbox disabled (NVIDIA driver issue)

**Root Cause:** Synchronous Python operations block Firefox IPC channels → compositor thread starvation → array index out of bounds when render queue is empty but code expects elements.

**Fix:** Convert ALL Firefox interactions to async to prevent blocking compositor threads.

---

## NEXT ACTIONS

1. **Generate async patcher script** → automated conversion tool
2. **Apply patches to critical path** → mutation_loop, launcher, capture
3. **Add async wrappers** → for third-party sync libraries (marionette)
4. **Stress test** → run mutation loop at 100% async with crash monitoring

---

**END AUDIT**
