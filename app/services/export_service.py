import pandas as pd
from io import BytesIO


def export_report(report: dict) -> BytesIO:
    """
    Преобразует результаты проверки в CSV-файл.
    """

    errors = report["errors"]

    if errors:
        df = pd.DataFrame(errors)
    else:
        df = pd.DataFrame(
            columns=["type", "column", "count"]
        )

    output = BytesIO()

    df.to_csv(
        output,
        index=False,
        encoding="utf-8-sig"
    )

    output.seek(0)

    return output