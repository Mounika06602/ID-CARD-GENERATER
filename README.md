# ID Card Generator

This project is an automated ID Card Generator. It takes an uploaded portrait photo, automatically removes the background using an AI model, and composites it perfectly onto an ID card template. It also supports adding an employee's name and role directly onto the card.

## Features
- **AI Background Removal:** Automatically isolates the subject using `rembg` (u2net_human_seg model).
- **Template Compositing:** Intelligently resizes and positions the subject into a predefined photo box on the ID template using `Pillow`.
- **Text Rendering:** Adds the employee name and role with a custom font.
- **REST API:** Provides a `FastAPI` endpoint for easy integration with web or mobile frontends.
- **Configurable Layouts:** Easily adjust dimensions, positions, fonts, and colors via `config.json` without modifying code.

## Requirements
See `requirements.txt` for the full list of Python dependencies. Key libraries include:
- `fastapi`
- `uvicorn`
- `Pillow`
- `rembg`

## Setup & Running

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Ensure Template Exists:**
   Make sure you have a `Template.jpg` in the `assets/` directory. This acts as the background for the ID card.

3. **Run the API Server:**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```
   The server will start on `http://0.0.0.0:8000`.

## API Usage

**Endpoint:** `POST /api/upload`

**Form Data Parameters:**
- `photo`: (File) The portrait image to process.
- `employee_name`: (String, optional) The name to print on the ID card.
- `role`: (String, optional) The role or job title to print.

**Response:**
Returns the generated composite ID card as a JPEG image file (`image/jpeg`).

## Configuration
You can tweak the layout, positioning, AI models, and text colors inside the `config/config.json` file. Any changes made to this file will be reflected immediately without restarting the server.

## Project Structure

```text
E:/img to img/
├── README.md           # Project documentation
├── config/             # Configuration folder
│   └── config.json     # Global configuration (layout, fonts, AI models)
├── requirements.txt    # Essential Python dependencies
├── assets/             # Directory for static files
│   └── Template.jpg     # The background ID card template
├── logs/               # Auto-generated server logs
│   └── server.log
└── app/                # The core application package
    ├── __init__.py
    ├── main.py         # FastAPI server entrypoint
    ├── generate_id.py  # Image processing orchestration pipeline
    ├── core/           # Foundational logic (settings, exceptions, logger)
    ├── routes/         # API endpoint definitions
    └── services/       # Independent image processing modules (OpenCV, Rembg)
```
