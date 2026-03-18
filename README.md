# Retro Iconizer

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Pygame](https://img.shields.io/badge/Pygame-2.0+-green.svg)
![Pillow](https://img.shields.io/badge/Pillow-Latest-yellow.svg)

**Retro Iconizer** is a high-fidelity "Micro OS" desktop experience tailored for pixel art workflows and image conversion. Built on top of Pygame, it utilizes a custom borderless window engine for complete thematic immersion, offering a deeply nostalgic, CRT-styled interface.

## Features

### 1. Custom Retro Title Bar (NOFRAME)
- **Full Immersion**: The standard OS window border is completely removed.
- **Micro OS Aesthetics**: A custom, retro-styled title bar with integrated Close (`X`) and Minimize (`-`) buttons.
- **Direct Dragging**: Click and drag the title bar to move the window smoothly across your desktop.

### 2. Interactive File Explorer
- **Visual Navigation**: Navigate through folders using pixel art icons.
- **Strict File Filtering**: Automatically hides system files and irrelevant formats. Only **Folders**, **PNG**, **JPEG**, **BMP**, and **ICO** are shown.
- **Inline Operations**: Select a file to reveal action icons. 
  - Click the **Options** icon (gear) to rename files directly in the grid.
  - Click the **Trash** icon to permanently delete files or folders.
- **Universal Scroll Wheel**: Seamlessly scroll through the grid layout.

### 3. Integrated Micro OS Workflow
- **Sidebar Preview**: Instant pixelated preview and live metadata for selected assets.
- **System Settings**: Access the `OPTIONS` menu to choose from dynamic color themes (**MATRIX**, **AMBER**, **CYAN**, **BLOOD**, **PURPLE**, **OCEAN**, **FOREST**, **MONO**, **NEON**, **SUNSET**, **HACKER**) and default export formats (**ICO**, **PNG**, **JPG**, **BMP**).
- **Conversion Hub**: One-click generation based on your configuration. Output `.ico` files use native uncompressed BMP headers for maximum backward compatibility with legacy programs like MS Paint.

### 4. Advanced Terminal CLI
- **Retro Terminal**: Fully functional command-line interface with an 8-bit typing effect, scroll history, and expand/collapse capabilities.
- **CLI Commands**:
  - `ls`, `cd`, `mkdir`, `clear`, `help`
  - `color [name]`: Change terminal text color dynamically.
  - `format [ext]`: Quickly change the core export format without opening the settings menu.
  - `meta set [key] [value]`: Inject custom metadata properties into the selected image.

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Zhailox/Retro-Iconizer.git
   cd retro-iconizer
   ```

2. **Create a virtual environment (optional but recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## How to Run

Execute the main application file from your terminal:

```bash
python app.py
```

## Project Structure

Adheres strictly to the **MVC (Model-View-Controller)** pattern:

- `app.py`: Main application loop and controller.
- `/model/`: Core business logic (`image_processor.py`, `terminal_logic.py`).
- `/view/`: UI rendering and component classes (`renderer.py`, `terminal_ui.py`, `file_explorer_ui.py`, `settings_ui.py`).
- `/colored/`: 10x10 pixel art icon assets.

## License

This project is licensed under the MIT License - see the LICENSE file for details.
