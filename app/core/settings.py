import json
import os

# Load config from json
CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "config", "config.json")
with open(CONFIG_PATH, "r") as f:
    _config = json.load(f)

class TemplateConfig:
    """Configuration for the ID Card Template layout"""
    BOX_WIDTH_RATIO = _config["template"]["box_width_ratio"]
    BOX_HEIGHT_RATIO = _config["template"]["box_height_ratio"]
    BOX_X_RATIO = _config["template"]["box_x_ratio"]
    BOX_Y_RATIO = _config["template"]["box_y_ratio"]

class PortraitConfig:
    """Configuration for how the portrait is placed inside the photo box"""
    TARGET_FACE_WIDTH_RATIO = _config["portrait"]["target_face_width_ratio"]
    TARGET_Y_IN_BOX_RATIO = _config["portrait"]["target_y_in_box_ratio"]

class TextConfig:
    """Configuration for the Employee Name and Role text"""
    FONT_PATH = _config["text"]["font_path"]
    NAME_FONT_SIZE = _config["text"]["name_font_size"]
    ROLE_FONT_SIZE = _config["text"]["role_font_size"]
    TEXT_COLOR = tuple(_config["text"]["text_color"])
    NAME_BASELINE_Y = _config["text"]["name_baseline_y"]
    ROLE_BASELINE_Y = _config["text"]["role_baseline_y"]
    NAME_X = _config["text"].get("name_x", 58)
    ROLE_X = _config["text"].get("role_x", 58)
    MEMBER_ID_VALUE_X = _config["text"].get("member_id_value_x", 225)
    MEMBER_ID_BASELINE_Y = _config["text"].get("member_id_baseline_y", 1225)
    DETAILS_FONT_SIZE = _config["text"]["details_font_size"]
    DETAILS_START_Y = _config["text"]["details_start_y"]
    DETAILS_SPACING_Y = _config["text"]["details_spacing_y"]
    DETAILS_LABEL_OFFSET = _config["text"]["details_label_offset"]
    DETAILS_VALUE_OFFSET = _config["text"]["details_value_offset"]
    COMPANY_NAME = _config["text"].get("company_name", "")
    TAGLINE = _config["text"].get("tagline", "")
    COMPANY_FONT_SIZE = _config["text"].get("company_font_size", 50)
    TAGLINE_FONT_SIZE = _config["text"].get("tagline_font_size", 24)
    COMPANY_X = _config["text"].get("company_x", 180)
    COMPANY_Y = _config["text"].get("company_y", 120)
    TAGLINE_X = _config["text"].get("tagline_x", 180)
    TAGLINE_Y = _config["text"].get("tagline_y", 180)

class QualityConfig:
    """Configuration for quality checks (face detection, etc.)"""
    MIN_FACE_WIDTH = _config["quality"]["min_face_width"]
    CASCADE_SCALE_FACTOR = _config["quality"]["cascade_scale_factor"]
    CASCADE_MIN_NEIGHBORS = _config["quality"]["cascade_min_neighbors"]
    CASCADE_MIN_SIZE = tuple(_config["quality"]["cascade_min_size"])

class EnhancementConfig:
    UNSHARP_RADIUS = _config.get("enhancement", {}).get("unsharp_radius", 2)
    UNSHARP_PERCENT = _config.get("enhancement", {}).get("unsharp_percent", 150)
    UNSHARP_THRESHOLD = _config.get("enhancement", {}).get("unsharp_threshold", 3)
    FAIRNESS_BRIGHTNESS = _config.get("enhancement", {}).get("brightness", 1.1)
    FAIRNESS_CONTRAST = _config.get("enhancement", {}).get("contrast", 1.05)
    FAIRNESS_COLOR = _config.get("enhancement", {}).get("color", 0.95)


class OutputConfig:
    JPEG_QUALITY = _config.get("output", {}).get("jpeg_quality", 100)
    SUBSAMPLING = _config.get("output", {}).get("subsampling", 0)

class AIConfig:
    REMBG_MODEL = _config.get("ai", {}).get("rembg_model", "u2net_human_seg")

class ValidationConfig:
    MIN_RESOLUTION = _config.get("validation", {}).get("min_resolution", 300)
    MIN_BLUR_SCORE = _config.get("validation", {}).get("min_blur_score", 50)
    MIN_BRIGHTNESS = _config.get("validation", {}).get("min_brightness", 40)
    MAX_BRIGHTNESS = _config.get("validation", {}).get("max_brightness", 240)
    MIN_CONTRAST = _config.get("validation", {}).get("min_contrast", 20)

class LLMConfig:
    OLLAMA_URL = _config.get("llm", {}).get("ollama_url", "http://localhost:11434/api/chat")
    MODEL = _config.get("llm", {}).get("model", "qwen2.5-vl:3b")
    IMAGE_MAX_DIM = _config.get("llm", {}).get("image_max_dim", 1024)
    IMAGE_QUALITY = _config.get("llm", {}).get("image_quality", 85)
    FACE_WIDTH_RATIO_MIN = _config.get("llm", {}).get("face_width_ratio_min", 0.25)
    FACE_WIDTH_RATIO_MAX = _config.get("llm", {}).get("face_width_ratio_max", 0.55)
    FACE_Y_RATIO_MIN = _config.get("llm", {}).get("face_y_ratio_min", 0.20)
    FACE_Y_RATIO_MAX = _config.get("llm", {}).get("face_y_ratio_max", 0.50)

# Trigger reload for 512 model complexity

class OverlayConfig:
    ROUNDED_CORNER_RADIUS = _config.get("overlay", {}).get("rounded_corner_radius", 35)
