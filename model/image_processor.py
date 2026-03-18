from PIL import Image
import os

class ImageProcessor:
    """
    Handles image loading, resizing, and conversion to .ico containers.
    Adheres to ISO/IEC 25010 for modularity and maintainability.
    """
    
    SUPPORTED_FORMATS = ('.png', '.jpg', '.jpeg', '.bmp', '.ico')
    
    # Removing 256x256 as it forces PNG compression in Pillow, 
    # which breaks compatibility with MS Paint and old Windows viewers
    DEFAULT_SIZES = [16, 32, 48, 64, 128]

    def __init__(self):
        self.current_image = None
        self.image_path = None

    def load_image(self, path):
        """Loads an image from the specified path."""
        if not os.path.exists(path):
            raise FileNotFoundError(f"File not found: {path}")
        
        ext = os.path.splitext(path)[1].lower()
        if ext not in self.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported format: {ext}")

        self.image_path = path
        self.current_image = Image.open(path)
        return self.current_image

    def convert_to_ico(self, output_path, sizes=None):
        """
        Converts the current image to a multi-resolution .ico file.
        :param output_path: Path to save the .ico file.
        :param sizes: List of sizes (integers) to include.
        """
        if not self.current_image:
            raise ValueError("No image loaded.")

        if sizes is None:
            sizes = self.DEFAULT_SIZES

        # Convert to RGBA for icon support
        img_rgba = self.current_image.convert("RGBA")
        
        # Save without PNG compression to ensure maximum compatibility 
        # with legacy Windows programs like MS Paint.
        icon_sizes = [(s, s) for s in sizes if s <= 128]
        if not icon_sizes:
            icon_sizes = [(128, 128)]
            
        img_rgba.save(output_path, format='ICO', sizes=icon_sizes)
        return output_path

    def convert_to_format(self, output_path, export_format):
        """
        Converts the current image to a standard image format.
        :param output_path: Path to save the file.
        :param export_format: String ('PNG', 'JPEG', 'BMP')
        """
        if not self.current_image:
            raise ValueError("No image loaded.")

        export_format = export_format.upper()
        if export_format == "JPG":
            export_format = "JPEG"

        img_to_save = self.current_image
        
        # JPEG doesn't support alpha channel, need to convert to RGB and add background
        if export_format == "JPEG" and img_to_save.mode in ('RGBA', 'LA'):
            background = Image.new("RGB", img_to_save.size, (255, 255, 255))
            background.paste(img_to_save, mask=img_to_save.split()[3]) # 3 is the alpha channel
            img_to_save = background
        elif img_to_save.mode != 'RGB' and export_format == "BMP":
             img_to_save = img_to_save.convert("RGB")
             
        img_to_save.save(output_path, format=export_format)
        return output_path

    def get_preview(self, size=(64, 64)):
        """Returns a low-resolution pixelated preview (as a PIL Image)."""
        if not self.current_image:
            return None
        
        # Achieve pixelated look by scaling down and then up with NEAREST filtering
        small = self.current_image.resize((32, 32), Image.Resampling.NEAREST)
        preview = small.resize(size, Image.Resampling.NEAREST)
        return preview

    def edit_pixel(self, x, y, color):
        """
        Edits a single pixel in the current image.
        :param x: X coordinate
        :param y: Y coordinate
        :param color: RGBA tuple (R, G, B, A)
        """
        if not self.current_image:
            return
        
        # Ensure image is in RGBA mode for editing
        if self.current_image.mode != "RGBA":
            self.current_image = self.current_image.convert("RGBA")
            
        self.current_image.putpixel((x, y), color)

    def get_metadata(self):
        """Returns basic metadata of the current image."""
        if not self.current_image:
            return {}
        
        return {
            "name": os.path.basename(self.image_path) if self.image_path else "Unsaved",
            "format": self.current_image.format,
            "mode": self.current_image.mode,
            "size": self.current_image.size,
            "path": self.image_path
        }
