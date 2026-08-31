""" 
app/main.py
-----------
Main application file for the FastAPI project.
Purpose of this file:
- Initialize the FastAPI app,
- Set up configurations,
- Include API routers,
- Define the root endpoint, 
- Integrate the lifespan context manager for startup and shutdown logic.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.lifespan import app_lifespan

# Create the FastAPI application instance with lifespan context manager
app = FastAPI(
    title=settings.PROJECT_NAME,
    description=settings.DESCRIPTION,
    version="1.0.0",
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc",
    lifespan=app_lifespan,
    debug=settings.DEBUG,
)

# CORS middleware configuration
app.add_middleware(
  CORSMiddleware,
  allow_origins=["*"],
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
)

# Root endpoint for basic health check
@app.get("/")
async def root():
    return {
        "message": "If you see this, the API is working!",
        "status": "running"
}

# Import API routers
from app.api.v1.endpoints.hello import router as hello_router
from app.api.v1.endpoints.users import router as users_router
from app.api.v1.endpoints.auth import router as auth_router

# Include API routers with prefixes
app.include_router(hello_router)
app.include_router(users_router)
app.include_router(auth_router)