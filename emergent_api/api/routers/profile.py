from fastapi import APIRouter, HTTPException
from typing import Optional, List
from ... import ProfileManager, diagnose_firefox
from ..models import ProfileResponse, DiagnosticsResponse

router = APIRouter(prefix="/profiles", tags=["Profiles"])

@router.get("/", response_model=List[ProfileResponse])
async def get_profiles():
    """Get all Firefox profiles"""
    profiles = ProfileManager.get_all_profiles()
    return [
        ProfileResponse(
            path=str(p.path),
            name=p.name,
            is_default=p.is_default
        ) for p in profiles
    ]

@router.get("/diagnostics", response_model=DiagnosticsResponse)
async def get_diagnostics(profile_name: Optional[str] = None):
    """Run system diagnostics"""
    profile = ProfileManager.find_profile(profile_name)
    res = diagnose_firefox(profile)
    if res["status"] == "error":
        raise HTTPException(status_code=404, detail=res["message"])
    return res
