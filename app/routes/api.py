import os
import shutil
import uuid
import threading
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pydantic import BaseModel, Field
from fastapi.responses import JSONResponse
from app.generate_id import generate_id
from app.core.exceptions import QualityCheckError, ImageProcessingError
from app.core.logger import logger

router = APIRouter()

TEMP_DIR = "temp_uploads"
OUTPUT_DIR = "output"
os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


@router.get("/api/health")
def health_check():
    """Lightweight health check for the frontend studio."""
    return {"status": "ok"}


@router.get("/api/cards")
def list_generated_cards(limit: int = 24):
    """List recently generated ID cards in the output directory."""
    if not os.path.exists(OUTPUT_DIR):
        return {"cards": []}

    entries = []
    for name in os.listdir(OUTPUT_DIR):
        if name.lower().endswith((".jpg", ".jpeg", ".png")):
            full_path = os.path.join(OUTPUT_DIR, name)
            entries.append((os.path.getmtime(full_path), name))

    entries.sort(key=lambda item: item[0], reverse=True)
    cards = [
        {"filename": name, "url": f"/output/{name}"}
        for _, name in entries[:max(1, min(limit, 100))]
    ]
    return {"cards": cards}

# Lock to prevent multiple heavy AI tasks from executing simultaneously 
# and crashing the server due to OOM or race conditions.
generate_lock = threading.Lock()

@router.post("/api/upload")
def create_id_card(
    photo: UploadFile = File(...),
    employee_name: str = Form(None),
    role: str = Form(None),
    employee_id: str = Form(None)
):
    """
    Endpoint for uploading an image directly (multipart/form-data).
    """
    session_id = str(uuid.uuid4())
    portrait_path = os.path.join(TEMP_DIR, f"{session_id}_portrait_{photo.filename}")
    template_path = "assets/Template.jpg"
    
    if not os.path.exists(template_path):
        raise HTTPException(status_code=500, detail="Template not found.")
        
    safe_name = employee_name.strip().replace(" ", "_") if employee_name else session_id
    output_path = os.path.join(OUTPUT_DIR, f"{safe_name}_id_card.jpg")
    
    try:
        with open(portrait_path, "wb") as buffer:
            shutil.copyfileobj(photo.file, buffer)
            
        with generate_lock:
            result_path = generate_id(portrait_path, template_path, output_path, employee_name, role, employee_id)
            
        output_filename = os.path.basename(result_path)
        
        return JSONResponse(content={
            "message": "ID card generated successfully",
            "employee_name": employee_name,
            "employee_id": employee_id,
            "role": role,
            "id_card_url": f"/output/{output_filename}",
            "file_path": photo.filename
        })
        
    except QualityCheckError as qe:
        raise HTTPException(status_code=400, detail=str(qe))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")
    finally:
        if os.path.exists(portrait_path):
            try:
                os.remove(portrait_path)
            except Exception:
                pass



class GenerateRequest(BaseModel):
    name: str = Field(None)
    title: str = Field(None)
    id: str = Field(None)
    file_path: str = Field(..., alias="file-path")
    template_path: str = Field(..., alias="template-path")

@router.post("/api/generate")
def generate_id_card_from_json(request: GenerateRequest):
    """
    Endpoint requested by lead. Accepts a direct JSON payload instead of form uploads.
    The images must be reachable from the file paths provided.
    """
    session_id = str(uuid.uuid4())
    logger.info(f"Received JSON generation request. Session ID: {session_id}, Name: {request.name}")
    
    if not os.path.exists(request.file_path):
        raise HTTPException(status_code=400, detail=f"File not found at file-path: {request.file_path}")
        
    if request.template_path == "Template Path" or not os.path.exists(request.template_path):
        request.template_path = "assets/Template.jpg"
        
    if not os.path.exists(request.template_path):
        raise HTTPException(status_code=400, detail=f"Template not found at template-path: {request.template_path}")
        
    safe_name = request.name.strip().replace(" ", "_") if request.name else session_id
    output_path = os.path.join(OUTPUT_DIR, f"{safe_name}_id_card.jpg")
    
    try:
        with generate_lock:
            result_path = generate_id(
                portrait_path=request.file_path, 
                template_path=request.template_path, 
                output_path=output_path, 
                employee_name=request.name, 
                role=request.title, 
                employee_id=request.id
            )

        output_filename = os.path.basename(result_path)
        logger.info(f"Successfully generated ID card via JSON for session {session_id}: {output_filename}")
        
        return JSONResponse(content={
            "name": request.name,
            "title": request.title,
            "id": request.id,
            "file-path": request.file_path,
            "template-path": "Template Path",
            "generated-image-path": f"/output/{output_filename}"
        })
        
    except QualityCheckError as qe:
        logger.warning(f"Quality check failed for session {session_id}: {qe}")
        raise HTTPException(status_code=400, detail=str(qe))
    except ImageProcessingError as ie:
        logger.error(f"Image processing error for session {session_id}: {ie}")
        raise HTTPException(status_code=500, detail=str(ie))
    except Exception as e:
        logger.critical(f"Unexpected crash in session {session_id}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {str(e)}")
