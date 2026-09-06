class IDCardException(Exception):
    """Base exception for all ID Card Generation errors."""
    pass

class QualityCheckError(IDCardException):
    """Raised when the uploaded photo fails face detection or resolution quality checks."""
    pass

class ImageProcessingError(IDCardException):
    """Raised when the server fails to process, remove background, or composite the image."""
    pass
