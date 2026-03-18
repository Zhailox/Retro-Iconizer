import pygame
import sys
import os
import threading
from model.image_processor import ImageProcessor
from model.terminal_logic import TerminalLogic
from view.renderer import Renderer
from view.terminal_ui import TerminalUI
from view.file_explorer_ui import FileExplorerUI
from view.settings_ui import SettingsUI

class RetroOSIconizer:
    """
    Main Application Controller (MVC) - V3 Custom Desktop.
    Implements borderless window (NOFRAME) and custom title bar interactions.
    """
    
    def __init__(self):
        pygame.init()
        # Remove OS window frame for full retro immersion
        self.screen = pygame.display.set_mode((800, 600), pygame.NOFRAME)
        pygame.display.set_caption("RETRO-ICONIZER")
        self.clock = pygame.time.Clock()
        
        # Shared Renderer
        self.renderer = Renderer(self.screen)
        
        # Load custom 10x10 icons
        self.icon_assets = self._load_icons()
        
        # MVC components
        self.image_model = ImageProcessor()
        
        # Custom Title Bar Logic
        self.title_bar_rect = pygame.Rect(0, 0, 800, 30)
        self.dragging = False
        self.drag_offset = (0, 0)
        
        # Layout Rects 
        self.explorer_rect = pygame.Rect(220, 60, 570, 280)
        self.sidebar_rect = pygame.Rect(10, 60, 200, 280)
        self.terminal_rect = pygame.Rect(10, 350, 780, 240)
        
        self.convert_btn_rect = pygame.Rect(15, 290, 140, 40)
        
        # Options Button (Moved to sidebar layout, next to convert)
        self.options_btn_rect = pygame.Rect(165, 290, 40, 40)
        if "options" in self.icon_assets:
            self.options_img = pygame.transform.scale(self.icon_assets["options"], (30, 30))
        else:
            self.options_img = None
            
        # UI Sub-modules
        self.file_explorer = FileExplorerUI(self.screen, self.renderer, self.explorer_rect, self.icon_assets)
        self.terminal_ui = TerminalUI(self.screen, self.renderer, self.terminal_rect)
        self.terminal_logic = TerminalLogic(self)
        self.settings_ui = SettingsUI(self.screen, self.renderer)
        
        # App State
        self.running = True
        self.selected_item = None
        self.preview_image = None
        self.metadata_lines = []
        
    def _load_icons(self):
        icons = {}
        icon_path = os.path.abspath("./colored")
        if os.path.exists(icon_path):
            for file in os.listdir(icon_path):
                if file.endswith(".png"):
                    name = os.path.splitext(file)[0]
                    img = pygame.image.load(os.path.join(icon_path, file))
                    icons[name] = img
        return icons

    def handle_conversion_cmd(self, filename, sizes=None):
        def run_conv():
            try:
                target_format = self.settings_ui.get_current_format()
                self.terminal_ui.add_line(f"Starting conversion: {filename} to {target_format.upper()}...")
                
                path = os.path.join(self.file_explorer.current_path, filename)
                self.image_model.load_image(path)
                
                base_name = os.path.splitext(filename)[0]
                out_name = base_name + target_format
                out_path = os.path.join(self.file_explorer.current_path, out_name)
                
                if target_format == ".ico":
                    self.image_model.convert_to_ico(out_path, sizes)
                else:
                    self.image_model.convert_to_format(out_path, target_format[1:]) # remove dot
                    
                self.terminal_ui.add_line(f"SUCCESS: {out_name} generated.")
                self.file_explorer.load_directory(self.file_explorer.current_path)
            except Exception as e:
                self.terminal_ui.add_line(f"CONVERSION ERROR: {str(e)}")
        threading.Thread(target=run_conv).start()
        return "Conversion process initiated."

    def run(self):
        while self.running:
            mx, my = pygame.mouse.get_pos()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    
                # Window Draggable Title Bar
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.title_bar_rect.collidepoint(event.pos):
                        # Check buttons first
                        close_rect, min_rect = self.renderer.draw_window_controls(775, 5, 20)
                        if close_rect.collidepoint(event.pos):
                            self.running = False
                        elif min_rect.collidepoint(event.pos):
                            pygame.display.iconify()
                        else:
                            self.dragging = True
                            self.drag_offset = event.pos
                
                if event.type == pygame.MOUSEBUTTONUP:
                    self.dragging = False
                
                if event.type == pygame.MOUSEMOTION and self.dragging:
                    # Move window using Windows API for smooth dragging in NOFRAME mode
                    import ctypes
                    try:
                        from ctypes import wintypes
                        user32 = ctypes.windll.user32
                        hwnd = pygame.display.get_wm_info()['window']
                        
                        dx = event.pos[0] - self.drag_offset[0]
                        dy = event.pos[1] - self.drag_offset[1]
                        
                        # Get current window rect to keep size constant
                        rect = wintypes.RECT()
                        user32.GetWindowRect(hwnd, ctypes.byref(rect))
                        
                        user32.SetWindowPos(hwnd, 0, rect.left + dx, rect.top + dy, 0, 0, 0x0001)
                    except (ImportError, AttributeError):
                        pass

                # Settings UI captures events first if open
                if self.settings_ui.handle_event(event):
                    continue
                    
                # Options Button Click
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.options_btn_rect.collidepoint(event.pos):
                        self.settings_ui.toggle()
                        continue
                
                # Forward to Explorer
                action, data = self.file_explorer.handle_event(event)
                if action == "select":
                    self.selected_item = data
                    if data["type"] == "file":
                        try:
                            self.image_model.load_image(data["full_path"])
                            self.preview_image = self.image_model.get_preview((128, 128))
                            meta = self.image_model.get_metadata()
                            self.metadata_lines = [f"{k.upper()}: {v}" for k, v in meta.items() if k != "path"]
                        except:
                            self.preview_image = None
                            self.metadata_lines = []
                elif action == "error":
                    self.terminal_ui.add_line(data)

                # Forward to Terminal
                cmd_input = self.terminal_ui.handle_event(event)
                if cmd_input:
                    self.terminal_logic.current_dir = self.file_explorer.current_path
                    res = self.terminal_logic.execute_command(cmd_input)
                    if res:
                        for line in res.split('\n'):
                            self.terminal_ui.add_line(line)

                # Convert Button Click
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.convert_btn_rect.collidepoint(mx, my) and self.selected_item:
                        self.handle_conversion_cmd(self.selected_item["name"])

            # --- DRAWING ---
            self.screen.fill(self.renderer.COLORS["background"])
            
            # Custom Title Bar
            pygame.draw.rect(self.screen, self.renderer.COLORS["title_bar"], self.title_bar_rect)
            self.renderer.draw_retro_border(self.title_bar_rect)
            
            # Title text
            title_font = pygame.font.SysFont("Courier New", 14, bold=True)
            title_surf = title_font.render("RETRO-ICONIZER", True, self.renderer.COLORS["text"])
            self.screen.blit(title_surf, (10, 7))
            
            # Draw window buttons
            self.renderer.draw_window_controls(775, 5, 20)
            
            # Sidebar
            self.renderer.draw_dithered_rect(self.sidebar_rect)
            self.renderer.draw_retro_border(self.sidebar_rect)
            
            if self.preview_image:
                self.renderer.render_pixel_preview(self.preview_image, (46, 75), size=(128, 128))
                y_mt = 210
                for line in self.metadata_lines[:3]:
                    m_surf = self.terminal_ui.font.render(line, True, self.renderer.COLORS["text"])
                    self.screen.blit(m_surf, (20, y_mt))
                    y_mt += 18
                 
                target_format = self.settings_ui.get_current_format().upper()
                btn_text = f"CONVERT TO {target_format}"
                self.renderer.draw_button(self.convert_btn_rect, btn_text, self.terminal_ui.font, self.convert_btn_rect.collidepoint(mx, my))
            else:
                msg = self.terminal_ui.font.render("SELECT ASSET", True, self.renderer.COLORS["text"])
                self.screen.blit(msg, (50, 180))
                
            # Options Button Draw
            self.renderer.draw_button(self.options_btn_rect, "", self.terminal_ui.font, self.options_btn_rect.collidepoint(mx, my))
            if self.options_img:
                self.screen.blit(self.options_img, (self.options_btn_rect.x + 5, self.options_btn_rect.y + 5))
            else:
                opt_txt = self.terminal_ui.font.render("OPT", True, self.renderer.COLORS["text"])
                self.screen.blit(opt_txt, (self.options_btn_rect.x + 5, self.options_btn_rect.y + 10))

            # File Explorer
            self.file_explorer.draw()
            
            # Terminal
            self.terminal_ui.draw()
            
            # CRT Layer
            self.renderer.apply_crt_effects(self.screen)
            
            # Overlay settings on top of everything
            self.settings_ui.draw(mx, my)
            
            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    app = RetroOSIconizer()
    app.run()
