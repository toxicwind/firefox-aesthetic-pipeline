from fastapi import APIRouter, HTTPException
from typing import Optional
from ... import TestOrchestrator, BruteforceRunner, ProfileManager
from ..models import TestRequest

router = APIRouter(prefix="/tests", tags=["Testing"])

@router.post("/run")
async def run_test(request: TestRequest, profile_name: Optional[str] = None):
    """Run E2E or bruteforce tests with pre-stability check"""
    profile = ProfileManager.find_profile(profile_name)
    
    # Pre-test stability check (Cluster A fix)
    TestOrchestrator.pre_test_stability_check(profile)
    
    if request.test_type == "bruteforce":
        if not profile:
             raise HTTPException(status_code=400, detail="Profile required for bruteforce")
        # In actual implementation, we might start a background task
        BruteforceRunner.run_variant_sweep(profile)
        return {"status": "started", "info": "Bruteforce sweep initiated"}
    elif request.test_type == "playwright":
        TestOrchestrator.run_playwright_e2e()
        return {"status": "ok", "test": "playwright"}
    else:
        TestOrchestrator.run_dual_monitor_test()
        return {"status": "ok", "test": "dual_monitor"}
