import os
import sys
from PIL import Image

from app.services.quality_check import run_quality_checks
from app.core.exceptions import ImageProcessingError, QualityCheckError
from app.core.settings import OutputConfig
from app.core.logger import logger

from app.services.background_remover import remove_background
from app.services.template_analyzer import analyze_template
from app.services.image_resize import resize_and_sharpen_portrait
from app.services.image_overlay import align_and_overlay_portrait, add_text_overlay


def process_images(portrait_path: str, template_path: str, output_path: str, employee_name: str = "", role: str = "", employee_id: str = None) -> str:

    if not os.path.exists(portrait_path):
        raise ImageProcessingError(f"Portrait image not found at {portrait_path}")
    if not os.path.exists(template_path):
        raise ImageProcessingError(f"Template image not found at {template_path}")

    # Step 1: OpenCV face detection — gets pixel-accurate bounding box
    logger.info(f"Running face detection on '{portrait_path}'...")
    (fx, fy, fw, fh) = run_quality_checks(portrait_path)
    logger.info(f"Face detected: x={fx} y={fy} w={fw} h={fh}")

    # Step 2: Ollama — receives image + face bbox, returns placement layout + accept/reject
    # Full Ollama response is saved to ollama_layout.json automatically
    logger.info("Sending portrait + face coordinates to Ollama for layout analysis...")
    llm_face_width_ratio = None
    llm_face_y_ratio = None
    llm_fx, llm_fy, llm_fw, llm_fh = fx, fy, fw, fh  # default to OpenCV coords

    try:
        from app.services.llm_validator import analyze_portrait
        with Image.open(portrait_path) as _img:
            img_w, img_h = _img.size

        layout = analyze_portrait(portrait_path, fx, fy, fw, fh, img_w, img_h)

        if layout.get("decision") == "REJECT":
            reason = layout.get("reject_reason", "Photo rejected by Ollama.")
            raise QualityCheckError(f"Photo rejected: {reason}")

        if layout.get("decision") == "ACCEPT":
            llm_face_width_ratio = layout["face_width_ratio"]
            llm_face_y_ratio     = layout["face_y_ratio"]
            # Use Ollama-corrected face coords if provided
            llm_fx = layout.get("face_x", fx)
            llm_fy = layout.get("face_y", fy)
            llm_fw = layout.get("face_w", fw)
            llm_fh = layout.get("face_h", fh)
            logger.info(
                f"Ollama layout: face_width_ratio={llm_face_width_ratio}, "
                f"face_y_ratio={llm_face_y_ratio}, "
                f"corrected_face=({llm_fx},{llm_fy},{llm_fw},{llm_fh}), "
                f"close_up={layout.get('is_close_up')}, "
                f"full_body={layout.get('is_full_body')}, "
                f"lighting={layout.get('lighting_quality')}"
            )
        else:
            logger.warning("Ollama returned ERROR. Falling back to OpenCV coords + config defaults.")

    except QualityCheckError:
        raise
    except Exception as e:
        logger.warning(f"Ollama analysis failed: {e}. Falling back to config defaults.")

    # Step 3: Remove background
    import uuid
    os.makedirs("temp_uploads", exist_ok=True)
    temp_no_bg_path = os.path.join("temp_uploads", f"nobg_{uuid.uuid4().hex}.png")
    remove_background(portrait_path, temp_no_bg_path)

    # Step 4: Composite — all placement driven by Ollama layout response
    logger.info(f"Compositing onto '{template_path}'...")
    try:
        template = Image.open(template_path).convert("RGBA")
        portrait = Image.open(temp_no_bg_path).convert("RGBA")

        box_width, box_height, box_x, box_y = analyze_template(template.width, template.height)

        resized_portrait, scale_factor = resize_and_sharpen_portrait(
            portrait, llm_fw, box_width, box_height,
            face_width_ratio=llm_face_width_ratio
        )

        align_and_overlay_portrait(
            template=template,
            portrait=resized_portrait,
            box_width=box_width, box_height=box_height, box_x=box_x, box_y=box_y,
            original_fx=llm_fx, original_fy=llm_fy, original_fw=llm_fw, original_fh=llm_fh,
            scale_factor=scale_factor,
            face_y_ratio=llm_face_y_ratio
        )

        add_text_overlay(template, employee_name, role, employee_id)

        # Use 100% quality based on config
        jpeg_quality = OutputConfig.JPEG_QUALITY
        subsampling = OutputConfig.SUBSAMPLING
        output_path = output_path.replace('.png', '.jpg')
        template.convert("RGB").save(output_path, format="JPEG", quality=jpeg_quality, subsampling=subsampling)

        if os.path.exists(temp_no_bg_path):
            os.remove(temp_no_bg_path)

        return output_path

    except Exception as e:
        logger.error(f"Compositing failed: {e}", exc_info=True)
        raise ImageProcessingError(f"Failed to composite image: {e}")


def generate_id(portrait_path: str, template_path: str, output_path: str, employee_name: str = "", role: str = "", employee_id: str = None) -> str:
    logger.info("Starting ID card generation...")

    result = process_images(
        portrait_path=portrait_path,
        template_path=template_path,
        output_path=output_path,
        employee_name=employee_name,
        role=role,
        employee_id=employee_id
    )

    logger.info("ID card generation finished successfully.")

    if os.path.exists(result):
        return result
    else:
        raise ImageProcessingError(f"Output file {result} was not created.")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python generate_id.py <portrait_path> <template_path> [output_path]")
        sys.exit(1)

    p_path = sys.argv[1]
    t_path = sys.argv[2]
    o_path = sys.argv[3] if len(sys.argv) > 3 else "output.jpg"

    generate_id(p_path, t_path, o_path)
