# FIREFOX AESTHETIC PIPELINE - 2026 OPINIONATED ARCHITECTURE

**ZERO SHELL SCRIPTS. PYTHON + TYPESCRIPT ONLY.**

## TECHNOLOGY STACK (NON-NEGOTIABLE)

### Backend: Python 3.12+
- **FastAPI** (0.115+): REST API + WebSocket for live CSS sync
- **Playwright** (1.41+): Firefox Marionette control
- **watchdog**: File system monitoring
- **pathlib**: All path operations
- **asyncio**: Concurrent CSS compilation
- **Typer**: CLI interface (optional, FastAPI preferred)

### Frontend: TypeScript 5.7+ / Bun 1.2+
- **Bun**: Runtime (3x faster than Node.js)
- **TypeScript**: Strict mode, no `any`
- **WebSocket**: Live CSS hot-reload
- **Dashboard**: Real-time Firefox state monitoring

### CSS: Modern Cascade Layers
- **@layer foundation**: HIG variables
- **@layer components**: Widget overrides
- **@layer utilities**: Glass effects

---

## DIRECTORY STRUCTURE

```
firefox-aesthetic-pipeline/
├── src/
│   ├── backend/           # Python FastAPI (replaces python/)
│   │   ├── api/
│   │   │   ├── main.py           # FastAPI app
│   │   │   ├── firefox.py        # /api/firefox/start, /stop, /reload
│   │   │   ├── css.py            # /api/css/compile, /deploy
│   │   │   └── websocket.py      # /ws/live-preview
│   │   ├── core/
│   │   │   ├── firefox_control.py  # Marionette + subprocess
│   │   │   ├── css_compiler.py     # HIG → build pipeline
│   │   │   ├── theme_deployer.py   # customChrome.css injection
│   │   │   └── monitors.py         # GPU/compositor metrics
│   │   └── utils/
│   │       ├── paths.py
│   │       └── config.py
│   │
│   ├── frontend/          # TypeScript dashboard (replaces typescript/)
│   │   ├── html/
│   │   │   ├── index.html          # Main dashboard
│   │   │   ├── glass_test.html     # Live CSS preview
│   │   │   └── wayland_verify.html # System diagnostics
│   │   ├── ts/
│   │   │   ├── main.ts             # Dashboard controller
│   │   │   ├── firefox_client.ts   # API wrapper
│   │   │   └── live_preview.ts     # WebSocket client
│   │   └── css/
│   │       └── dashboard.css       # UI styles
│   │
│   └── css/               # Theme source (unchanged)
│       ├── hig/
│       │   ├── foundation.css
│       │   └── components.css
│       └── build/         # Compiled output
│
├── lib/                   # Shared Python utilities
│   ├── paths.py
│   ├── firefox_control.py
│   └── css_utils.py
│
├── tests/
│   ├── test_api.py
│   ├── test_firefox_control.py
│   └── test_css_compiler.py
│
├── pyproject.toml         # Python deps + build
├── package.json           # Bun deps + TypeScript
└── bun.lockb              # Lockfile (NOT package-lock.json)
```

---

## ELIMINATED SHELL SCRIPTS → PYTHON/TYPESCRIPT EQUIVALENTS

### ❌ DELETED: All .sh files (16 total)

| **Old Shell Script**              | **New Implementation**                          |
|-----------------------------------|-------------------------------------------------|
| `deploy.sh`                       | `python -m src.backend.api.css deploy`          |
| `enable_marionette.sh`            | `python -m src.backend.core.firefox_control enable-marionette` |
| `firefox-launch-*.sh`             | `python -m src.backend.core.firefox_control launch --wayland --no-vaapi` |
| `apply_ive_css.sh`                | `curl -X POST http://localhost:8000/api/css/compile` |
| `whitesur_bruteforce.sh`          | `python -m src.backend.api.css deploy --force-reload` |
| `diagnose_firefox.sh`             | Dashboard: `http://localhost:3000/diagnostics` |
| `install_addons.sh`               | `python -m src.backend.core.firefox_control install-addon <xpi>` |
| `toggle_prefs.sh`                 | `curl -X PATCH http://localhost:8000/api/firefox/prefs` |
| `revert_theme.sh`                 | `python -m src.backend.api.css reset` |
| `test.sh`, `run_e2e.sh`           | `pytest tests/` or `bun test` |

**ALL automation is now Python (`subprocess`, `asyncio`) or TypeScript (Bun runtime).**

---

## API ENDPOINTS (FastAPI)

### **Firefox Control** (`/api/firefox`)

```http
POST   /api/firefox/start          # Launch Firefox with Wayland/VAAPI flags
POST   /api/firefox/stop           # Kill Firefox gracefully
POST   /api/firefox/reload         # Restart with hot CSS reload
PATCH  /api/firefox/prefs          # Update about:config (Marionette)
POST   /api/firefox/install-addon  # Install .xpi via Marionette
GET    /api/firefox/status         # PID, compositor, GPU state
```

### **CSS Pipeline** (`/api/css`)

```http
POST   /api/css/compile            # HIG → build/userChrome.css
POST   /api/css/deploy             # Copy to firefox-themes/customChrome.css
POST   /api/css/deploy-live        # Deploy + reload Firefox
DELETE /api/css/reset              # Revert to WhiteSur default
GET    /api/css/build-status       # Compilation errors, warnings
```

### **Live Preview** (`/ws`)

```http
WS     /ws/live-preview            # Hot-reload CSS changes via WebSocket
```

