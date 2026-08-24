"""
app/api/v1/endpoints/hello.py
-----------------------------
API endpoint for the welcome/health-check functionality.
"""
from fastapi import APIRouter, status

hello_router = APIRouter()

# Endpoints:
@hello_router.get("/", status_code=status.HTTP_200_OK)
async def welcome():
  """ Welcome endpoint — confirms the API is live. """
  return {
    "message": "Welcome to the API!",
    "status": "running",
    "version": "1.0.0",
  }