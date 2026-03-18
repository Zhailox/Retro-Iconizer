from PIL import Image
import pygame
import os

class Renderer:
    """
    Handles retro visual effects and UI primitives.
    Implements CRT effects, custom title bars, and interaction buttons.
    """
    
    COLORS = {
        "background": (20, 20, 25),
        "text": (0, 255, 65),       # Classic Matrix/CRT Green
        "text_shadow": (0, 50, 10),
        "border": (100, 100, 110),
        "accent": (255, 0, 255),    # Magenta
        "dither_dark": (15, 15, 20),
        "dither_light": (30, 30, 35),
        "highlight": (50, 50, 60),
        "button": (40, 40, 50),
        "title_bar": (30, 30, 40),
        "error": (255, 50, 50)
    }

    def __init__(self, screen):
        self.screen = screen
        self.width, self.height = screen.get_size()
        
        # Pre-generate scanline surface
        self.scanline_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for y in range(0, self.height, 2):
            pygame.draw.line(self.scanline_surface, (0, 0, 0, 60), (0, y), (self.width, y))
            
        # Dither pattern (2x2)
        self.dither_pattern = pygame.Surface((2, 2))
        self.dither_pattern.set_at((0, 0), self.COLORS["dither_light"])
        self.dither_pattern.set_at((1, 1), self.COLORS["dither_light"])
        self.dither_pattern.set_at((0, 1), self.COLORS["dither_dark"])
        self.dither_pattern.set_at((1, 0), self.COLORS["dither_dark"])

    def draw_dithered_rect(self, rect):
        """Fills a rectangle with a 2x2 dithering pattern."""
        tile_size = 2
        pattern_tile = pygame.Surface((rect.width, rect.height))
        for x in range(0, rect.width, tile_size):
            for y in range(0, rect.height, tile_size):
                pattern_tile.blit(self.dither_pattern, (x, y))
        self.screen.blit(pattern_tile, (rect.x, rect.y))

    def draw_retro_border(self, rect, thickness=1, color=None):
        """Draws a 1-pixel sharp border."""
        border_color = color if color else self.COLORS["border"]
        pygame.draw.rect(self.screen, border_color, rect, thickness)

    def draw_button(self, rect, text, font, is_hovered=False):
        """Draws a retro-style button."""
        color = self.COLORS["highlight"] if is_hovered else self.COLORS["button"]
        self.draw_retro_border(rect)
        pygame.draw.rect(self.screen, color, rect.inflate(-2, -2))
        
        text_surf = font.render(text, True, self.COLORS["text"])
        text_rect = text_surf.get_rect(center=rect.center)
        self.screen.blit(text_surf, text_rect)

    def draw_window_controls(self, x, y, size):
        """Draws custom retro Close/Min buttons."""
        # Close (X)
        rect_close = pygame.Rect(x, y, size, size)
        self.draw_retro_border(rect_close)
        pygame.draw.line(self.screen, self.COLORS["text"], (x+4, y+4), (x+size-5, y+size-5), 2)
        pygame.draw.line(self.screen, self.COLORS["text"], (x+size-5, y+4), (x+4, y+size-5), 2)
        
        # Minimize (-)
        rect_min = pygame.Rect(x - size - 5, y, size, size)
        self.draw_retro_border(rect_min)
        pygame.draw.line(self.screen, self.COLORS["text"], (rect_min.x+4, y+size//2), (rect_min.x+size-5, y+size//2), 2)
        
        return rect_close, rect_min

    def apply_crt_effects(self, surface):
        surface.blit(self.scanline_surface, (0, 0))

    def render_pixel_preview(self, pil_image, pos, size=(128, 128)):
        if not pil_image:
            return
        mode = pil_image.mode
        pil_resized = pil_image.resize(size, Image.Resampling.NEAREST)
        data = pil_resized.tobytes()
        py_image = pygame.image.fromstring(data, size, mode)
        frame_rect = pygame.Rect(pos[0]-1, pos[1]-1, size[0]+2, size[1]+2)
        self.draw_retro_border(frame_rect)
        self.screen.blit(py_image, pos)
