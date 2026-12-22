"""Задание 2. Выбор координат и сохранение точечной диаграммы."""
from datetime import datetime
import os
import tkinter as tk
from tkinter import messagebox

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from PIL import Image, ImageTk

import dataset

STUDENT_ID = os.getenv("PRACTICE_STUDENT_ID", "").strip()
if STUDENT_ID and not (
    STUDENT_ID.isascii() and STUDENT_ID.isdigit()
    and len(STUDENT_ID) >= 6 and STUDENT_ID.strip("0")
):
    raise ValueError("PRACTICE_STUDENT_ID должен содержать не менее шести цифр и не состоять из одних нулей.")
MARKERS = ("^", ">", "o", "s", "P", "h", "*", "H", "<")
NAVY, INK, SURFACE = "#172943", "#243951", "#eef2f6"
ACCENT, PALE = "#aa263a", "#fbe3e6"


def digit_root(number):
    while len(number) > 1:
        number = str(sum(int(digit) for digit in number))
    return int(number)


ROOT_DIGIT = digit_root(STUDENT_ID) if STUDENT_ID else 1
MARKER = MARKERS[ROOT_DIGIT - 1]


def button(parent, text, command, bg="white", fg=INK):
    return tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                     activebackground=PALE, activeforeground=INK,
                     relief="flat", borderwidth=1, highlightthickness=0,
                     cursor="hand2", font=("Arial", 10), pady=5, padx=4)


class ScatterApp(tk.Tk):
    columns = dataset.NUMERIC
    version = "Точечная диаграмма"

    def __init__(self):
        super().__init__()
        self.title(f"Продажи видеоигр  •  {self.version}")
        self.geometry(f"{min(1120, self.winfo_screenwidth()-40)}x"
                      f"{min(710, self.winfo_screenheight()-90)}")
        self.minsize(850, 555)
        self.configure(bg=SURFACE)
        self.x, self.y = dataset.NUMERIC[:2]
        self.status = tk.StringVar()
        self.pending = None
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)
        header = tk.Frame(self, bg=NAVY)
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        tk.Label(header, text="Продажи видеоигр", font=("Arial", 15, "bold"),
                 bg=NAVY, fg="white").pack(side="left", padx=16, pady=13)
        self.toolbar(header)
        left = tk.Frame(self, bg=SURFACE)
        left.grid(row=1, column=0, sticky="nsew", padx=(12, 8), pady=10)
        tk.Label(left, text="ОСЬ Y", bg=SURFACE, fg=INK,
                 font=("Arial", 10, "bold")).pack(pady=(0, 4))
        bottom = tk.Frame(self, bg=SURFACE)
        bottom.grid(row=2, column=1, sticky="ew", padx=(2, 12))
        tk.Label(bottom, text="ОСЬ X", bg=SURFACE, fg=INK,
                 font=("Arial", 10, "bold")).grid(row=0, column=0, rowspan=2, padx=6)
        self.buttons = {"x": {}, "y": {}}
        for i, name in enumerate(self.columns):
            yb = button(left, dataset.LABELS[name], lambda col=name: self.select("y", col))
            yb.pack(fill="both", expand=True, pady=2)
            xb = button(bottom, dataset.LABELS[name], lambda col=name: self.select("x", col))
            xb.grid(row=i // 5, column=i % 5 + 1, sticky="ew", padx=2, pady=2)
            bottom.columnconfigure(i % 5 + 1, weight=1, uniform="axis")
            self.buttons["x"][name], self.buttons["y"][name] = xb, yb
        self.save_button = button(self, "Сохранить", self.save, ACCENT, "white")
        self.save_button.grid(row=2, column=0, padx=(12, 8), sticky="nsew", pady=2)
        tk.Label(self, textvariable=self.status, anchor="w", bg=SURFACE,
                 fg="#455c73", font=("Arial", 10)).grid(
            row=3, column=0, columnspan=2, sticky="ew", padx=12, pady=7)
        self.canvas = tk.Canvas(self, bg="white", highlightthickness=0, width=1, height=1)
        self.canvas.grid(row=1, column=1, padx=(3, 12), pady=12, sticky="nsew")
        self.item = self.canvas.create_image(0, 0, anchor="nw")
        self.canvas.bind("<Configure>", self.schedule)
        self.bind("<Control-s>", lambda event: self.save())

    def toolbar(self, header):
        tk.Label(header, text=self.version, fg="white", bg=NAVY,
                 font=("Arial", 11)).pack(side="right", padx=16)

    def schedule(self, event):
        if self.pending is not None:
            self.after_cancel(self.pending)
        self.pending = self.after(90, self.render)

    def select(self, axis, name):
        setattr(self, axis, name)
        self.render()

    def scatter(self, ax, colors="#aa263a"):
        xs, ys = dataset.df[self.x], dataset.df[self.y]
        ax.scatter(xs, ys, marker=MARKER, s=38, c=colors,
                   linewidths=0, alpha=0.76)
        ax.set(xlabel=dataset.AXES[self.x], ylabel=dataset.AXES[self.y])
        return "Точечная диаграмма", int((xs.notna() & ys.notna()).sum())

    def plot(self, ax):
        return self.scatter(ax)

    def render(self):
        if self.pending is not None:
            self.after_cancel(self.pending)
            self.pending = None
        width, height = self.canvas.winfo_width(), self.canvas.winfo_height()
        if min(width, height) < 10:
            return
        for axis, group in self.buttons.items():
            for name, widget in group.items():
                selected = getattr(self, axis) == name
                widget.configure(bg=NAVY if selected else "white",
                                 fg="white" if selected else INK)
        fig = Figure(figsize=((width + 0.1) / 100, (height + 0.1) / 100), dpi=100,
                     layout="constrained")
        fig.get_layout_engine().set(w_pad=0.18, h_pad=0.12)
        agg = FigureCanvasAgg(fig)
        ax = fig.add_subplot()
        ax.set_axisbelow(True)
        ax.grid(True, color="#e3eaf0", linewidth=0.8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["bottom", "left"]].set_color("#bccbd7")
        ax.tick_params(length=0, colors=INK, pad=6)
        for label in (ax.xaxis.label, ax.yaxis.label):
            label.set_color(INK)
            label.set_fontsize(11)
            label.set_weight("bold")
        title, count = self.plot(ax)
        ax.set_title(title, loc="left", fontsize=13, color=NAVY, weight="bold", pad=12)
        agg.draw()
        self.base = Image.frombytes(
            "RGBA", agg.get_width_height(), agg.buffer_rgba().tobytes()).convert("RGB")
        fig.clear()
        self.show_plot()
        self.status.set(f"X — {dataset.LABELS[self.x]}     Y — {dataset.LABELS[self.y]}      •      Записей в расчёте — {count:,}".replace(",", " "))

    def show_plot(self):
        self.display(self.base)

    def display(self, image):
        self.image = image
        self.photo = ImageTk.PhotoImage(image)
        self.canvas.itemconfigure(self.item, image=self.photo)

    def save(self):
        if self.pending is not None or not hasattr(self, "image"):
            self.render()
        path = dataset.ROOT / datetime.now().strftime("graph%H_%M_%S.png")
        try:
            self.image.save(path)
        except OSError as exc:
            messagebox.showerror("Не удалось сохранить график", str(exc), parent=self)
            return
        self.status.set(f"График сохранён в папке проекта  •  {path.name}")
        return path


if __name__ == "__main__":
    ScatterApp().mainloop()
