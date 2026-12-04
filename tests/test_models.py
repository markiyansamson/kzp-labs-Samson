"""Поведінкові тести об'єктної моделі та протоколу."""

from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from kzp_lab07.analysis import make_summary, total_final_cost, visit_order_key
from kzp_lab07.models import ReportSummary, RoutineVisit, UrgentVisit, VetVisit


def visit(visit_type: type[VetVisit] = RoutineVisit, cost: float = 100.0) -> VetVisit:
    """Створює тестовий візит із фіксованими полями."""
    return visit_type("Мурка", "кіт", "Власник", date(2026, 10, 1), "огляд", cost)


@pytest.mark.parametrize("cost", [0.0, 0.01, 500.0, 1234.5])
def test_setter_accepts_valid_values(cost: float) -> None:
    """Setter приймає нуль, значення біля межі та звичайні числа."""
    record = visit()
    record.cost = cost
    assert record.cost == cost


@pytest.mark.parametrize(
    "cost", [-0.01, -1.0, float("nan"), float("inf"), float("-inf"), "abc", True]
)
def test_setter_rejects_invalid_values_and_preserves_state(cost: float) -> None:
    """Некоректне присвоєння не руйнує попередній стан."""
    record = visit()
    with pytest.raises(ValueError, match="cost"):
        record.cost = cost
    assert record.cost == 100.0


def test_constructor_checks_cost_and_text() -> None:
    """Конструктор використовує ті самі інваріанти, що й setter."""
    with pytest.raises(ValueError, match="cost"):
        visit(cost=-1.0)
    with pytest.raises(ValueError, match="animal"):
        RoutineVisit(" ", "кіт", "Власник", date(2026, 10, 1), "огляд", 100.0)


def test_subtype_formulas() -> None:
    """Спільна операція дає різні результати для двох підтипів."""
    routine = visit(RoutineVisit)
    urgent = visit(UrgentVisit)
    assert routine.final_cost() == 100.0
    assert urgent.final_cost() == pytest.approx(120.0)
    assert urgent.cost == 100.0
    assert total_final_cost([routine, urgent]) == pytest.approx(220.0)
    assert total_final_cost([]) == 0.0


def test_equality_and_non_hashability() -> None:
    """Дублікати рівні; інший підтип чи стан — ні; змінний об'єкт не хешується."""
    first, duplicate = visit(), visit()
    assert first == duplicate
    assert first is not duplicate
    assert first != visit(UrgentVisit)
    assert first.__eq__(object()) is NotImplemented
    with pytest.raises(TypeError):
        hash(first)
    duplicate.cost = 200.0
    assert first != duplicate


def test_string_repr_and_order() -> None:
    """Перевіряє текстове подання та впорядкування через key."""
    first = visit(cost=100.0)
    second = visit(cost=50.0)
    assert str(first) == "Мурка (кіт): 100.00 грн"
    assert repr(first).startswith("RoutineVisit(animal='Мурка'")
    assert "cost=100.0" in repr(first)
    assert sorted([first, second], key=visit_order_key) == [second, first]


def test_summary_is_immutable_and_compares_by_value() -> None:
    """Підсумок рівний за значенням і не містить змінних сутностей."""
    record = visit()
    summary = make_summary([record], "most_expensive", "average_cost")
    assert isinstance(summary, ReportSummary)
    assert summary == make_summary([visit()], "most_expensive", "average_cost")
    with pytest.raises(FrozenInstanceError):
        summary.total_count = 2
    record.cost = 200.0
    assert summary == make_summary([visit()], "most_expensive", "average_cost")
    assert isinstance(summary.owners, frozenset)
    assert isinstance(summary.species_counts, tuple)


def test_duck_typing_without_inheritance() -> None:
    """Analysis приймає сторонній об'єкт із потрібними властивостями та методом."""

    class OtherVisit:
        animal = "Граф"
        species = "кінь"
        owner = "Власник"
        cost = 50.0

        def final_cost(self) -> float:
            return 75.0

    summary = make_summary([visit(UrgentVisit), OtherVisit()])
    assert summary.total_count == 2
    assert summary.total_final_cost == pytest.approx(195.0)
    assert summary.species_counts == (("кінь", 1), ("кіт", 1))
