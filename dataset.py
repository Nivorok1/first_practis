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


def make_report(frame: pd.DataFrame) -> str:
    """Сформировать отчёт без сокращения длинных таблиц частот."""
    out = StringIO()
    print(frame.shape, file=out)
    frame.info(buf=out, show_counts=True)
    print("\nПропуски по столбцам", file=out)
    print(frame.isna().sum().to_string(), file=out)
    print("\nПродажи\tСреднее\tМедиана\tСтандартное отклонение", file=out)
    stats = frame[NUMERIC].agg(["mean", "median", "std"]).T
    for name, mean, median, std in stats.itertuples():
        print(f"{name}\t{mean:.2f}\t{median:.2f}\t{std:.2f}", file=out)
    for name in CATEGORICAL:
        counts = frame[name].value_counts()
        print(f"\n{name}  (уникальных значений — {len(counts)})", file=out)
        print(counts.to_string(header=False), file=out)
    return out.getvalue()


if __name__ == "__main__":
    report = make_report(df)
    (ROOT / "report.txt").write_text(report, encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.stdout.write(report)
