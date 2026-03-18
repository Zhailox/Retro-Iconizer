import os

class TerminalLogic:
    """
    Handles terminal command parsing and execution.
    Communicates with the app controller and image processor.
    """
    
    def __init__(self, controller):
        self.controller = controller
        self.current_dir = os.getcwd()
        self.history = []

    def execute_command(self, cmd_string):
        """Parses and executes a command string."""
        if not cmd_string.strip():
            return ""

        parts = cmd_string.split()
        cmd = parts[0].lower()
        args = parts[1:]

        self.history.append(cmd_string)

        if cmd == "ls":
            return self._ls()
        elif cmd == "cd":
            return self._cd(args)
        elif cmd == "mkdir":
            return self._mkdir(args)
        elif cmd == "convert":
            return self._convert(args)
        elif cmd == "meta":
            return self._meta(args)
        elif cmd == "api":
            return self._api(args)
        elif cmd == "format":
            return self._format(args)
        elif cmd == "color":
            return self._color(args)
        elif cmd == "help":
            return self._help()
        elif cmd == "clear":
            self.controller.terminal_ui.buffer = []
            return "Buffer cleared."
        else:
            return f"Unknown command: {cmd}. Type 'help' for assistance."

    def _ls(self):
        try:
            items = os.listdir(self.current_dir)
            return "\n".join(items)
        except Exception as e:
            return f"Error: {str(e)}"

    def _cd(self, args):
        if not args:
            return self.current_dir
        
        target = args[0]
        try:
            # Note: We don't actually os.chdir to keep the app environment stable
            # but we track a virtual current directory for user navigation
            new_path = os.path.abspath(os.path.join(self.current_dir, target))
            if os.path.isdir(new_path):
                self.current_dir = new_path
                return f"Directory changed to: {self.current_dir}"
            else:
                return f"Directory not found: {target}"
        except Exception as e:
            return f"Error: {str(e)}"

    def _mkdir(self, args):
        if not args:
            return "Usage: mkdir [directory_name]"
        
        target = args[0]
        try:
            path = os.path.join(self.current_dir, target)
            os.makedirs(path, exist_ok=True)
            return f"Directory created: {target}"
        except Exception as e:
            return f"Error: {str(e)}"

    def _convert(self, args):
        # Expected: convert [file] -res [sizes separated by comma]
        if not args:
            return "Usage: convert [file] -res [sizes...]"
        
        filename = args[0]
        sizes = None
        
        if "-res" in args:
            idx = args.index("-res")
            if idx + 1 < len(args):
                try:
                    sizes = [int(s) for s in args[idx+1].split(',')]
                except ValueError:
                    return "Error: Sizes must be integers separated by commas (e.g., 16,32,64)"
        
        # This will be handled by the controller to bridge with ImageProcessor
        return self.controller.handle_conversion_cmd(filename, sizes)

    def _meta(self, args):
        if not args:
            # Display meta
            if self.controller.metadata_lines:
                return "\n".join(self.controller.metadata_lines)
            return "No image selected. Cannot display metadata."
            
        if args[0] == "--edit":
            return "Metadata editing UI would open here (integrated in VIEW)."
            
        if args[0] == "set" and len(args) >= 3:
            key = args[1].upper()
            val = " ".join(args[2:])
            if not self.controller.metadata_lines:
                return "No metadata to edit. Select an image first."
                
            updated = False
            for i, line in enumerate(self.controller.metadata_lines):
                if line.startswith(f"{key}:"):
                    self.controller.metadata_lines[i] = f"{key}: {val}"
                    updated = True
                    break
            if not updated:
                self.controller.metadata_lines.insert(0, f"{key}: {val}")
            return f"Metadata '{key}' updated to '{val}'."
            
        return "Usage: meta (view) or meta set [key] [value]"

    def _api(self, args):
        if "--status" in args:
            return "API Status: ONLINE (Internal Link Active)"
        return "Usage: api --status"

    def _format(self, args):
        if not args:
            current = self.controller.settings_ui.get_current_format()
            return f"Current export format: {current}. Usage: format [png|jpg|bmp|ico]"
        
        target = args[0].lower()
        if not target.startswith('.'):
            target = '.' + target
            
        try:
            idx = self.controller.settings_ui.export_formats.index(target)
            self.controller.settings_ui.current_format_idx = idx
            return f"Export format successfully set to {target}"
        except ValueError:
            return f"Unsupported format: {target}. Available: png, jpg, bmp, ico"

    def _color(self, args):
        if not args:
            return "Usage: color [green|amber|white|blue|red]"
        
        color_name = args[0].lower()
        colors = {
            "green": (0, 255, 65),
            "amber": (255, 176, 0),
            "white": (220, 220, 225),
            "blue": (0, 150, 255),
            "red": (255, 50, 50)
        }
        
        if color_name in colors:
            self.controller.renderer.COLORS["text"] = colors[color_name]
            return f"Terminal color updated to {color_name}."
        else:
            return f"Unknown color: {color_name}. Available: green, amber, white, blue, red"

    def _help(self):
        return (
            "Available Commands:\n"
            "  ls              - List files in current directory\n"
            "  cd [path]       - Change directory\n"
            "  mkdir [name]    - Create a new directory\n"
            "  convert [f] -res [s] - Convert file to .ico with custom sizes\n"
            "  color [name]    - Change terminal text color\n"
            "  format [ext]    - Set default export format (png/jpg/bmp/ico)\n"
            "  meta            - View image metadata\n"
            "  meta set [k] [v]- Edit image metadata keys\n"
            "  api --status    - Check internal API status\n"
            "  clear           - Clear terminal screen\n"
            "  help            - Show this message"
        )
