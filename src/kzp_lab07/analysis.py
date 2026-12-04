"""Аналіз об'єктів через структурний контракт VisitLike."""

from collections import Counter
from collections.abc import Sequence

from .models import ReportSummary, VisitLike, VisitSnapshot


def filter_by_cost(records: Sequence[VisitLike], threshold: float = 500.0) -> list[VisitLike]:
    """Відбирає візити за вихідною вартістю строго понад поріг."""
    return [record for record in records if record.cost > threshold]


def count_by_species(records: Sequence[VisitLike]) -> dict[str, int]:
    """Повертає кількість візитів за видами у стабільному порядку."""
    return dict(sorted(Counter(record.species for record in records).items()))


def unique_owners(records: Sequence[VisitLike]) -> set[str]:
    """Повертає унікальних власників."""
    return {record.owner for record in records}


def average_cost(records: Sequence[VisitLike]) -> float:
    """Обчислює середню вихідну вартість як у LAB 06."""
    return sum(record.cost for record in records) / len(records) if records else 0.0


def visit_order_key(record: VisitLike) -> tuple[float, str]:
    """Визначає впорядкування за вартістю, а при рівності — за ім'ям."""
    return record.cost, record.animal


def most_expensive_visit(records: Sequence[VisitLike]) -> VisitLike | None:
    """Повертає найдорожчий візит за вихідною вартістю."""
    return max(records, key=visit_order_key, default=None)


def total_final_cost(records: Sequence[VisitLike]) -> float:
    """Поліморфно обчислює суму розрахункових вартостей усіх підтипів."""
    return sum((record.final_cost() for record in records), 0.0)


def make_summary(
    records: Sequence[VisitLike],
    *metrics: str,
    threshold: float = 500.0,
    **labels: str,
) -> ReportSummary:
    """Створює незмінний підсумок і підтримує вибір та підписи метрик LAB 06."""
    most_expensive = most_expensive_visit(records)
    snapshot = (
        VisitSnapshot(most_expensive.animal, most_expensive.cost)
        if most_expensive is not None
        else None
    )
    available = {"average_cost": average_cost(records), "most_expensive": snapshot}
    selected_metrics: dict[str, float | VisitSnapshot | None] = {}
    for metric in metrics:
        if metric not in available:
            raise ValueError(f"Невідома метрика: {metric}")
        selected_metrics[labels.get(metric, metric)] = available[metric]

    return ReportSummary(
        total_count=len(records),
        selected_count=len(filter_by_cost(records, threshold)),
        threshold=threshold,
        species_counts=tuple(count_by_species(records).items()),
        owners=frozenset(unique_owners(records)),
        metrics=tuple(selected_metrics.items()),
        total_final_cost=total_final_cost(records),
    )
