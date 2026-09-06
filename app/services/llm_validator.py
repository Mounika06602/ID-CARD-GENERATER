import base64
import requests
import json
import io
import os
from PIL import Image
from app.core.settings import LLMConfig
from app.core.logger import logger



def encode_image(image_path: str) -> str:
    with Image.open(image_path) as img:
        img = img.convert("RGB")
        max_dim = LLMConfig.IMAGE_MAX_DIM
        if img.width > max_dim or img.height > max_dim:
            img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=LLMConfig.IMAGE_QUALITY)
        return base64.b64encode(buf.getvalue()).decode("utf-8")


def _call_ollama(prompt: str, base64_image: str) -> dict:
    payload = {
        "model": LLMConfig.MODEL,
        "messages": [{
            "role": "user",
            "content": prompt,
            "images": [base64_image]
        }],
        "format": "json",
        "stream": False,
        "options": {"temperature": 0.0}
    }
    response = requests.post(LLMConfig.OLLAMA_URL, json=payload, timeout=300)
    response.raise_for_status()
    content = response.json().get("message", {}).get("content", "{}")
    return json.loads(content)


def analyze_portrait(image_path: str, fx: int, fy: int, fw: int, fh: int, img_width: int, img_height: int) -> dict:
    """
    Sends the portrait + OpenCV face bounding box to Ollama.
    Ollama returns:
      - decision          : "ACCEPT" or "REJECT"
      - reject_reason     : reason if rejected, else ""
      - face_x            : face bounding box x (pixels) as detected
      - face_y            : face bounding box y (pixels) as detected
      - face_w            : face bounding box width (pixels)
      - face_h            : face bounding box height (pixels)
      - face_width_ratio  : how wide the face should appear in the ID box (0.25-0.55)
      - face_y_ratio      : how far down the box the face center should sit (0.20-0.50)
      - is_close_up       : true if tight headshot
      - is_full_body      : true if full body visible
      - lighting_quality  : "good" | "dark" | "bright"
      - portrait_width    : original image width
      - portrait_height   : original image height

    The full response is saved to ollama_layout.json.
    """
    logger.info(f"Ollama analyzing portrait {image_path} ({img_width}x{img_height}), face=({fx},{fy},{fw},{fh})")

    try:
        base64_image = encode_image(image_path)
    except Exception as e:
        logger.error(f"Failed to encode portrait: {e}")
        return {"decision": "ERROR"}

    prompt = (
        f"You are an AI layout engine for a corporate ID card generator.\n"
        f"The uploaded portrait is {img_width}x{img_height} pixels.\n"
        f"OpenCV has already detected a face at: x={fx}, y={fy}, width={fw}, height={fh} (pixels).\n\n"
        f"Your tasks:\n"
        f"1. Verify the photo is suitable for an ID card:\n"
        f"   - Person must be facing the camera directly\n"
        f"   - Face must be clearly visible with appropriate lighting\n"
        f"   - IGNORE clothing and attire completely\n\n"
        f"2. Based on the image and face coordinates, determine the best placement layout.\n\n"
        f"Return a JSON object with EXACTLY these keys:\n"
        f"  decision         : 'ACCEPT' if photo is suitable, 'REJECT' if not\n"
        f"  reject_reason    : brief reason if REJECT, empty string if ACCEPT\n"
        f"  face_x           : {fx} (confirm or correct the face x coordinate)\n"
        f"  face_y           : {fy} (confirm or correct the face y coordinate)\n"
        f"  face_w           : {fw} (confirm or correct the face width)\n"
        f"  face_h           : {fh} (confirm or correct the face height)\n"
        f"  face_width_ratio : float 0.25-0.55. Use 0.35 for headshot, 0.28 for full-body, 0.50 for close-up\n"
        f"  face_y_ratio     : float 0.20-0.50. Use 0.30 for headshot, 0.22 for full-body, 0.45 for chin-heavy\n"
        f"  is_close_up      : true if face fills most of the frame\n"
        f"  is_full_body     : true if full body head-to-feet is visible\n"
        f"  lighting_quality : 'good', 'dark', or 'bright'\n"
        f"  portrait_width   : {img_width}\n"
        f"  portrait_height  : {img_height}\n\n"
        f"Respond with ONLY the JSON object."
    )

    try:
        layout = _call_ollama(prompt, base64_image)
        logger.info(f"Ollama raw response: {layout}")

        # Clamp numeric values to safe ranges
        layout["face_width_ratio"] = max(LLMConfig.FACE_WIDTH_RATIO_MIN, min(LLMConfig.FACE_WIDTH_RATIO_MAX, float(layout.get("face_width_ratio", 0.35))))
        layout["face_y_ratio"]     = max(LLMConfig.FACE_Y_RATIO_MIN,     min(LLMConfig.FACE_Y_RATIO_MAX,     float(layout.get("face_y_ratio", 0.38))))
        layout["face_x"]           = int(layout.get("face_x", fx))
        layout["face_y"]           = int(layout.get("face_y", fy))
        layout["face_w"]           = int(layout.get("face_w", fw))
        layout["face_h"]           = int(layout.get("face_h", fh))
        layout["is_close_up"]      = bool(layout.get("is_close_up", False))
        layout["is_full_body"]     = bool(layout.get("is_full_body", False))
        layout["lighting_quality"] = layout.get("lighting_quality", "good")
        layout["portrait_width"]   = img_width
        layout["portrait_height"]  = img_height
        layout["decision"]         = layout.get("decision", "ACCEPT")
        layout["reject_reason"]    = layout.get("reject_reason", "")



        return layout

    except Exception as e:
        logger.error(f"Ollama analysis failed: {e}")
        return {"decision": "ERROR"}
