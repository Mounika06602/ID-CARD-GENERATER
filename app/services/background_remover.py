from rembg import remove, new_session
from app.core.exceptions import ImageProcessingError
from app.core.settings import AIConfig

_session = None

def get_session():
    global _session
    if _session is None:
        _session = new_session(AIConfig.REMBG_MODEL)
    return _session

def remove_background(input_path: str, output_path: str):
    """
    Removes the background from the image at input_path and saves it to output_path.
    """
    print(f"Removing background from '{input_path}'...")
    try:
        with open(input_path, 'rb') as i:
            input_data = i.read()
            
            # Use cached session to avoid loading weights on every request!
            session = get_session()
            
            output_data = remove(
                input_data, 
                session=session,
                alpha_matting=False,
                post_process_mask=True
            )
        
        with open(output_path, 'wb') as o:
            o.write(output_data)
    except Exception as e:
        raise ImageProcessingError(f"Failed to remove background: {e}")
