import pygame

class SettingsUI:
    """
    Handles the visual overlay for application settings.
    Allows changing the UI color theme and the default export format.
    """
    
    def __init__(self, screen, renderer):
        self.screen = screen
        self.renderer = renderer
        self.width, self.height = screen.get_size()
        
        self.is_open = False
        
        # Overlay Panel Rect
        self.panel_rect = pygame.Rect(self.width//2 - 150, self.height//2 - 120, 300, 240)
        
        self.font = pygame.font.SysFont("Courier New", 14, bold=True)
        self.title_font = pygame.font.SysFont("Courier New", 16, bold=True)
        
        # State
        self.export_formats = [".ico", ".png", ".jpg", ".bmp"]
        self.current_format_idx = 0
        
        # Options: (Name, text_color, text_shadow, border, accent)
        self.themes = [
            ("MATRIX", (0, 255, 65), (0, 50, 10), (100, 100, 110), (255, 0, 255)),
            ("AMBER", (255, 176, 0), (50, 30, 0), (120, 90, 20), (0, 255, 255)),
            ("CYAN", (0, 255, 255), (0, 40, 40), (20, 100, 120), (255, 255, 0)),
            ("BLOOD", (255, 50, 50), (40, 0, 0), (100, 20, 20), (0, 255, 0)),
            ("PURPLE", (200, 100, 255), (40, 0, 50), (100, 50, 120), (255, 255, 0)),
            ("OCEAN", (100, 150, 255), (0, 20, 50), (40, 80, 150), (255, 100, 100)),
            ("FOREST", (100, 255, 100), (0, 40, 0), (50, 120, 50), (255, 200, 0)),
            ("MONO", (220, 220, 220), (40, 40, 40), (100, 100, 100), (255, 255, 255)),
            ("NEON", (255, 0, 100), (50, 0, 20), (150, 50, 80), (0, 255, 255)),
            ("SUNSET", (255, 100, 50), (50, 10, 0), (150, 60, 30), (100, 200, 255)),
            ("HACKER", (0, 255, 0), (0, 0, 0), (0, 100, 0), (255, 255, 255))
        ]
        self.current_theme_idx = 0
        
        # Buttons
        self.close_btn = pygame.Rect(self.panel_rect.right - 25, self.panel_rect.top + 5, 20, 20)
        
        # Theme Cycle Button
        self.theme_btn = pygame.Rect(self.panel_rect.x + 20, self.panel_rect.y + 60, 260, 30)
        
        # Format Cycle Button
        self.format_btn = pygame.Rect(self.panel_rect.x + 20, self.panel_rect.y + 130, 260, 30)
        
    def get_current_format(self):
        return self.export_formats[self.current_format_idx]

    def toggle(self):
        self.is_open = not self.is_open

    def apply_theme(self):
        theme = self.themes[self.current_theme_idx]
        self.renderer.COLORS["text"] = theme[1]
        self.renderer.COLORS["text_shadow"] = theme[2]
        self.renderer.COLORS["border"] = theme[3]
        self.renderer.COLORS["accent"] = theme[4]

    def handle_event(self, event):
        if not self.is_open:
            return False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            
            if self.close_btn.collidepoint(mx, my):
                self.toggle()
                return True
                
            if self.theme_btn.collidepoint(mx, my):
                self.current_theme_idx = (self.current_theme_idx + 1) % len(self.themes)
                self.apply_theme()
                return True
                
            if self.format_btn.collidepoint(mx, my):
                self.current_format_idx = (self.current_format_idx + 1) % len(self.export_formats)
                return True
                
            # Block events from falling through to the explorer/terminal while open
            if self.panel_rect.collidepoint(mx, my):
                return True
                
        return False

    def draw(self, mx, my):
        if not self.is_open:
            return
            
        # Dim background
        dim_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim_surf.fill((0, 0, 0, 180))
        self.screen.blit(dim_surf, (0, 0))
        
        # Draw Panel
        self.renderer.draw_dithered_rect(self.panel_rect)
        self.renderer.draw_retro_border(self.panel_rect, 2)
        
        # Title
        title = self.title_font.render("SYSTEM CONFIGURATION", True, self.renderer.COLORS["text"])
        self.screen.blit(title, (self.panel_rect.x + 10, self.panel_rect.y + 10))
        
        # Close Button
        self.renderer.draw_button(self.close_btn, "X", self.font, self.close_btn.collidepoint(mx, my))
        
        # Theme Section
        lbl_theme = self.font.render("COLOR THEME:", True, self.renderer.COLORS["text"])
        self.screen.blit(lbl_theme, (self.panel_rect.x + 20, self.panel_rect.y + 40))
        theme_name = f"< {self.themes[self.current_theme_idx][0]} >"
        self.renderer.draw_button(self.theme_btn, theme_name, self.font, self.theme_btn.collidepoint(mx, my))
        
        # Format Section
        lbl_fmt = self.font.render("EXPORT FORMAT:", True, self.renderer.COLORS["text"])
        self.screen.blit(lbl_fmt, (self.panel_rect.x + 20, self.panel_rect.y + 110))
        fmt_name = f"< {self.export_formats[self.current_format_idx].upper()} >"
        self.renderer.draw_button(self.format_btn, fmt_name, self.font, self.format_btn.collidepoint(mx, my))
        
        # Footer
        footer = self.font.render("CHANGES APPLIED INSTANTLY", True, self.renderer.COLORS["border"])
        self.screen.blit(footer, (self.panel_rect.x + 40, self.panel_rect.y + 200))
