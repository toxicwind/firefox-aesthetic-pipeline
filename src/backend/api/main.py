"""
FastAPI Backend - Firefox Aesthetic Pipeline
Zero shell scripts. Pure Python + WebSocket live updates.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
import asyncio
from pathlib import Path

# Import core modules
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.core.firefox_control import FirefoxController
from backend.core.css_compiler import CSSCompiler
from backend.core.theme_deployer import ThemeDeployer
from backend.core.monitors import SystemMonitor

app = FastAPI(
    title="Firefox Aesthetic Pipeline API",
    version="2.0.0",
    description="Cutting-edge 2026 Firefox theme automation - NO SHELL SCRIPTS"
)

# CORS for dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Singletons
firefox = FirefoxController()
css = CSSCompiler()
deployer = ThemeDeployer()
monitor = SystemMonitor()

# WebSocket clients for live CSS updates
websocket_clients: set[WebSocket] = set()


# ============================================================================
# MODELS
# ============================================================================

class FirefoxLaunchRequest(BaseModel):
    wayland: bool = True
    vaapi: bool = False
    marionette: bool = True
    custom_args: Optional[list[str]] = None


class CSSDeployRequest(BaseModel):
    reload_firefox: bool = True
    force: bool = False


class PrefUpdate(BaseModel):
    key: str
    value: str | int | bool
    user_prefs: bool = True


# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.get("/")
async def root():
    return {
        "status": "operational",
        "version": "2.0.0",
        "architecture": "FastAPI + Bun + Zero Shell Scripts",
        "endpoints": {
            "firefox": "/api/firefox/*",
            "css": "/api/css/*",
            "system": "/api/system/*",
            "websocket": "/ws/live-preview"
        }
    }


# ============================================================================
# FIREFOX CONTROL
# ============================================================================

@app.post("/api/firefox/start")
async def start_firefox(req: FirefoxLaunchRequest):
    """Launch Firefox with specified flags (replaces firefox-launch-*.sh)"""
    try:
        pid = await firefox.launch(
            wayland=req.wayland,
            vaapi=req.vaapi,
            marionette=req.marionette,
            custom_args=req.custom_args or []
        )
        return {"status": "started", "pid": pid, "wayland": req.wayland}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/firefox/stop")
async def stop_firefox():
    """Kill Firefox gracefully"""
    try:
        await firefox.stop()
        return {"status": "stopped"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/firefox/reload")
async def reload_firefox():
    """Restart Firefox (for CSS hot-reload)"""
    try:
        await firefox.restart()
        return {"status": "reloaded"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/firefox/status")
async def firefox_status():
    """Get current Firefox state"""
    return await firefox.get_status()


@app.patch("/api/firefox/prefs")
async def update_prefs(pref: PrefUpdate):
    """Update about:config (replaces toggle_prefs.sh)"""
    try:
        await firefox.set_pref(pref.key, pref.value, user_prefs=pref.user_prefs)
        return {"status": "updated", "pref": pref.key, "value": pref.value}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/firefox/install-addon")
async def install_addon(xpi_path: str):
    """Install Firefox addon (replaces install_addons.sh)"""
    try:
        addon_id = await firefox.install_addon(xpi_path)
        return {"status": "installed", "addon_id": addon_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# CSS PIPELINE
# ============================================================================

@app.post("/api/css/compile")
async def compile_css():
    """Compile css/hig/ → css/build/userChrome.css"""
    try:
        result = await css.compile()
        return {
            "status": "compiled",
            "output": str(result["output_file"]),
            "duration_ms": result["duration_ms"],
            "warnings": result.get("warnings", [])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/css/deploy")
async def deploy_css(req: CSSDeployRequest):
    """Deploy to firefox-themes/customChrome.css (replaces deploy.sh)"""
    try:
        await deployer.deploy(force=req.force)
        
        if req.reload_firefox:
            await firefox.reload_stylesheets()
        
        # Notify WebSocket clients
        await broadcast_css_update()
        
        return {"status": "deployed", "reloaded": req.reload_firefox}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/css/deploy-live")
async def deploy_css_live():
    """Compile + Deploy + Reload (replaces apply_ive_css.sh)"""
    try:
        # Compile
        compile_result = await css.compile()
        
        # Deploy
        await deployer.deploy(force=False)
        
        # Hot-reload Firefox
        await firefox.reload_stylesheets()
        
        # Notify dashboard
        await broadcast_css_update()
        
        return {
            "status": "live",
            "compiled_ms": compile_result["duration_ms"],
            "warnings": compile_result.get("warnings", [])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/css/reset")
async def reset_css():
    """Revert to WhiteSur default (replaces revert_theme.sh)"""
    try:
        await deployer.reset()
        await firefox.reload_stylesheets()
        return {"status": "reset"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/css/build-status")
async def css_build_status():
    """Get last compilation errors/warnings"""
    return await css.get_build_status()


# ============================================================================
# SYSTEM MONITORING
# ============================================================================

@app.get("/api/system/diagnostics")
async def system_diagnostics():
    """System health (replaces diagnose_firefox.sh)"""
    return await monitor.get_diagnostics()


@app.get("/api/system/gpu")
async def gpu_status():
    """GPU/compositor metrics"""
    return await monitor.get_gpu_status()


# ============================================================================
# WEBSOCKET LIVE PREVIEW
# ============================================================================

@app.websocket("/ws/live-preview")
async def websocket_live_preview(websocket: WebSocket):
    """Live CSS hot-reload via WebSocket"""
    await websocket.accept()
    websocket_clients.add(websocket)
    
    try:
        while True:
            # Keep connection alive
            data = await websocket.receive_text()
            
            if data == "ping":
                await websocket.send_json({"type": "pong"})
    
    except WebSocketDisconnect:
        websocket_clients.remove(websocket)


async def broadcast_css_update():
    """Notify all connected dashboards of CSS update"""
    dead_clients = set()
    
    for client in websocket_clients:
        try:
            await client.send_json({
                "type": "css_updated",
                "timestamp": asyncio.get_event_loop().time()
            })
        except:
            dead_clients.add(client)
    
    # Clean up dead connections
    websocket_clients.difference_update(dead_clients)


# ============================================================================
# FILE WATCHER (auto-compile on css/hig/ changes)
# ============================================================================

@app.on_event("startup")
async def start_watcher():
    """Watch css/hig/ and auto-compile + broadcast"""
    asyncio.create_task(css.watch_and_compile(callback=broadcast_css_update))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
