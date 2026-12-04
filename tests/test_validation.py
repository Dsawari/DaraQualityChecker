import pandas as pd

from app.services.validation_service import validate_data


def test_valid_data():
    df = pd.DataFrame({
        "name": ["Anna", "Ivan", "Maria"],
        "age": [20, 25, 22],
        "salary": [50000, 65000, 55000]
    })

    report = validate_data(df)

    assert report["is_valid"] is True
    assert report["total_errors"] == 0


def test_missing_values():
    df = pd.DataFrame({
        "name": ["Anna", None],
        "age": [20, 25]
    })

    report = validate_data(df)

    assert report["missing_values"] == 1
    assert report["is_valid"] is False


def test_duplicates():
    df = pd.DataFrame({
        "name": ["Anna", "Anna"],
        "age": [20, 20]
    })

    report = validate_data(df)

    assert report["duplicates"] == 1
    assert report["is_valid"] is False


def test_invalid_numeric_format():
    df = pd.DataFrame({
        "age": ["двадцать", "25"]
    })

    report = validate_data(df)

    assert report["is_valid"] is False
    assert any(
        error["type"] == "Некорректный числовой формат"
        for error in report["errors"]
    )


def test_value_out_of_range():
    df = pd.DataFrame({
        "age": [150, 25]
    })

    report = validate_data(df)

    assert report["is_valid"] is False
    assert any(
        error["type"] == "Значение вне допустимого диапазона"
        for error in report["errors"]
    )


def test_invalid_date():
    df = pd.DataFrame({
        "birth_date": ["не дата", "2026-01-15"]
    })

    report = validate_data(df)

    assert report["is_valid"] is False
    assert any(
        error["type"] == "Некорректный формат даты"
        for error in report["errors"]
    )
