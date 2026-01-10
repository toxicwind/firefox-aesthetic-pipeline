from fastapi import APIRouter, HTTPException
from ... import SettingsManager
from ..models import ModeRequest
import platform
import subprocess

router = APIRouter(tags=["System"])

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "version": "13.0.0-modular"}

@router.get("/info")
async def get_hardware_info():
    """Detect GPU and CPU info"""
    info = {
        "os": platform.system(),
        "release": platform.release(),
        "machine": platform.machine(),
        "gpu": "Unknown"
    }
    
    try:
        if platform.system() == "Linux":
            gpu_res = subprocess.run(["lspci"], capture_output=True, text=True)
            if "NVIDIA" in gpu_res.stdout:
                info["gpu"] = "NVIDIA"
            elif "AMD" in gpu_res.stdout:
                info["gpu"] = "AMD"
            elif "Intel" in gpu_res.stdout:
                info["gpu"] = "Intel"
    except Exception:
        pass
        
    return info

@router.post("/mode")
async def set_shell_mode(request: ModeRequest):
    """Update AIS_SHELL_MODE in settings.json"""
    success = SettingsManager.set_shell_mode(request.mode)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to update settings.json")
    return {"status": "ok", "mode": request.mode}
