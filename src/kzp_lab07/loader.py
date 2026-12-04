"""Перетворення CSV-рядків на об'єкти предметної області."""

import csv
from datetime import date
from pathlib import Path

from .errors import DataError
from .models import RoutineVisit, UrgentVisit, VetVisit

REQUIRED_FIELDS = ["animal", "species", "owner", "date", "diagnosis", "cost"]


def _required_text(row: dict[str, str | None], field: str) -> str:
    """Повертає нормалізоване обов'язкове поле."""
    value = row.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"поле {field} не може бути порожнім")
    return value.strip()


def build_visit(row: dict[str, str | None]) -> VetVisit:
    """Створює підтип за умовним правилом варіанта: діагноз починається з «травма»."""
    if None in row:
        raise ValueError("неправильна кількість полів")
    raw_date = _required_text(row, "date")
    raw_cost = _required_text(row, "cost")
    try:
        visit_date = date.fromisoformat(raw_date)
        if visit_date.isoformat() != raw_date:
            raise ValueError("неправильний формат дати")
    except ValueError as error:
        raise ValueError("поле date має бути датою ISO YYYY-MM-DD") from error
    try:
        cost = float(raw_cost)
    except ValueError as error:
        raise ValueError("поле cost має бути числом") from error

    diagnosis = _required_text(row, "diagnosis")
    first_word = diagnosis.casefold().split()[0]
    visit_class = UrgentVisit if first_word == "травма" else RoutineVisit
    return visit_class(
        animal=_required_text(row, "animal"),
        species=_required_text(row, "species"),
        owner=_required_text(row, "owner"),
        date=visit_date,
        diagnosis=diagnosis,
        cost=cost,
    )


def load_records(path: Path) -> list[VetVisit]:
    """Читає CSV, перевіряє заголовок і створює коректні об'єкти."""
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source, strict=True)
            try:
                if reader.fieldnames is None:
                    raise DataError("Порожній CSV: відсутній заголовок")
                if reader.fieldnames != REQUIRED_FIELDS:
                    raise DataError(
                        f"Некоректний заголовок CSV. Очікується: {','.join(REQUIRED_FIELDS)}"
                    )
                records: list[VetVisit] = []
                for row in reader:
                    try:
                        records.append(build_visit(row))
                    except ValueError as error:
                        raise DataError(f"Рядок {reader.line_num}: {error}") from error
                return records
            except csv.Error as error:
                raise DataError(f"Некоректний CSV, рядок {reader.line_num}: {error}") from error
    except UnicodeError as error:
        raise DataError(f"Некоректне кодування UTF-8: {path}") from error
    except OSError as error:
        raise DataError(f"Не вдалося прочитати файл: {path}") from error
