from fastapi import APIRouter, HTTPException
from typing import Optional
from ... import ProfileManager, PrefsManager, toggle_prefs
from ..models import PrefsRequest

router = APIRouter(prefix="/prefs", tags=["Preferences"])

@router.post("/apply")
async def apply_prefs(request: PrefsRequest, profile_name: Optional[str] = None):
    """Apply specific preferences"""
    profile = ProfileManager.find_profile(profile_name)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    PrefsManager.apply_prefs(profile, request.label, request.prefs)
    return {"status": "ok", "label": request.label}

@router.post("/preset/{preset}")
async def toggle_preset(preset: str, profile_name: Optional[str] = None):
    """Toggle preset (performance, safe, wayland)"""
    profile = ProfileManager.find_profile(profile_name)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    try:
        toggle_prefs(profile, preset)
        return {"status": "ok", "preset": preset}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/reset-stability")
async def reset_stability_prefs(profile_name: Optional[str] = None):
    """Reset forced graphics prefs that cause Cluster A crashes"""
    profile = ProfileManager.find_profile(profile_name)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    PrefsManager.reset_stability_prefs(profile)
    return {"status": "ok", "message": "Forced graphics overrides removed to stabilize Cluster A issues"}

@router.post("/nvidia-wayland")
async def enable_nvidia_wayland(profile_name: Optional[str] = None):
    """Apply NVIDIA-specific Wayland optimizations"""
    profile = ProfileManager.find_profile(profile_name)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    PrefsManager.enable_wayland_nvidia(profile)
    return {"status": "ok"}
