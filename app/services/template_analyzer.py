from app.core.settings import TemplateConfig

def analyze_template(template_width: int, template_height: int):
    """
    Calculates the target box dimensions and coordinates based on the template size and configuration.
    
    Returns:
        tuple: (box_width, box_height, box_x, box_y)
    """
    box_width = int(template_width * TemplateConfig.BOX_WIDTH_RATIO)
    box_height = int(template_height * TemplateConfig.BOX_HEIGHT_RATIO)
    
    box_x = int(template_width * TemplateConfig.BOX_X_RATIO) 
    box_y = int(template_height * TemplateConfig.BOX_Y_RATIO)
    
    return box_width, box_height, box_x, box_y
