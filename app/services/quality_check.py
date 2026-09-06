import cv2
from app.core.exceptions import QualityCheckError
from app.core.settings import QualityConfig
from app.core.logger import logger

def run_quality_checks(portrait_path: str):
    """
    Runs face detection and image quality checks on the uploaded portrait.
    
    Args:
        portrait_path: File path to the uploaded portrait.
        
    Returns:
        tuple: face_coords (fx, fy, fw, fh) if successful.
        
    Raises:
        QualityCheckError: If the image is invalid, has no face, or the face is too small.
    """
    try:
        img_cv = cv2.imread(portrait_path)
        if img_cv is None:
            raise QualityCheckError(f"Could not read image at {portrait_path}. The file may be corrupt or an unsupported format.")
            
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
        
        # Load the pre-trained Haar cascade model for frontal faces
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        if face_cascade.empty():
            logger.error("Failed to load OpenCV face cascade classifier.")
            raise QualityCheckError("Internal Server Error: Face detection model missing.")
            
        faces = face_cascade.detectMultiScale(gray, scaleFactor=QualityConfig.CASCADE_SCALE_FACTOR, minNeighbors=QualityConfig.CASCADE_MIN_NEIGHBORS, minSize=QualityConfig.CASCADE_MIN_SIZE)
        
        if len(faces) == 0:
            logger.warning("No face detected in the portrait.")
            raise QualityCheckError("No face detected in the portrait. Please upload a clear photo of your face.")
            
        # If multiple faces are detected (e.g., background noise), select the largest one
        if len(faces) > 1:
            logger.info(f"{len(faces)} faces detected. Selecting the largest one.")
            faces = sorted(faces, key=lambda x: x[2] * x[3], reverse=True)
            
        # Extract the largest/only face coordinates
        (fx, fy, fw, fh) = faces[0]
        
        # Check if the face is too small to upscale without massive blur
        if fw < QualityConfig.MIN_FACE_WIDTH:
            logger.warning(f"Face detected is too small (width: {fw}px). Minimum required is {QualityConfig.MIN_FACE_WIDTH}px.")
            raise QualityCheckError(f"Face is too small (width: {fw}px). Please provide a higher resolution image for a clear ID card.")
            
        return (fx, fy, fw, fh)
        
    except QualityCheckError:
        raise # Re-raise explicitly thrown errors
    except Exception as e:
        raise QualityCheckError(f"An unexpected error occurred during face detection: {e}")
