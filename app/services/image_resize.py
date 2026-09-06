from PIL import Image, ImageFilter, ImageEnhance
from app.core.settings import PortraitConfig, EnhancementConfig

def resize_and_sharpen_portrait(portrait: Image.Image, original_face_width: int, box_width: int, box_height: int, face_width_ratio: float = None):
    """
    Resizes the portrait so the face matches the target width.
    Uses LLM-derived face_width_ratio if provided, otherwise falls back to config.

    Returns:
        tuple: (resized_portrait, scale_factor)
    """
    ratio = face_width_ratio if face_width_ratio is not None else PortraitConfig.TARGET_FACE_WIDTH_RATIO
    target_face_width = box_width * ratio
    scale_factor = target_face_width / original_face_width
    
    # Enforce minimum scaling so the portrait vertically fills the box if needed
    min_scale_h = box_height / portrait.height
    scale_factor = max(scale_factor, min_scale_h)
    
    new_w = int(portrait.width * scale_factor)
    new_h = int(portrait.height * scale_factor)
    
    resized_portrait = portrait.resize((new_w, new_h), Image.Resampling.LANCZOS)
    
    # Improve sharpening without destroying the alpha cutout edges!
    # Split the image to only sharpen the color channels, leaving the transparent hair edges smooth.
    if resized_portrait.mode == 'RGBA':
        r, g, b, a = resized_portrait.split()
        rgb_image = Image.merge('RGB', (r, g, b))
        
        # Add Face Glow & Fairness Effect (Configured to retain 100% quality)
        rgb_image = ImageEnhance.Brightness(rgb_image).enhance(EnhancementConfig.FAIRNESS_BRIGHTNESS)
        rgb_image = ImageEnhance.Contrast(rgb_image).enhance(EnhancementConfig.FAIRNESS_CONTRAST)
        rgb_image = ImageEnhance.Color(rgb_image).enhance(EnhancementConfig.FAIRNESS_COLOR)
        
        rgb_image = rgb_image.filter(ImageFilter.UnsharpMask(
            radius=EnhancementConfig.UNSHARP_RADIUS, 
            percent=EnhancementConfig.UNSHARP_PERCENT, 
            threshold=EnhancementConfig.UNSHARP_THRESHOLD
        ))
        
        # We do NOT run MinFilter(3) on alpha since it ruins soft anti-aliased hair edges
        # a = a.filter(ImageFilter.MinFilter(3))
        
        r2, g2, b2 = rgb_image.split()
        resized_portrait = Image.merge('RGBA', (r2, g2, b2, a))
    else:
        # Add Face Glow & Fairness Effect (Configured to retain 100% quality)
        resized_portrait = ImageEnhance.Brightness(resized_portrait).enhance(EnhancementConfig.FAIRNESS_BRIGHTNESS)
        resized_portrait = ImageEnhance.Contrast(resized_portrait).enhance(EnhancementConfig.FAIRNESS_CONTRAST)
        resized_portrait = ImageEnhance.Color(resized_portrait).enhance(EnhancementConfig.FAIRNESS_COLOR)
        
        resized_portrait = resized_portrait.filter(ImageFilter.UnsharpMask(
            radius=EnhancementConfig.UNSHARP_RADIUS, 
            percent=EnhancementConfig.UNSHARP_PERCENT, 
            threshold=EnhancementConfig.UNSHARP_THRESHOLD
        ))
        
    return resized_portrait, scale_factor
