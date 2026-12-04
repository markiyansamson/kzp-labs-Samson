"""Предметні сутності, спільний протокол і незмінний підсумок."""

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date as Date
from typing import Protocol


class VisitLike(Protocol):
    """Структурний контракт, потрібний функціям аналізу."""

    @property
    def animal(self) -> str:
        """Повертає ім'я тварини."""
        ...

    @property
    def species(self) -> str:
        """Повертає вид тварини."""
        ...

    @property
    def owner(self) -> str:
        """Повертає власника."""
        ...

    @property
    def cost(self) -> float:
        """Повертає вихідну вартість із CSV."""
        ...

    def final_cost(self) -> float:
        """Повертає розрахункову вартість з урахуванням типу візиту."""
        ...


class VetVisit(ABC):
    """Базовий візит із перевіреним станом і спільною поведінкою."""

    def __init__(
        self, animal: str, species: str, owner: str, date: Date, diagnosis: str, cost: float
    ) -> None:
        """Створює візит, перевіряючи усі поля."""
        self._animal = self._validate_text(animal, "animal")
        self._species = self._validate_text(species, "species")
        self._owner = self._validate_text(owner, "owner")
        self._diagnosis = self._validate_text(diagnosis, "diagnosis")
        if type(date) is not Date:
            raise ValueError("поле date має бути датою")
        self._date = date
        self.cost = cost

    @staticmethod
    def _validate_text(value: str, field: str) -> str:
        """Перевіряє непорожнє текстове поле."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"поле {field} не може бути порожнім")
        return value.strip()

    @property
    def animal(self) -> str:
        """Повертає ім'я тварини."""
        return self._animal

    @property
    def species(self) -> str:
        """Повертає вид тварини."""
        return self._species

    @property
    def owner(self) -> str:
        """Повертає власника."""
        return self._owner

    @property
    def date(self) -> Date:
        """Повертає дату візиту."""
        return self._date

    @property
    def diagnosis(self) -> str:
        """Повертає діагноз."""
        return self._diagnosis

    @property
    def cost(self) -> float:
        """Повертає вихідну вартість із CSV."""
        return self._cost

    @cost.setter
    def cost(self, value: float) -> None:
        """Приймає лише скінченну невід'ємну числову вартість."""
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("поле cost має бути числом")
        try:
            numeric = float(value)
        except OverflowError as error:
            raise ValueError("поле cost має бути скінченним числом") from error
        if not math.isfinite(numeric):
            raise ValueError("поле cost має бути скінченним числом")
        if numeric < 0:
            raise ValueError("поле cost не може бути від'ємним")
        self._cost = numeric

    @abstractmethod
    def final_cost(self) -> float:
        """Оголошує спільну операцію для підтипів."""

    def __str__(self) -> str:
        """Повертає читабельний опис візиту."""
        return f"{self.animal} ({self.species}): {self.cost:.2f} грн"

    def __repr__(self) -> str:
        """Повертає діагностичне подання повного стану."""
        return (
            f"{type(self).__name__}(animal={self.animal!r}, species={self.species!r}, "
            f"owner={self.owner!r}, date={self.date!r}, diagnosis={self.diagnosis!r}, "
            f"cost={self.cost!r})"
        )

    def __eq__(self, other: object) -> bool:
        """Порівнює підтип і всі шість полів; об'єкт не є хешованим."""
        if not isinstance(other, VetVisit):
            return NotImplemented
        return type(self) is type(other) and self._state() == other._state()

    def _state(self) -> tuple[str, str, str, Date, str, float]:
        """Повертає значення, що визначають рівність."""
        return self.animal, self.species, self.owner, self.date, self.diagnosis, self.cost


class RoutineVisit(VetVisit):
    """Звичайний візит без надбавки."""

    def final_cost(self) -> float:
        """Повертає вихідну вартість."""
        return self.cost


class UrgentVisit(VetVisit):
    """Ургентний візит із розрахунковою надбавкою 20%."""

    SURCHARGE = 0.20

    def final_cost(self) -> float:
        """Повертає вартість з надбавкою, не змінюючи вихідну ціну."""
        return self.cost * (1 + self.SURCHARGE)


@dataclass(frozen=True)
class VisitSnapshot:
    """Незмінне подання найдорожчого візиту для звіту."""

    animal: str
    cost: float


@dataclass(frozen=True)
class ReportSummary:
    """Незмінний підсумок із базовими та поліморфними показниками."""

    total_count: int
    selected_count: int
    threshold: float
    species_counts: tuple[tuple[str, int], ...]
    owners: frozenset[str]
    metrics: tuple[tuple[str, float | VisitSnapshot | None], ...]
    total_final_cost: float

    def metric(self, label: str) -> float | VisitSnapshot | None:
        """Повертає вибрану метрику за її підписом."""
        return dict(self.metrics).get(label)
