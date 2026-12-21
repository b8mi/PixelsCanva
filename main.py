import re
import tkinter as tk
from collections import deque
from tkinter import ttk, filedialog, colorchooser, messagebox

from PIL import Image

PANEL = "#151b25"
BG = "#0d1118"
PANEL_LIGHT = "#1c2532"
LINE = "#293444"
TEXT = "#edf2f7"
MUTED = "#8d9bad"
ACCENT = "#76e3c2"
WHITE = "#ffffff"


class PixelCanvas:
    """Tkinter pixel art editor with native-resolution PNG export."""

    # Initialization and configuration

    def __init__(self, root):
        self.root = root
        self.configure_window()
        self.initialize_state()
        self.initialize_variables()
        self.configure_styles()
        self.build_interface()
        self.draw_canvas()
        self.bind_events()

    def configure_window(self):
        self.root.title("Pixel Canvas")
        self.root.geometry("1180x760")
        self.root.minsize(940, 640)
        self.root.configure(bg=BG)

    def initialize_state(self):
        self.width = 16
        self.height = 16
        self.cell_size = 26
        self.offset_x = 24
        self.offset_y = 24
        self.selected_color = "#20242d"
        self.tool = "brush"
        self.drawing = False
        self.last_pixel = None
        self.pixels = self.blank_pixels(self.width, self.height)
        self.rectangles = []
        self.palette_buttons = []

    def initialize_variables(self):
        self.width_value = tk.StringVar(value=str(self.width))
        self.height_value = tk.StringVar(value=str(self.height))
        self.hex_value = tk.StringVar(value=self.selected_color.upper())
        self.status_value = tk.StringVar(value="Ready to create")
        self.size_value = tk.StringVar(value=f"{self.width} × {self.height}")
        self.zoom_value = tk.StringVar(value="100%")
        self.palette = [
            "#20242d", "#ffffff", "#929aa5", "#d8dee8",
            "#e84c4c", "#f18a45", "#f4c84a", "#8fc95b",
            "#39b98a", "#42c6cf", "#4d83e6", "#8668d8",
            "#d56bc7", "#f08fa8", "#9a674b", "#354b68"
        ]

    def configure_styles(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("Pixel.TSpinbox", fieldbackground=PANEL_LIGHT, background=PANEL_LIGHT,
                             foreground=TEXT, arrowcolor=TEXT, bordercolor=LINE, lightcolor=LINE,
                             darkcolor=LINE, padding=6)

    def bind_events(self):
        self.canvas.bind("<Configure>", self.canvas_resized)
        self.canvas.bind("<Button-1>", self.start_action)
        self.canvas.bind("<B1-Motion>", self.drag_action)
        self.canvas.bind("<ButtonRelease-1>", self.stop_action)
        for key in ("<Control-s>", "<Control-S>"):
            self.root.bind(key, lambda event: self.save_image())
        for key in ("<Control-n>", "<Control-N>"):
            self.root.bind(key, lambda event: self.clear_canvas())
        for key, tool in (("b", "brush"), ("e", "eraser"), ("g", "fill"), ("i", "picker")):
            self.root.bind(key, lambda event, tool=tool: self.set_tool(tool))

    # Reusable widgets

    def make_button(self, parent, label, action, background, foreground, compact=False):
        return tk.Button(parent, text=label, command=action, bg=background, fg=foreground,
                         activebackground=background, activeforeground=foreground,
                         relief="flat", bd=0, cursor="hand2",
                         font=("Segoe UI", 8 if compact else 9, "bold"),
                         padx=9 if compact else 10, pady=6 if compact else 9)

    def section_label(self, parent, value, top=20):
        tk.Label(parent, text=value.upper(), bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=16, pady=(top, 10))

    # Interface layout

    def build_interface(self):
        self.build_header()
        self.build_workspace()
        self.build_footer()

    def build_header(self):
        header = tk.Frame(self.root, bg=BG, height=76)
        header.pack(fill="x", padx=24, pady=(16, 12))
        header.pack_propagate(False)

        mark = tk.Canvas(header, width=42, height=42, bg=BG, highlightthickness=0)
        mark.pack(side="left", pady=5)
        for x, y, color in [(4, 4, ACCENT), (18, 4, "#4d83e6"), (4, 18, "#8668d8"), (18, 18, "#f18a45")]:
            mark.create_rectangle(x, y, x + 11, y + 11, fill=color, outline="")
        title_area = tk.Frame(header, bg=BG)
        title_area.pack(side="left", padx=(10, 0))
        tk.Label(title_area, text="PIXEL CANVAS", bg=BG, fg=TEXT,
                 font=("Segoe UI", 16, "bold")).pack(anchor="w")
        tk.Label(title_area, text="A tiny studio for pixel-sized ideas", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(1, 0))

        right_head = tk.Frame(header, bg=BG)
        right_head.pack(side="right", pady=8)
        tk.Label(right_head, text="PNG EXPORT  ·  NATIVE RESOLUTION", bg=BG, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(side="right", padx=(12, 0))
        tk.Label(right_head, text="●", bg=BG, fg=ACCENT, font=("Segoe UI", 10)).pack(side="right")

    def build_workspace(self):
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=1)

        self.left_panel = tk.Frame(body, bg=PANEL, width=176, highlightthickness=1, highlightbackground=LINE)
        self.left_panel.grid(row=0, column=0, sticky="nsw", padx=(0, 12))
        self.left_panel.grid_propagate(False)
        self.build_tools(self.left_panel)

        center = tk.Frame(body, bg=BG)
        center.grid(row=0, column=1, sticky="nsew")
        center.grid_rowconfigure(1, weight=1)
        center.grid_columnconfigure(0, weight=1)
        self.build_canvas_header(center)
        self.build_canvas_area(center)

        right_panel = tk.Frame(body, bg=PANEL, width=220, highlightthickness=1, highlightbackground=LINE)
        right_panel.grid(row=0, column=2, sticky="nse", padx=(12, 0))
        right_panel.grid_propagate(False)
        self.build_palette(right_panel)

    def build_footer(self):
        footer = tk.Frame(self.root, bg=BG, height=30)
        footer.pack(fill="x", padx=25, pady=(0, 10))
        footer.pack_propagate(False)
        tk.Label(footer, textvariable=self.status_value, bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="left")
        tk.Label(footer, text="B brush   E eraser   G fill   I picker   Ctrl + S save",
                 bg=BG, fg="#69788b", font=("Segoe UI", 8)).pack(side="right")

    def build_canvas_header(self, parent):
        bar = tk.Frame(parent, bg=PANEL, height=58, highlightthickness=1, highlightbackground=LINE)
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        bar.pack_propagate(False)
        left = tk.Frame(bar, bg=PANEL)
        left.pack(side="left", fill="y", padx=16)
        tk.Label(left, text="WORKSPACE", bg=PANEL, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(10, 0))
        tk.Label(left, textvariable=self.size_value, bg=PANEL, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w")

        zoom = tk.Frame(bar, bg=PANEL)
        zoom.pack(side="right", padx=12, pady=10)
        self.make_button(zoom, "−", lambda: self.change_zoom(-2), PANEL_LIGHT, TEXT, compact=True).pack(side="left", padx=2)
        tk.Label(zoom, textvariable=self.zoom_value, bg=PANEL, fg=MUTED,
                 width=5, font=("Segoe UI", 8, "bold")).pack(side="left")
        self.make_button(zoom, "+", lambda: self.change_zoom(2), PANEL_LIGHT, TEXT, compact=True).pack(side="left", padx=2)

    def build_canvas_area(self, parent):
        stage = tk.Frame(parent, bg="#0a0e14", highlightthickness=1, highlightbackground=LINE)
        stage.grid(row=1, column=0, sticky="nsew")
        stage.grid_rowconfigure(0, weight=1)
        stage.grid_columnconfigure(0, weight=1)
        self.canvas = tk.Canvas(stage, bg="#0a0e14", highlightthickness=0, cursor="crosshair")
        self.canvas.grid(row=0, column=0, sticky="nsew")
        ybar = ttk.Scrollbar(stage, orient="vertical", command=self.canvas.yview)
        xbar = ttk.Scrollbar(stage, orient="horizontal", command=self.canvas.xview)
        ybar.grid(row=0, column=1, sticky="ns")
        xbar.grid(row=1, column=0, sticky="ew")
        self.canvas.configure(xscrollcommand=xbar.set, yscrollcommand=ybar.set)

    # Tools and canvas controls

    def build_tools(self, parent):
        self.build_tool_buttons(parent)
        self.build_dimension_controls(parent)
        self.build_action_buttons(parent)

    def build_tool_buttons(self, parent):
        self.section_label(parent, "Tools", 18)
        self.tool_buttons = {}
        tool_data = [("brush", "✎", "Brush", "B"), ("eraser", "▱", "Eraser", "E"),
                     ("fill", "▨", "Bucket fill", "G"), ("picker", "⌕", "Color picker", "I")]
        for key, symbol, name, shortcut in tool_data:
            button = tk.Button(parent, text=f"{symbol}   {name:<13} {shortcut}", anchor="w",
                               command=lambda item=key: self.set_tool(item),
                               bg=PANEL_LIGHT, fg=TEXT, activebackground="#293647",
                               activeforeground=TEXT, relief="flat", bd=0,
                               font=("Segoe UI", 9), padx=12, pady=11, cursor="hand2")
            button.pack(fill="x", padx=12, pady=3)
            self.tool_buttons[key] = button

    def build_dimension_controls(self, parent):
        self.section_label(parent, "Canvas", 28)
        size_frame = tk.Frame(parent, bg=PANEL)
        size_frame.pack(fill="x", padx=13)
        tk.Label(size_frame, text="Width", bg=PANEL, fg=MUTED, font=("Segoe UI", 8)).grid(row=0, column=0, sticky="w")
        tk.Label(size_frame, text="Height", bg=PANEL, fg=MUTED, font=("Segoe UI", 8)).grid(row=0, column=1, sticky="w", padx=(8, 0))
        self.width_box = ttk.Spinbox(size_frame, from_=1, to=128, width=5, textvariable=self.width_value, style="Pixel.TSpinbox")
        self.height_box = ttk.Spinbox(size_frame, from_=1, to=128, width=5, textvariable=self.height_value, style="Pixel.TSpinbox")
        self.width_box.grid(row=1, column=0, sticky="ew", pady=(5, 0))
        self.height_box.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=(5, 0))
        size_frame.grid_columnconfigure(0, weight=1)
        size_frame.grid_columnconfigure(1, weight=1)

        self.make_button(parent, "Apply dimensions", self.resize_canvas, ACCENT, BG).pack(fill="x", padx=13, pady=(10, 4))
        tk.Label(parent, text="1–128 pixels per side", bg=PANEL, fg="#718096",
                 font=("Segoe UI", 8)).pack(anchor="w", padx=15, pady=(1, 0))

    def build_action_buttons(self, parent):
        self.section_label(parent, "Actions", 25)
        self.make_button(parent, "Clear canvas", self.clear_canvas, PANEL_LIGHT, TEXT).pack(fill="x", padx=13, pady=3)
        self.make_button(parent, "Save as PNG  ↗", self.save_image, "#263d3a", ACCENT).pack(fill="x", padx=13, pady=(7, 4))

    # Palette and color controls

    def build_palette(self, parent):
        self.build_color_preview(parent)
        self.build_palette_swatches(parent)
        self.build_custom_color_controls(parent)
        self.build_pixel_tip(parent)

    def build_color_preview(self, parent):
        self.section_label(parent, "Color", 18)
        selected = tk.Frame(parent, bg=PANEL)
        selected.pack(fill="x", padx=15)
        self.color_preview = tk.Frame(selected, bg=self.selected_color, width=48, height=48,
                                      highlightthickness=1, highlightbackground="#536174")
        self.color_preview.pack(side="left")
        self.color_preview.pack_propagate(False)
        color_info = tk.Frame(selected, bg=PANEL)
        color_info.pack(side="left", padx=10, fill="y")
        tk.Label(color_info, text="CURRENT COLOR", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 7, "bold")).pack(anchor="w", pady=(5, 3))
        tk.Label(color_info, textvariable=self.hex_value, bg=PANEL, fg=TEXT,
                 font=("Consolas", 10, "bold")).pack(anchor="w")

    def build_palette_swatches(self, parent):
        self.section_label(parent, "Palette", 25)
        palette_grid = tk.Frame(parent, bg=PANEL)
        palette_grid.pack(padx=13, anchor="w")
        for index, color in enumerate(self.palette):
            button = tk.Button(palette_grid, bg=color, activebackground=color, relief="flat", bd=0,
                               width=3, height=1, cursor="hand2",
                               command=lambda value=color: self.set_color(value))
            button.grid(row=index // 4, column=index % 4, padx=4, pady=5, ipadx=3, ipady=5)
            self.palette_buttons.append((button, color))

    def build_custom_color_controls(self, parent):
        self.section_label(parent, "Custom color", 25)
        hex_row = tk.Frame(parent, bg=PANEL)
        hex_row.pack(fill="x", padx=14)
        self.hex_entry = tk.Entry(hex_row, textvariable=self.hex_value, bg=PANEL_LIGHT, fg=TEXT,
                                  insertbackground=TEXT, relief="flat", bd=0,
                                  font=("Consolas", 10), width=10)
        self.hex_entry.pack(side="left", fill="x", expand=True, ipady=9, padx=(0, 6))
        self.make_button(hex_row, "Use", self.apply_hex, ACCENT, BG, compact=True).pack(side="left")
        self.make_button(parent, "Choose from color wheel…", self.choose_color, PANEL_LIGHT, TEXT).pack(fill="x", padx=14, pady=(8, 0))

    def build_pixel_tip(self, parent):
        note = tk.Frame(parent, bg=PANEL_LIGHT, highlightthickness=1, highlightbackground=LINE)
        note.pack(fill="x", padx=13, pady=(28, 12), side="bottom")
        tk.Label(note, text="PIXEL TIP", bg=PANEL_LIGHT, fg=ACCENT,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=10, pady=(9, 3))
        tk.Label(note, text="Each square becomes one pixel in your exported PNG.",
                 bg=PANEL_LIGHT, fg=MUTED, justify="left", wraplength=175,
                 font=("Segoe UI", 8)).pack(anchor="w", padx=10, pady=(0, 10))

    def set_color(self, color):
        self.selected_color = color.lower()
        self.hex_value.set(self.selected_color.upper())
        self.color_preview.configure(bg=self.selected_color)
        for button, value in self.palette_buttons:
            button.configure(highlightthickness=2 if value == self.selected_color else 0,
                             highlightbackground=ACCENT, highlightcolor=ACCENT)
        self.status_value.set(f"Selected {self.selected_color.upper()}")

    def choose_color(self):
        result = colorchooser.askcolor(color=self.selected_color, title="Choose a pixel color", parent=self.root)
        if result and result[1]:
            self.set_color(result[1])

    def apply_hex(self):
        value = self.hex_value.get().strip()
        if not value.startswith("#"):
            value = "#" + value
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
            messagebox.showerror("Invalid color", "Enter a hex color like #4D83E6.", parent=self.root)
            return
        self.set_color(value)

    def set_tool(self, tool):
        self.tool = tool
        for key, button in self.tool_buttons.items():
            bg, fg = ("#28433f", ACCENT) if key == tool else (PANEL_LIGHT, TEXT)
            button.configure(bg=bg, fg=fg)
        self.status_value.set(f"{tool.title()} tool selected")
        self.canvas.configure(cursor="crosshair" if tool != "picker" else "tcross")

    # Canvas state, layout and rendering

    @staticmethod
    def blank_pixels(width, height):
        return [[WHITE] * width for _ in range(height)]

    def board_offsets(self):
        board_width = self.width * self.cell_size
        board_height = self.height * self.cell_size
        return (
            max(24, (self.canvas.winfo_width() - board_width) // 2),
            max(24, (self.canvas.winfo_height() - board_height) // 2)
        )

    def draw_canvas(self):
        self.canvas.delete("all")
        self.rectangles = []
        board_width = self.width * self.cell_size
        board_height = self.height * self.cell_size
        self.offset_x, self.offset_y = self.board_offsets()
        for row in range(self.height):
            line = []
            y1 = self.offset_y + row * self.cell_size
            for col in range(self.width):
                x1 = self.offset_x + col * self.cell_size
                item = self.canvas.create_rectangle(
                    x1, y1, x1 + self.cell_size, y1 + self.cell_size,
                    fill=self.pixels[row][col], outline="#d5dbe4", width=1
                )
                line.append(item)
            self.rectangles.append(line)
        region_width = max(self.canvas.winfo_width(), board_width + self.offset_x * 2)
        region_height = max(self.canvas.winfo_height(), board_height + self.offset_y * 2)
        self.canvas.configure(scrollregion=(0, 0, region_width, region_height))
        self.size_value.set(f"{self.width} × {self.height}")
        self.zoom_value.set(f"{round(self.cell_size / 26 * 100)}%")
        self.width_value.set(str(self.width))
        self.height_value.set(str(self.height))

    def canvas_resized(self, event=None):
        if not hasattr(self, "canvas"):
            return
        new_x, new_y = self.board_offsets()
        if new_x != self.offset_x or new_y != self.offset_y:
            self.offset_x = new_x
            self.offset_y = new_y
            self.draw_canvas()

    def change_zoom(self, amount):
        self.cell_size = max(10, min(42, self.cell_size + amount))
        self.draw_canvas()

    def resize_canvas(self):
        try:
            new_width = int(self.width_value.get())
            new_height = int(self.height_value.get())
        except ValueError:
            messagebox.showerror("Invalid dimensions", "Width and height must be whole numbers.", parent=self.root)
            return
        if not 1 <= new_width <= 128 or not 1 <= new_height <= 128:
            messagebox.showerror("Invalid dimensions", "Choose a width and height between 1 and 128.", parent=self.root)
            return
        if new_width < self.width or new_height < self.height:
            if not messagebox.askyesno("Resize canvas", "The smaller dimensions will crop pixels outside the new canvas. Continue?", parent=self.root):
                return
        updated = self.blank_pixels(new_width, new_height)
        for row in range(min(self.height, new_height)):
            for col in range(min(self.width, new_width)):
                updated[row][col] = self.pixels[row][col]
        self.width = new_width
        self.height = new_height
        self.pixels = updated
        self.draw_canvas()
        self.status_value.set(f"Canvas resized to {self.width} × {self.height}")

    # Drawing tools

    def pixel_at(self, event):
        x = self.canvas.canvasx(event.x) - self.offset_x
        y = self.canvas.canvasy(event.y) - self.offset_y
        col = int(x // self.cell_size)
        row = int(y // self.cell_size)
        if 0 <= row < self.height and 0 <= col < self.width:
            return row, col
        return None

    def paint_pixel(self, row, col):
        value = WHITE if self.tool == "eraser" else self.selected_color
        if self.pixels[row][col] == value:
            return
        self.pixels[row][col] = value
        self.canvas.itemconfigure(self.rectangles[row][col], fill=value)
        self.last_pixel = (row, col)
        self.status_value.set(f"Editing pixel  {col + 1}, {row + 1}")

    def paint_line(self, start, end):
        row, col = start
        end_row, end_col = end
        change_col = abs(end_col - col)
        step_col = 1 if col < end_col else -1
        change_row = -abs(end_row - row)
        step_row = 1 if row < end_row else -1
        error = change_col + change_row
        while True:
            self.paint_pixel(row, col)
            if row == end_row and col == end_col:
                break
            twice_error = 2 * error
            if twice_error >= change_row:
                error += change_row
                col += step_col
            if twice_error <= change_col:
                error += change_col
                row += step_row

    def fill_area(self, row, col):
        target = self.pixels[row][col]
        replacement = self.selected_color
        if target == replacement:
            return
        pending = deque([(row, col)])
        self.pixels[row][col] = replacement
        while pending:
            current_row, current_col = pending.popleft()
            for next_row, next_col in ((current_row - 1, current_col), (current_row + 1, current_col),
                                       (current_row, current_col - 1), (current_row, current_col + 1)):
                if 0 <= next_row < self.height and 0 <= next_col < self.width:
                    if self.pixels[next_row][next_col] == target:
                        self.pixels[next_row][next_col] = replacement
                        pending.append((next_row, next_col))
        self.draw_canvas()
        self.status_value.set("Area filled")

    # Mouse interaction

    def start_action(self, event):
        point = self.pixel_at(event)
        if point is None:
            return
        if self.tool == "fill":
            self.fill_area(point[0], point[1])
        elif self.tool == "picker":
            self.set_color(self.pixels[point[0]][point[1]])
            self.set_tool("brush")
        else:
            self.drawing = True
            self.last_pixel = None
            self.paint_pixel(point[0], point[1])

    def drag_action(self, event):
        if not self.drawing:
            return
        point = self.pixel_at(event)
        if point is not None:
            if self.last_pixel is None:
                self.paint_pixel(point[0], point[1])
            else:
                self.paint_line(self.last_pixel, point)

    def stop_action(self, event=None):
        self.drawing = False
        self.last_pixel = None

    # File and canvas actions

    def save_image(self):
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Save pixel art",
            defaultextension=".png",
            initialfile="my-pixel-art.png",
            filetypes=[("PNG image", "*.png")]
        )
        if not path:
            return
        image = Image.new("RGB", (self.width, self.height), WHITE)
        for row in range(self.height):
            for col in range(self.width):
                image.putpixel((col, row), tuple(int(self.pixels[row][col][index:index + 2], 16) for index in (1, 3, 5)))
        if not path.lower().endswith(".png"):
            path += ".png"
        try:
            image.save(path, "PNG")
            self.status_value.set(f"Saved PNG  ·  {path}")
        except OSError as error:
            messagebox.showerror("Could not save image", str(error), parent=self.root)

    def clear_canvas(self):
        if not messagebox.askyesno("Clear canvas", "Clear every pixel and start fresh?", parent=self.root):
            return
        self.pixels = self.blank_pixels(self.width, self.height)
        self.draw_canvas()
        self.status_value.set("Canvas cleared")


def main():
    root = tk.Tk()
    PixelCanvas(root)
    root.mainloop()


if __name__ == "__main__":
    main()
