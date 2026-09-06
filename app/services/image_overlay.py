from PIL import Image, ImageDraw, ImageFont
from app.core.settings import PortraitConfig, TextConfig, OverlayConfig

def align_and_overlay_portrait(template: Image.Image, portrait: Image.Image, 
                               box_width: int, box_height: int, box_x: int, box_y: int,
                               original_fx: int, original_fy: int, original_fw: int, original_fh: int,
                               scale_factor: float, face_y_ratio: float = None):
    # Use LLM ratio if available, else fall back to config
    y_ratio = face_y_ratio if face_y_ratio is not None else PortraitConfig.TARGET_Y_IN_BOX_RATIO
    face_center_x = (original_fx + original_fw / 2.0) * scale_factor
    face_center_y = (original_fy + original_fh / 2.0) * scale_factor
    
    target_x_in_box = box_width / 2.0
    target_y_in_box = box_height * y_ratio
    
    paste_x_in_box = int(target_x_in_box - face_center_x)
    paste_y_in_box = int(target_y_in_box - face_center_y)
    
    bbox = portrait.getbbox()
    if bbox:
        left_edge, top_edge, right_edge, bottom_edge = bbox

        # 1. Horizontal Alignment
        subject_width = right_edge - left_edge
        paste_x_in_box = int((box_width - subject_width) / 2) - left_edge

        # 2. Vertical Alignment: Anchor securely to the bottom to allow rounded clipping!
        subject_bottom_in_box = paste_y_in_box + bottom_edge
        if subject_bottom_in_box < box_height:
            paste_y_in_box += (box_height - subject_bottom_in_box)

        # 3. Prevent Head Crop
        top_padding = int(box_height * 0.05)
        subject_top_in_box = paste_y_in_box + top_edge
        if subject_top_in_box < top_padding:
            paste_y_in_box += (top_padding - subject_top_in_box)

        paste_x_in_box = max(-portrait.width + 1, min(paste_x_in_box, box_width - 1))
        paste_y_in_box = max(-portrait.height + 1, min(paste_y_in_box, box_height - 1))
    
    # Create the background layer perfectly sized, filled with a soft professional grey!
    box_layer = Image.new("RGBA", (box_width, box_height), (242, 244, 246, 255))
    
    # Paste the resized portrait over the grey background
    box_layer.paste(portrait, (paste_x_in_box, paste_y_in_box), portrait)
    
    # Create a mask with rounded corners to perfectly match the template's green box
    mask = Image.new("L", (box_width, box_height), 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, box_width, box_height), radius=OverlayConfig.ROUNDED_CORNER_RADIUS, fill=255)
    
    # Apply the rounded corner mask to the box_layer
    clipped_box = Image.new("RGBA", (box_width, box_height), (0, 0, 0, 0))
    clipped_box = Image.composite(box_layer, clipped_box, mask)
    
    template.paste(clipped_box, (box_x, box_y), clipped_box)


def add_text_overlay(template: Image.Image, employee_name: str, role: str, employee_id: str = None):
    if not employee_name and not role:
        return
        
    draw = ImageDraw.Draw(template)
    
    text_color = (13, 31, 80)
    label_color = (100, 105, 115) # Refined gray for role
    max_text_width = 380 # Maximum width before scaling down (to avoid hitting the right side details)
    
    # Force elegant Title Case styling out of the box!
    if employee_name:
        employee_name = employee_name.title()
    if role:
        role = role.title()
    if employee_id:
        employee_id = employee_id.upper()

    
    def wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int):
        words = text.split()
        lines = []
        current_line = []
        for word in words:
            current_line.append(word)
            line_str = " ".join(current_line)
            bbox = font.getbbox(line_str)
            w = bbox[2] - bbox[0]
            if w > max_width:
                if len(current_line) == 1:
                    lines.append(current_line.pop())
                else:
                    current_line.pop()
                    lines.append(" ".join(current_line))
                    current_line = [word]
        if current_line:
            lines.append(" ".join(current_line))
            
        if len(lines) > 2:
            lines = lines[:2]
            
        return "\n".join(lines)
        
    def get_optimal_font_and_text(text: str, is_bold: bool, initial_size: int, max_width: int, min_single_line_size: int = 34):
        font_file = "arialbd.ttf" if is_bold else "arial.ttf"
        
        # 1. Try to fit the entire string on one single line
        size = initial_size
        while size >= min_single_line_size:
            try:
                font = ImageFont.truetype(font_file, size)
            except IOError:
                return (ImageFont.load_default(), text)
            
            bbox = font.getbbox(text)
            if (bbox[2] - bbox[0]) <= max_width:
                return font, text
            size -= 2
            
        # 2. If it's still too wide at the minimum acceptable size, we MUST wrap the text.
        # Choose a comfortable font size for multiline block (e.g. 42 max to avoid overpowering layout)
        wrap_size = min(initial_size, 42)
        while wrap_size > 15:
            try:
                font = ImageFont.truetype(font_file, wrap_size)
            except IOError:
                return (ImageFont.load_default(), text)
                
            max_w = 0
            for w in text.split():
                bbox = font.getbbox(w)
                max_w = max(max_w, bbox[2] - bbox[0])
            if max_w <= max_width:
                break
            wrap_size -= 2
            
        font = ImageFont.truetype(font_file, max(wrap_size, 15))
        wrapped_text = wrap_text(text, font, max_width)
        return font, wrapped_text

    if employee_name:
        font_name, final_name_text = get_optimal_font_and_text(employee_name, True, TextConfig.NAME_FONT_SIZE, max_text_width, min_single_line_size=32)
        
        # Calculate multiline bounding box for accurate Y placement
        draw_bbox = draw.multiline_textbbox((0, 0), final_name_text, font=font_name)
        text_height = draw_bbox[3] - draw_bbox[1]
        
        text_x = TextConfig.NAME_X
        text_y = TextConfig.NAME_BASELINE_Y - text_height
        
        draw.multiline_text((text_x, text_y), final_name_text, font=font_name, fill=text_color, align="left")
        
    if role:
        # Use regular standard arial for role (False) to match reference image
        # For roles, we generally want them on one line as well.
        font_role, final_role_text = get_optimal_font_and_text(role, False, TextConfig.ROLE_FONT_SIZE, max_text_width, min_single_line_size=24)
        
        draw_bbox = draw.multiline_textbbox((0, 0), final_role_text, font=font_role)
        text_height = draw_bbox[3] - draw_bbox[1]
        
        text_x = TextConfig.ROLE_X
        text_y = TextConfig.ROLE_BASELINE_Y - text_height
        
        draw.multiline_text((text_x, text_y), final_role_text, font=font_role, fill=label_color, align="left")
        
    if employee_id:
        try:
            font_id = ImageFont.truetype("arialbd.ttf", TextConfig.DETAILS_FONT_SIZE)
        except:
            font_id = ImageFont.load_default()
            
        val_x = TextConfig.MEMBER_ID_VALUE_X
        val_y = TextConfig.MEMBER_ID_BASELINE_Y
        match_color = (36, 128, 214) # wowHR blue
        draw.text((val_x, val_y), employee_id, font=font_id, fill=match_color, anchor="ls")

