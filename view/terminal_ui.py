import pygame
import time

class TerminalUI:
    """
    Handles the visual aspect of the retro terminal.
    V3: Mouse wheel scrolling, improved clipping, and expansion.
    """
    
    def __init__(self, screen, renderer, rect):
        self.screen = screen
        self.renderer = renderer
        self.rect = rect
        self.font = pygame.font.SysFont("Courier New", 14, bold=True)
        
        self.buffer = ["Hello :)", "Type 'help' for commands...", ""]
        self.input_text = ""
        self.cursor_visible = True
        self.last_cursor_toggle = time.time()
        
        # Scrolling
        self.scroll_offset = 0
        self.max_lines_visible = (self.rect.height - 55) // 18
        
        # State
        self.is_expanded = False
        self.base_rect = rect.copy()
        self.expanded_rect = pygame.Rect(10, 50, 780, 540)
        
    def add_line(self, text):
        """Adds a line and scrolls to the bottom."""
        self.buffer.append(text)
        if len(self.buffer) > self.max_lines_visible:
            self.scroll_offset = len(self.buffer) - self.max_lines_visible

    def handle_event(self, event):
        """Handles keyboard and mouse (including wheel)."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                cmd = self.input_text
                self.input_text = ""
                return cmd
            elif event.key == pygame.K_BACKSPACE:
                self.input_text = self.input_text[:-1]
            elif event.key == pygame.K_PAGEUP:
                self.scroll_offset = max(0, self.scroll_offset - 1)
            elif event.key == pygame.K_PAGEDOWN:
                self.scroll_offset = min(len(self.buffer) - self.max_lines_visible, self.scroll_offset + 1)
            else:
                self.input_text += event.unicode
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            if self.rect.collidepoint(mx, my):
                if event.button == 4: # Scroll Up
                    self.scroll_offset = max(0, self.scroll_offset - 1)
                elif event.button == 5: # Scroll Down
                    self.scroll_offset = min(max(0, len(self.buffer) - self.max_lines_visible), self.scroll_offset + 1)
                elif event.button == 1:
                    header_rect = pygame.Rect(self.rect.x, self.rect.y, self.rect.width, 25)
                    if header_rect.collidepoint(mx, my):
                        self.toggle_expand()
                    
        return None

    def toggle_expand(self):
        self.is_expanded = not self.is_expanded
        self.rect = self.expanded_rect if self.is_expanded else self.base_rect
        self.max_lines_visible = (self.rect.height - 55) // 18
        # Adjust scroll if needed
        self.scroll_offset = max(0, len(self.buffer) - self.max_lines_visible)

    def draw(self):
        self.renderer.draw_dithered_rect(self.rect)
        self.renderer.draw_retro_border(self.rect)
        
        header_color = self.renderer.COLORS["text"]
        pygame.draw.rect(self.screen, (header_color[0]//4, header_color[1]//4, header_color[2]//4), 
                         (self.rect.x, self.rect.y, self.rect.width, 20))
        title_surf = self.font.render("TERMINAL - [CLICK HERE TO EXPAND/COLLAPSE]", True, header_color)
        self.screen.blit(title_surf, (self.rect.x + 5, self.rect.y + 2))
        
        clip_rect = pygame.Rect(self.rect.x + 5, self.rect.y + 25, self.rect.width - 10, self.rect.height - 55)
        self.screen.set_clip(clip_rect)
        
        y_offset = self.rect.y + 25
        visible_lines = self.buffer[self.scroll_offset : self.scroll_offset + self.max_lines_visible]
        
        for line in visible_lines:
            text_surf = self.font.render(line, True, self.renderer.COLORS["text"])
            self.screen.blit(text_surf, (self.rect.x + 10, y_offset))
            y_offset += 18
            
        self.screen.set_clip(None)
        
        input_y = self.rect.y + self.rect.height - 25
        pygame.draw.rect(self.screen, self.renderer.COLORS["background"], (self.rect.x, input_y - 2, self.rect.width, 27))
        self.renderer.draw_retro_border(pygame.Rect(self.rect.x + 5, input_y, self.rect.width - 10, 22))
        
        cursor_str = "_" if self.cursor_visible else " "
        input_surf = self.font.render(f"> {self.input_text}{cursor_str}", True, self.renderer.COLORS["text"])
        self.screen.blit(input_surf, (self.rect.x + 10, input_y + 2))
        
        if time.time() - self.last_cursor_toggle > 0.5:
            self.cursor_visible = not self.cursor_visible
            self.last_cursor_toggle = time.time()
