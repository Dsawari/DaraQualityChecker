import pandas as pd


def validate_data(df: pd.DataFrame) -> dict:
    """
    Проверяет таблицу на пропуски, дубликаты,
    некорректные типы и значения.
    """

    errors = []

    df = df.copy()

    df = df.replace(r"^\s*$", pd.NA, regex=True)

    missing_values = df.isnull().sum()

    for column, count in missing_values.items():
        if count > 0:
            errors.append({
                "type": "Пропущенные значения",
                "column": str(column),
                "count": int(count)
            })

    duplicates = int(df.duplicated().sum())

    if duplicates > 0:
        errors.append({
            "type": "Дубликаты строк",
            "column": None,
            "count": duplicates
        })

    numeric_rules = {
        "age": (0, 120),
        "возраст": (0, 120),
        "salary": (0, None),
        "зарплата": (0, None),
        "price": (0, None),
        "цена": (0, None),
        "quantity": (0, None),
        "количество": (0, None),
        "score": (0, 100),
        "оценка": (0, 100)
    }

    for column in df.columns:
        column_name = str(column).strip().lower()

        if column_name not in numeric_rules:
            continue

        minimum, maximum = numeric_rules[column_name]

        values = df[column].dropna()
        numbers = pd.to_numeric(values, errors="coerce")

        invalid_numbers = int(numbers.isna().sum())

        if invalid_numbers > 0:
            errors.append({
                "type": "Некорректный числовой формат",
                "column": str(column),
                "count": invalid_numbers
            })

        valid_numbers = numbers.dropna()

        out_of_range = pd.Series(False, index=valid_numbers.index)

        if minimum is not None:
            out_of_range |= valid_numbers < minimum

        if maximum is not None:
            out_of_range |= valid_numbers > maximum

        invalid_range = int(out_of_range.sum())

        if invalid_range > 0:
            errors.append({
                "type": "Значение вне допустимого диапазона",
                "column": str(column),
                "count": invalid_range
            })


    date_keywords = ("date", "дата", "created_at", "birth")

    for column in df.columns:
        column_name = str(column).strip().lower()

        if not any(keyword in column_name for keyword in date_keywords):
            continue

        values = df[column].dropna()
        dates = pd.to_datetime(values, errors="coerce", format="mixed")

        invalid_dates = int(dates.isna().sum())

        if invalid_dates > 0:
            errors.append({
                "type": "Некорректный формат даты",
                "column": str(column),
                "count": invalid_dates
            })

    report = {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "missing_values": int(missing_values.sum()),
        "duplicates": duplicates,
        "total_errors": sum(error["count"] for error in errors),
        "errors": errors,
        "is_valid": len(errors) == 0
    }

    return report
