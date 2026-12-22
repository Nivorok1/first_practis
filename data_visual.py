"""Задание 3. Тип диаграммы определяется смыслом выбранных полей."""
import tkinter as tk
from tkinter import ttk

from matplotlib import colormaps
from matplotlib.ticker import MaxNLocator
import numpy as np

import dataset
from data_scatter import ScatterApp, NAVY, INK, SURFACE, button

PALETTES = (
    "viridis", "plasma", "inferno", "magma", "cividis", "Greys", "Purples",
    "Blues", "Greens", "Oranges", "Reds", "YlOrBr", "YlOrRd", "OrRd",
    "PuRd", "RdPu", "BuPu", "GnBu", "PuBu", "YlGnBu", "PuBuGn", "BuGn",
    "YlGn", "binary", "gist_yarg", "spring", "summer", "autumn", "winter",
)
PALETTE_NAMES = (
    "Виридис", "Плазма", "Пламя", "Магма", "Цивидис", "Серые", "Фиолетовые",
    "Синие", "Зелёные", "Оранжевые", "Красные", "Жёлто-коричневые",
    "Жёлто-красные", "Оранжево-красные", "Пурпурно-красные",
    "Красно-пурпурные", "Сине-пурпурные", "Зелёно-синие", "Фиолетово-синие",
    "Жёлто-синие", "Бирюзовые", "Сине-зелёные", "Жёлто-зелёные",
    "Чёрно-белая", "Обратная серая", "Весна", "Лето", "Осень", "Зима",
)
PALETTE_LABELS = dict(zip(PALETTES, PALETTE_NAMES, strict=True))
PAGE_SIZE = 12


def chart_type(x, y):
    if x == y:
        return "hist" if x in dataset.NUMERIC else "pie"
    if x in dataset.CATEGORICAL:
        return "bar"
    if y in dataset.CATEGORICAL:
        return "box"
    return "scatter"


def short_label(value, limit=24):
    text = str(int(value)) if isinstance(value, float) else str(value)
    return text if len(text) <= limit else text[:limit - 1] + "…"


class VisualApp(ScatterApp):
    columns = dataset.FEATURES
    version = "Визуализация данных"

    def toolbar(self, header):
        self.page = 0
        tk.Label(header, text="Палитра", bg=NAVY, fg="white",
                 font=("Arial", 10)).pack(side="left", padx=(10, 6))
        self.palette = ttk.Combobox(header, values=PALETTE_NAMES, width=18, state="readonly")
        self.palette.set(PALETTE_LABELS["Reds"])
        self.palette.pack(side="left", padx=(0, 12))
        self.palette.bind("<<ComboboxSelected>>", lambda event: self.render())
        self.pager = tk.Frame(self, bg=SURFACE)
        self.back = button(self.pager, "Назад", lambda: self.flip(-1))
        self.back.pack(side="left")
        self.counter = tk.Label(self.pager, bg=SURFACE, fg=INK)
        self.counter.pack(side="left", padx=8)
        self.forward = button(self.pager, "Далее", lambda: self.flip(1))
        self.forward.pack(side="left")

    def select(self, axis, name):
        self.page = 0
        super().select(axis, name)

    def flip(self, step):
        self.page += step
        self.render()

    def categories(self, column):
        counts = dataset.df[column].value_counts()
        if column == "Year":
            counts = counts.sort_index()
        start = self.page * PAGE_SIZE
        visible = counts.iloc[start:start + PAGE_SIZE]
        label = ""
        if len(counts) > PAGE_SIZE:
            stop = start + len(visible)
            label = f"   •   {start + 1}–{stop} из {len(counts)}"
            self.counter.configure(text=label.split("•")[-1].strip())
            self.back.configure(state="normal" if start else "disabled")
            self.forward.configure(state="normal" if stop < len(counts) else "disabled")
            self.pager.grid(row=3, column=1, sticky="e", padx=12)
            self.pager.lift()
        return visible, int(counts.sum()), label

    def plot(self, ax):
        self.pager.grid_remove()
        mode = chart_type(self.x, self.y)
        cmap = colormaps[PALETTES[self.palette.current()]]
        xs = dataset.df[self.x]
        if mode == "scatter":
            # Логарифмическая окраска различает и близкие к нулю продажи.
            scaled = np.log1p(xs)
            colors = cmap(0.35 + 0.6 * scaled / max(scaled.max(), 1e-12))
            return self.scatter(ax, colors)
        if mode == "hist":
            values = xs.dropna()
            counts, edges, bars = ax.hist(values, bins=10, edgecolor="white")
            for bar, count in zip(bars, counts):
                bar.set_facecolor(cmap(0.28 + 0.66 * count / max(counts.max(), 1)))
            ax.bar_label(bars, fmt="%.0f", padding=4, color=INK)
            ax.margins(y=0.13)
            ax.set(xlabel=dataset.AXES[self.x], ylabel="Число записей")
            ax.yaxis.set_major_locator(MaxNLocator(integer=True))
            ax.grid(False, axis="x")
            return "Гистограмма распределения", len(values)

        column = self.y if mode == "box" else self.x
        counts, total, page = self.categories(column)
        colors = list(cmap(np.linspace(0.92, 0.28, len(counts))))
        names = counts.rename(index=dataset.GENRES).index if column == "Genre" else counts.index
        labels = [short_label(key) for key in names]
        if mode == "pie":
            sizes = list(counts)
            # Доли на всех страницах считаются от полного числа значений.
            if total > sum(sizes):
                sizes.append(total - sum(sizes))
                labels.append("Остальные категории")
                colors.append("#dce3eb")
            wedges, _ = ax.pie(sizes, colors=colors, startangle=90, counterclock=False,
                               wedgeprops={"edgecolor": "white", "linewidth": 0.1 if len(sizes) > PAGE_SIZE else 0.9})
            legend = [f"{key}    {n}  " + f"({n / total:.1%})".replace(".", ",")
                      for key, n in zip(labels, sizes)]
            ax.legend(wedges, legend, loc="center left", bbox_to_anchor=(1, 0.5),
                      fontsize=9, labelcolor=INK, frameon=False, handlelength=1)
            return f"Круговая диаграмма  /  {dataset.LABELS[column]}{page}", total
        if mode == "bar":
            bars = ax.bar(range(len(counts)), counts, color=colors, width=0.72)
            ax.bar_label(bars, padding=4, color=INK)
            ax.set_xticks(range(len(counts)), [short_label(k, 18) for k in names],
                          rotation=32, ha="right", fontsize=9)
            ax.grid(False, axis="x")
            ax.yaxis.set_major_locator(MaxNLocator(integer=True))
            ax.margins(y=0.14, x=0.025)
            ax.set(xlabel=dataset.AXES[column], ylabel="Число записей")
            return f"Число записей по категориям{page}", int(counts.sum())

        groups = [xs[dataset.df[column] == key].dropna() for key in counts.index]
        artists = ax.boxplot(groups, orientation="horizontal", patch_artist=True,
                             tick_labels=labels, widths=0.64,
                             medianprops={"color": NAVY, "linewidth": 1.65},
                             flierprops={"markersize": 3, "alpha": 0.52})
        for box, flier, color in zip(artists["boxes"], artists["fliers"], colors):
            box.set(facecolor=color, edgecolor=INK)
            flier.set(markerfacecolor=color, markeredgecolor=color)
        ax.invert_yaxis()
        ax.grid(False, axis="y")
        ax.set(xlabel=dataset.AXES[self.x], ylabel=dataset.AXES[column])
        return f"Коробочная диаграмма{page}", sum(map(len, groups))


if __name__ == "__main__":
    VisualApp().mainloop()
