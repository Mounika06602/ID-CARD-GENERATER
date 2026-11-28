import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.routes.api import router as api_router
from app.core.logger import logger

app = FastAPI(
    title="ID Card Generator API",
    description="REST API for uploading employee photos and generating ID cards",
    version="1.0.0"
)

# Add CORS middleware to allow cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], #Allow all origins
    allow_credentials=True, #Allow credentials
    allow_methods=["*"],  #Allow all methods
    allow_headers=["*"], #Allow all headers
)

# Serve generated ID cards from the output folder
os.makedirs("output", exist_ok=True)
app.mount("/output", StaticFiles(directory="output"), name="output")

# Serve template assets for client-side live draft preview
if os.path.isdir("assets"):
    app.mount("/assets", StaticFiles(directory="assets"), name="assets")

# Include the API router
app.include_router(api_router)
logger.info("FastAPI application initialized and API routes loaded.")

# Serve the web frontend at root if present
if os.path.isdir("frontend"):
    app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting Uvicorn server...")
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
