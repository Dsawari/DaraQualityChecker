import pandas as pd
from pathlib import Path


def read_file(file_path: str) -> pd.DataFrame:
    """
    Читает CSV или Excel-файл и возвращает таблицу.
    """

    extension = Path(file_path).suffix.lower()

    if extension == ".csv":
        try:
            return pd.read_csv(file_path)
        except UnicodeDecodeError:
            return pd.read_csv(file_path, encoding="cp1251")

    elif extension in [".xlsx", ".xls"]:
        return pd.read_excel(file_path)

    else:
        raise ValueError("Неподдерживаемый формат файла")