---

## DEVELOPER WORKFLOWS

### 1. Start Backend (FastAPI)

```bash
cd ~/development/firefox-aesthetic-pipeline
python -m uvicorn src.backend.api.main:app --reload --port 8000
```

### 2. Start Dashboard (Bun)

```bash
cd ~/development/firefox-aesthetic-pipeline
bun run src/frontend/ts/main.ts
# Dashboard: http://localhost:3000
```

### 3. Watch + Hot-Reload CSS

```bash
# Backend auto-watches css/hig/, compiles on change, pushes via WebSocket
python -m src.backend.api.css watch
```

### 4. Deploy Theme

```bash
# Via CLI
python -m src.backend.api.css deploy --reload-firefox

# Via Dashboard
curl -X POST http://localhost:8000/api/css/deploy-live
```

---

## WHITESUR INTEGRATION

**WhiteSur Install Location**: `~/.mozilla/firefox/firefox-themes/`

**Modification Hook**: `customChrome.css` (auto-imported by `userChrome.css`)

**Pipeline Deployment**:
```python
# src/backend/core/theme_deployer.py
async def deploy():
    compiled = CSS_BUILD_DIR / "userChrome.css"
    target = FIREFOX_THEMES / "customChrome.css"
    shutil.copy(compiled, target)
    
    # Hot-reload via Marionette
    await firefox_control.reload_stylesheets()
```

---

## TESTING

### Python Tests (pytest)

```bash
pytest tests/ -v --cov=src/backend
```

### TypeScript Tests (Bun)

```bash
bun test
```

### Visual Regression (Playwright)

```python
# tests/test_visual.py
async def test_glass_effect():
    await firefox_control.launch()
    await css_compiler.deploy()
    screenshot = await playwright.screenshot("chrome://browser/content/browser.xhtml")
    assert pixelmatch(screenshot, baseline) < 0.01  # 1% diff threshold
```

---

## MIGRATION PLAN (CONSOLIDATION_TASKS.md REPLACEMENT)

### Phase 1: Python Backend (FastAPI)
1. Move `src/python/*.py` → `src/backend/core/`
2. Create `src/backend/api/main.py` (FastAPI app)
3. Implement `/api/firefox/*` endpoints
4. Implement `/api/css/*` endpoints
5. Delete all `src/*.sh` scripts

### Phase 2: TypeScript Dashboard
1. Move `src/typescript/dashboard/*.ts` → `src/frontend/ts/`
2. Move `~/test*.html` → `src/frontend/html/index.html`
3. Create `src/frontend/ts/firefox_client.ts` (API wrapper)
4. Add WebSocket live-preview client

### Phase 3: CSS Pipeline
1. Keep `css/hig/` as-is (foundation.css, components.css)
2. Update `css_compiler.py` to use cascade layers
3. Deploy to `~/.mozilla/firefox/firefox-themes/customChrome.css`

### Phase 4: DevOps
1. Add `pyproject.toml` (FastAPI, playwright, watchdog)
2. Update `package.json` (Bun, TypeScript 5.7)
3. GitHub Actions: `pytest` + `bun test` + visual regression

---

## CUTTING-EDGE FEATURES (2026 STATE-OF-THE-ART)

### 1. **GPU-Accelerated CSS Compilation**
- Use **SASS with GPU backend** (experimental)
- Compile 100+ CSS files in <50ms

### 2. **AI-Assisted Theme Mutations**
- `src/backend/core/ai_mutator.py`: GPT-4o generates CSS variants
- User prompt: "Make tabs more translucent" → CSS diff → apply

### 3. **Distributed Tracing** (OpenTelemetry)
- Trace CSS compile → deploy → Firefox reload latency
- Metrics: p50, p99, bottleneck detection

### 4. **Container-Based Firefox Isolation**
- Launch Firefox in Podman container
- Zero host pollution, reproducible environment

### 5. **WebGPU Shader Previews**
- Dashboard shows live GLSL shaders for glass effects
- Edit shader → preview in dashboard → deploy to Firefox

---

## DEPENDENCY MANIFEST

### Python (`pyproject.toml`)

```toml
[project]
name = "firefox-aesthetic-pipeline"
version = "2.0.0"
requires-python = ">=3.12"
dependencies = [
    "fastapi[standard]>=0.115.0",
    "playwright>=1.41.0",
    "watchdog>=5.0.0",
    "pillow>=11.0.0",
    "aiofiles>=24.1.0",
]

[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"
```

### TypeScript (`package.json`)

```json
{
  "type": "module",
  "dependencies": {
    "@fastify/websocket": "^11.0.1",
    "chokidar": "^4.0.3"
  },
  "devDependencies": {
    "@types/bun": "^1.2.0",
    "typescript": "^5.7.3"
  },
  "engines": {
    "bun": ">=1.2.0"
  }
}
```

---

## DEVELOPMENT COMMANDS

```bash
# Backend
python -m uvicorn src.backend.api.main:app --reload

# Frontend
bun run src/frontend/ts/main.ts

# Deploy CSS
curl -X POST http://localhost:8000/api/css/deploy-live

# Launch Firefox
curl -X POST http://localhost:8000/api/firefox/start \
  -H "Content-Type: application/json" \
  -d '{"wayland": true, "vaapi": false}'

# Test everything
pytest tests/ && bun test
```

---

**STATUS**: Ready for implementation. Zero shell scripts. Pure Python + TypeScript stack.
