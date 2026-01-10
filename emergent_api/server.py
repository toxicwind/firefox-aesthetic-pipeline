"""FastAPI REST Server - Modular Edition
Orchestrates the Firefox Aesthetic Pipeline via domain-specific routers.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.routers import system, profile, prefs, test

app = FastAPI(
    title="Firefox Aesthetic Pipeline API",
    description="Modularized API for stable Firefox aesthetics and automation",
    version="13.0.0-modular"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(system.router, prefix="/api/v1/system")
app.include_router(profile.router, prefix="/api/v1/profile")
app.include_router(prefs.router, prefix="/api/v1/prefs")
app.include_router(test.router, prefix="/api/v1/test")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
