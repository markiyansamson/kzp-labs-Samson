import csv
from datetime import date
from pathlib import Path

import pytest

from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_records
from kzp_lab07.models import RoutineVisit, UrgentVisit


def write_csv(tmp_path: Path, content: str) -> Path:
    """Створює тимчасовий CSV-файл для тесту."""
    path = tmp_path / "input.csv"
    path.write_text(content, encoding="utf-8")
    return path


def test_loads_valid_record(tmp_path: Path) -> None:
    """Перевіряє читання та типізацію коректного запису."""
    path = write_csv(
        tmp_path,
        "animal,species,owner,date,diagnosis,cost\n"
        "Мурка,кіт,Іван Петренко,2026-10-01,огляд,350.0\n",
    )

    records = load_records(path)

    assert records == [
        RoutineVisit("Мурка", "кіт", "Іван Петренко", date(2026, 10, 1), "огляд", 350.0)
    ]


def test_header_only_csv_returns_empty_list(tmp_path: Path) -> None:
    """Перевіряє CSV із заголовком без записів."""
    path = write_csv(
        tmp_path,
        "animal,species,owner,date,diagnosis,cost\n",
    )

    assert load_records(path) == []


def test_comma_inside_quoted_field(tmp_path: Path) -> None:
    """Перевіряє кому всередині quoted CSV-поля."""
    path = write_csv(
        tmp_path,
        "animal,species,owner,date,diagnosis,cost\n"
        'Луна,кіт,Ірина Савчук,2026-10-04,"аналізи, повторний контроль",700.0\n',
    )

    records = load_records(path)

    assert records[0].diagnosis == "аналізи, повторний контроль"


def test_invalid_cost_preserves_cause(tmp_path: Path) -> None:
    """Перевіряє номер рядка, поле cost та першопричину."""
    path = write_csv(
        tmp_path,
        "animal,species,owner,date,diagnosis,cost\n"
        "Барсик,кіт,Іван Петренко,2026-10-06,контроль,abc\n",
    )

    with pytest.raises(DataError) as exc_info:
        load_records(path)

    assert "Рядок 2" in str(exc_info.value)
    assert "cost" in str(exc_info.value)
    assert isinstance(exc_info.value.__cause__, ValueError)


def test_invalid_date_preserves_cause(tmp_path: Path) -> None:
    """Перевіряє номер рядка, поле date та першопричину."""
    path = write_csv(
        tmp_path,
        "animal,species,owner,date,diagnosis,cost\n"
        "Мурка,кіт,Іван Петренко,wrong-date,огляд,350.0\n",
    )

    with pytest.raises(DataError) as exc_info:
        load_records(path)

    assert "Рядок 2" in str(exc_info.value)
    assert "date" in str(exc_info.value)
    assert isinstance(exc_info.value.__cause__, ValueError)


def test_negative_cost_is_rejected(tmp_path: Path) -> None:
    """Перевіряє заборону від'ємної вартості."""
    path = write_csv(
        tmp_path,
        "animal,species,owner,date,diagnosis,cost\nМурка,кіт,Іван Петренко,2026-10-01,огляд,-1.0\n",
    )

    with pytest.raises(DataError, match="cost не може бути від'ємним"):
        load_records(path)


def test_missing_value_is_rejected(tmp_path: Path) -> None:
    """Перевіряє відсутнє обов'язкове значення."""
    path = write_csv(
        tmp_path,
        "animal,species,owner,date,diagnosis,cost\nМурка,кіт,,2026-10-01,огляд,350.0\n",
    )

    with pytest.raises(DataError, match="owner"):
        load_records(path)


def test_missing_column_is_rejected(tmp_path: Path) -> None:
    """Перевіряє неправильний CSV-заголовок."""
    path = write_csv(
        tmp_path,
        "animal,species,owner,date,diagnosis\n",
    )

    with pytest.raises(DataError, match="Некоректний заголовок CSV"):
        load_records(path)


def test_completely_empty_csv_is_rejected(tmp_path: Path) -> None:
    """Перевіряє фізично порожній CSV-файл."""
    path = write_csv(tmp_path, "")

    with pytest.raises(DataError, match="Порожній CSV"):
        load_records(path)


def test_malformed_csv_is_rejected(tmp_path: Path) -> None:
    """Перевіряє синтаксично пошкоджений quoted CSV."""
    path = write_csv(
        tmp_path,
        "animal,species,owner,date,diagnosis,cost\n"
        'Луна,кіт,Ірина Савчук,2026-10-04,"незакрите поле,700.0\n',
    )

    with pytest.raises(DataError, match="Некоректний CSV") as exc_info:
        load_records(path)

    assert isinstance(exc_info.value.__cause__, csv.Error)


@pytest.mark.parametrize("cost", ["nan", "inf", "-inf"])
def test_nonfinite_cost_is_rejected(tmp_path: Path, cost: str) -> None:
    """Нескінченні числа та NaN не допускаються моделлю."""
    path = write_csv(
        tmp_path,
        "animal,species,owner,date,diagnosis,cost\n"
        f"Мурка,кіт,Іван Петренко,2026-10-01,огляд,{cost}\n",
    )
    with pytest.raises(DataError, match="Рядок 2.*cost.*скінченним"):
        load_records(path)


def test_loader_selects_both_subtypes(tmp_path: Path) -> None:
    """Factory визначає підтип тільки на межі завантаження."""
    path = write_csv(
        tmp_path,
        "animal,species,owner,date,diagnosis,cost\n"
        "Мурка,кіт,Іван Петренко,2026-10-01,огляд,350.0\n"
        "Рекс,собака,Андрій Мельник,2026-10-05,ТРАВМА лапи,1200.0\n",
    )
    routine, urgent = load_records(path)
    assert isinstance(routine, RoutineVisit)
    assert isinstance(urgent, UrgentVisit)
    assert urgent.final_cost() == pytest.approx(1440.0)
