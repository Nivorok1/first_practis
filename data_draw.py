"""Задание 4. Рисование поверх графика и одноуровневая отмена."""
import tkinter as tk
from tkinter import colorchooser
from PIL import Image, ImageDraw

from data_scatter import NAVY, PALE, ROOT_DIGIT, STUDENT_ID, button
from data_visual import VisualApp

PEN_SIZE = ROOT_DIGIT // 2 + 5
DIGITS = STUDENT_ID[-6:]
RGB = (tuple(int(DIGITS[i:i + 2]) for i in (0, 2, 4))
       if DIGITS else (12, 68, 49))
PEN_COLOR = "#%02x%02x%02x" % RGB


class DrawApp(VisualApp):
    version = "Пометки на графике"

    def __init__(self):
        super().__init__()
        self.enabled = False
        self.layer = self.previous = self.last_point = None
        self.color = PEN_COLOR
        self.canvas.bind("<ButtonPress-1>", self.start_line)
        self.canvas.bind("<B1-Motion>", self.move_line)
        self.canvas.bind("<ButtonRelease-1>", self.end_line)
        self.bind("<Button-3>", lambda event: self.set_drawing(False))
        self.bind("<Control-z>", self.undo)
        self.bind("<Control-Z>", self.undo)

    def toolbar(self, header):
        super().toolbar(header)
        self.pen = button(header, "Рисование", lambda: self.set_drawing(not self.enabled))
        self.pen.pack(side="left", padx=8)
        tk.Label(header, text="Толщина", fg="white", bg=NAVY,
                 font=("Arial", 10)).pack(side="left", padx=(6, 4))
        self.thickness = tk.StringVar(value=str(PEN_SIZE))
        tk.Spinbox(header, from_=1, to=60, width=3, textvariable=self.thickness,
                   font=("Arial", 11)).pack(side="left")
        tk.Label(header, text="Цвет", fg="white", bg=NAVY,
                 font=("Arial", 10)).pack(side="left", padx=(12, 4))
        self.swatch = button(header, "", self.choose_color, PEN_COLOR)
        self.swatch.configure(width=2, highlightthickness=1,
                              highlightbackground="white", activebackground=PEN_COLOR)
        self.swatch.pack(side="left", padx=(3, 10))
        self.undo_button = button(header, "Отменить  Ctrl+Z", self.undo)
        self.undo_button.configure(state="disabled")
        self.undo_button.pack(side="left", padx=6)

    def choose_color(self):
        _, color = colorchooser.askcolor(color=self.color, parent=self, title="Цвет кисти")
        if color:
            self.color = color
            self.swatch.configure(bg=color, activebackground=color)

    def set_drawing(self, enabled):
        self.end_line()
        self.enabled = enabled
        self.pen.configure(relief="sunken" if enabled else "flat",
                           bg=PALE if enabled else "white")
        self.canvas.configure(cursor="pencil" if enabled else "")
        if enabled:
            self.canvas.focus_set()

    def reset_layer(self):
        self.set_drawing(False)
        self.layer = self.previous = None
        self.undo_button.configure(state="disabled")

    def select(self, axis, name):
        self.set_drawing(False)
        if getattr(self, axis) == name:
            return
        self.reset_layer()
        super().select(axis, name)

    def flip(self, step):
        self.reset_layer()
        super().flip(step)

    def show_plot(self):
        if self.layer is None:
            self.layer = Image.new("RGBA", self.base.size)
        elif self.layer.size != self.base.size:
            self.end_line()
            self.layer = self.layer.resize(self.base.size)
            if self.previous is not None:
                self.previous = self.previous.resize(self.base.size)
        self.refresh_marks()

    def refresh_marks(self):
        result = self.base.copy()
        result.paste(self.layer, mask=self.layer.getchannel("A"))
        self.display(result)

    def start_line(self, event):
        if not self.enabled or self.layer is None:
            return
        try:
            self.width_px = min(60, max(1, int(self.thickness.get())))
        except ValueError:
            self.width_px = PEN_SIZE
        self.thickness.set(str(self.width_px))
        self.previous = self.layer.copy()
        self.undo_button.configure(state="disabled")
        self.last_point = (event.x, event.y)
        self.move_line(event)

    def move_line(self, event):
        if self.last_point is None:
            return
        x, y = event.x, event.y
        width, height = self.layer.size
        if not (0 <= x < width and 0 <= y < height):
            self.last_point = ()
            return
        draw = ImageDraw.Draw(self.layer)
        if self.last_point:
            draw.line([self.last_point, (x, y)], fill=self.color, width=self.width_px)
        left, top = x - self.width_px // 2, y - self.width_px // 2
        draw.rectangle((left, top, left + self.width_px - 1, top + self.width_px - 1),
                       fill=self.color)
        self.last_point = (x, y)
        self.refresh_marks()

    def end_line(self, event=None):
        if self.last_point is not None:
            self.last_point = None
            self.undo_button.configure(state="normal")

    def undo(self, event=None):
        if self.last_point is None and self.previous is not None:
            self.layer, self.previous = self.previous, None
            self.undo_button.configure(state="disabled")
            self.refresh_marks()
        return "break"


if __name__ == "__main__":
    DrawApp().mainloop()
