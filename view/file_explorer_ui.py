import pygame
import os
import shutil

class FileExplorerUI:
    """
    Handles the interactive "Micro OS" file explorer.
    Refined V3: Mouse wheel scrolling, strict filtering, and error handling.
    """
    
    IMAGE_EXTS = ('.png', '.jpg', '.jpeg', '.bmp', '.ico')

    def __init__(self, screen, renderer, rect, icon_assets):
        self.screen = screen
        self.renderer = renderer
        self.rect = rect
        self.icons = icon_assets
        self.font = pygame.font.SysFont("Courier New", 12, bold=True)
        
        self.current_path = os.getcwd()
        self.items = []
        self.selected_index = -1
        
        # Action states
        self.renaming_index = -1
        self.rename_text = ""
        
        # Action Rects (calculated dynamically on draw, stored here for event checks)
        self.edit_rect = None
        self.delete_rect = None
        
        # Scrolling
        self.scroll_y = 0
        self.max_scroll = 0
        
        # Grid settings
        self.margin = 10
        self.cell_size = 80
        self.cols = (self.rect.width - 20) // self.cell_size
        
        self.load_directory(self.current_path)

    def load_directory(self, path):
        """Loads items with strict filtering and permission handling."""
        try:
            path = os.path.abspath(path)
            raw_items = os.listdir(path)
            
            # Strict Filtering: Folders + Image Assets
            folders = [f for f in raw_items if os.path.isdir(os.path.join(path, f))]
            files = [f for f in raw_items if os.path.isfile(os.path.join(path, f)) and 
                     f.lower().endswith(self.IMAGE_EXTS)]
            
            self.items = [{"name": "..", "type": "folder", "full_path": os.path.dirname(path)}]
            
            for f in sorted(folders):
                # Avoid hidden/system folders that might crash access
                if not f.startswith('.'):
                    self.items.append({"name": f, "type": "folder", "full_path": os.path.join(path, f)})
            for f in sorted(files):
                self.items.append({"name": f, "type": "file", "full_path": os.path.join(path, f)})
                
            self.current_path = path
            self.selected_index = -1
            self.scroll_y = 0
            
            # Calculate max scroll
            rows = (len(self.items) + self.cols - 1) // self.cols
            total_height = rows * self.cell_size
            self.max_scroll = max(0, total_height - (self.rect.height - 20))
            
            # Reset action state
            self.renaming_index = -1
            self.edit_rect = None
            self.delete_rect = None
            
        except PermissionError:
            return "ERROR: Access Denied to this directory."
        except Exception as e:
            return f"ERROR: {str(e)}"
        return None

    def _delete_item(self, item):
        try:
            if item["type"] == "folder":
                shutil.rmtree(item["full_path"])
            else:
                os.remove(item["full_path"])
            return self.load_directory(self.current_path)
        except Exception as e:
            return f"Delete Error: {str(e)}"

    def _rename_item(self, item, new_name):
        try:
            if not new_name.strip() or new_name == item["name"]:
                return None
            
            # Ensure proper extension for files so we don't break them and they pass filters
            if item["type"] == "file":
                old_ext = os.path.splitext(item["name"])[1]
                if not new_name.lower().endswith(self.IMAGE_EXTS):
                    new_name += old_ext
                    
            new_path = os.path.join(os.path.dirname(item["full_path"]), new_name)
            os.rename(item["full_path"], new_path)
            return self.load_directory(self.current_path)
        except Exception as e:
            return f"Rename Error: {str(e)}"

    def handle_event(self, event):
        """Processes clicks and keyboard inputs."""
        if self.renaming_index != -1:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    item = self.items[self.renaming_index]
                    err = self._rename_item(item, self.rename_text)
                    self.renaming_index = -1
                    return "error" if err else "nav", err
                elif event.key == pygame.K_ESCAPE:
                    self.renaming_index = -1
                    return None, None
                elif event.key == pygame.K_BACKSPACE:
                    self.rename_text = self.rename_text[:-1]
                else:
                    self.rename_text += event.unicode
            return None, None

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            
            # Check action buttons first
            if event.button == 1 and self.edit_rect and self.delete_rect:
                if self.edit_rect.collidepoint(mx, my):
                    self.renaming_index = self.selected_index
                    self.rename_text = self.items[self.selected_index]["name"]
                    return None, None
                elif self.delete_rect.collidepoint(mx, my):
                    item = self.items[self.selected_index]
                    if item["name"] != "..":
                        err = self._delete_item(item)
                        return "error" if err else "nav", err
            
            if self.rect.collidepoint(mx, my):
                if event.button == 4: # Scroll Up
                    self.scroll_y = max(0, self.scroll_y - 20)
                elif event.button == 5: # Scroll Down
                    self.scroll_y = min(self.max_scroll, self.scroll_y + 20)
                elif event.button == 1:
                    # Adjust click for scroll offset
                    rel_x = mx - self.rect.x - 10
                    rel_y = my - self.rect.y - 10 + self.scroll_y
                    
                    col = rel_x // self.cell_size
                    row = rel_y // self.cell_size
                    idx = row * self.cols + col
                    
                    if 0 <= idx < len(self.items):
                        if self.selected_index == idx:
                            item = self.items[idx]
                            if item["type"] == "folder":
                                err = self.load_directory(item["full_path"])
                                return "error" if err else "nav", err
                            else:
                                return "select", item
                        else:
                            self.selected_index = idx
                            self.renaming_index = -1
                            self.edit_rect = None
                            self.delete_rect = None
                            return "select", self.items[idx]
        return None, None

    def draw(self):
        """Renders the grid with scrolling and clipping."""
        self.renderer.draw_dithered_rect(self.rect)
        self.renderer.draw_retro_border(self.rect)
        
        # Clipping area
        self.screen.set_clip(self.rect.inflate(-2, -2))
        
        for i, item in enumerate(self.items):
            row = i // self.cols
            col = i % self.cols
            
            x = self.rect.x + 10 + col * self.cell_size
            y = self.rect.y + 10 + row * self.cell_size - self.scroll_y
            
            # Skip drawing if off-screen (optimization)
            if y + self.cell_size < self.rect.y or y > self.rect.y + self.rect.height:
                continue
                
            if i == self.selected_index:
                pygame.draw.rect(self.screen, self.renderer.COLORS["highlight"], (x, y, self.cell_size-5, self.cell_size-5))
                self.renderer.draw_retro_border(pygame.Rect(x, y, self.cell_size-5, self.cell_size-5))
                
                # Draw Action Icons (Edit / Delete) on top if not ".."
                if self.renaming_index == -1 and item["name"] != "..":
                    self.edit_rect = pygame.Rect(x + 5, y + 5, 16, 16)
                    self.delete_rect = pygame.Rect(x + self.cell_size - 26, y + 5, 16, 16)
                    
                    edit_img = self.icons.get("options")
                    trash_img = self.icons.get("trash")
                    
                    if edit_img:
                        pygame.draw.rect(self.screen, self.renderer.COLORS["background"], self.edit_rect)
                        self.renderer.draw_retro_border(self.edit_rect, 1)
                        self.screen.blit(pygame.transform.scale(edit_img, (12, 12)), (x + 7, y + 7))
                        
                    if trash_img:
                        pygame.draw.rect(self.screen, self.renderer.COLORS["background"], self.delete_rect)
                        self.renderer.draw_retro_border(self.delete_rect, 1)
                        self.screen.blit(pygame.transform.scale(trash_img, (12, 12)), (x + self.cell_size - 24, y + 7))
            
            icon_name = "bookmark" if item["type"] == "folder" else "mail-closed"
            if item["name"] == "..": icon_name = "level-up"
            
            icon_img = self.icons.get(icon_name)
            if icon_img:
                scaled = pygame.transform.scale(icon_img, (32, 32))
                self.screen.blit(scaled, (x + (self.cell_size-32)//2 - 2, y + 10))
            
            # Rendering Name or Rename Input
            if i == self.renaming_index:
                input_rect = pygame.Rect(x + 2, y + 45, self.cell_size - 9, 20)
                pygame.draw.rect(self.screen, self.renderer.COLORS["background"], input_rect)
                self.renderer.draw_retro_border(input_rect, 1)
                
                # Blinking cursor
                cursor = "_" if (pygame.time.get_ticks() // 500) % 2 else ""
                
                # Scroll text if too long
                disp_txt = self.rename_text + cursor
                while self.font.size(disp_txt)[0] > input_rect.width - 4:
                    disp_txt = disp_txt[1:]
                    
                input_surf = self.font.render(disp_txt, True, self.renderer.COLORS["text"])
                self.screen.blit(input_surf, (input_rect.x + 2, input_rect.y + 2))
            else:
                display_name = item["name"]
                if len(display_name) > 10:
                    display_name = display_name[:8] + ".."
                
                line_color = self.renderer.COLORS["text"] if item["type"] == "folder" else (180, 180, 200)
                name_surf = self.font.render(display_name, True, line_color)
                nx = x + (self.cell_size - name_surf.get_width()) // 2 - 2
                self.screen.blit(name_surf, (nx, y + 45))
            
        self.screen.set_clip(None)
