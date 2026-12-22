"""Вариант 10. Чтение исходных данных и статистический отчёт."""
from io import StringIO
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parent
df = pd.read_csv(ROOT / "dataset.csv", encoding="utf-8-sig")

# Индекс выгрузки и место в рейтинге не измеряют объём продаж.
NUMERIC = [name for name in df if name.endswith("_Sales")]
CATEGORICAL = ["Name", "Platform", "Year", "Genre", "Publisher"]
FEATURES = [name for name in df if name in NUMERIC + CATEGORICAL]


# В CSV сохраняются исходные имена и порядок признаков.
LABELS = {
    "Unnamed: 0": "Индекс записи", "Rank": "Место в рейтинге",
    "Name": "Название игры", "Platform": "Платформа",
    "Year": "Год выпуска", "Genre": "Жанр", "Publisher": "Издатель",
    "NA_Sales": "Северная Америка", "EU_Sales": "Европа",
    "JP_Sales": "Япония", "Other_Sales": "Прочие регионы",
    "Global_Sales": "Весь мир",
}
AXES = dict(LABELS, NA_Sales="Продажи в Северной Америке",
            EU_Sales="Продажи в Европе", JP_Sales="Продажи в Японии",
            Other_Sales="Продажи в прочих регионах", Global_Sales="Мировые продажи")
GENRES = {
    "Role-Playing": "Ролевые игры", "Misc": "Прочие", "Platform": "Платформеры",
    "Sports": "Спорт", "Action": "Экшен", "Shooter": "Шутеры",
    "Fighting": "Поединки", "Racing": "Гонки", "Simulation": "Симуляторы",
    "Puzzle": "Головоломки", "Adventure": "Приключения", "Strategy": "Стратегии",
}


def make_report(frame: pd.DataFrame) -> str:
    """Сформировать отчёт без сокращения длинных таблиц частот."""
    out = StringIO()
    print(frame.shape, file=out)
    kinds = {"i": "целое", "f": "вещественное", "O": "текст", "U": "текст"}
    print(f"{'Поле':<21} {'Заполнено':>10} {'Пропуски':>10}   Тип данных", file=out)
    for name in frame:
        col = frame[name]
        kind = kinds.get(col.dtype.kind, "текст")
        print(f"{LABELS[name]:<21} {col.count():>10} {col.isna().sum():>10}   {kind}", file=out)
    print("\nПродажи по рынкам", file=out)
    print("Рынок\tСреднее\tМедиана\tСтанд. отклонение", file=out)
    stats = frame[NUMERIC].agg(["mean", "median", "std"]).T
    for name, mean, median, std in stats.itertuples():
        print(f"{LABELS[name]}\t{mean:.2f}\t{median:.2f}\t{std:.2f}", file=out)
    for name in CATEGORICAL:
        counts = frame[name].value_counts()
        if name == "Genre":
            counts = counts.rename(index=GENRES)
        print(f"\n{LABELS[name]}  (уникальных значений — {len(counts)})", file=out)
        print(counts.to_string(header=False), file=out)
    print("\nИсходные имена и типы полей CSV", file=out)
    for name, dtype in frame.dtypes.items():
        print(f"{name}\t{LABELS[name]}\t{dtype}", file=out)
    return out.getvalue()


if __name__ == "__main__":
    report = make_report(df)
    (ROOT / "report.txt").write_text(report, encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.stdout.write(report)
