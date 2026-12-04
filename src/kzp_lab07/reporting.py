"""Детерміноване текстове подання та запис підсумку."""

from pathlib import Path

from .models import ReportSummary, VisitSnapshot


def format_report(summary: ReportSummary) -> str:
    """Зберігає зовнішній формат звіту LAB 06 без нових рядків."""
    lines = [
        "Звіт: Ветклініка",
        f"Усього записів: {summary.total_count}",
        f"Поріг вартості: {summary.threshold:.2f}",
        f"Записів дорожче порогу: {summary.selected_count}",
        "",
        "Кількість візитів за видом:",
    ]
    for species, count in sorted(summary.species_counts):
        lines.append(f"{species}: {count}")

    lines.extend(["", "Власники:"])
    lines.extend(sorted(summary.owners))

    average = summary.metric("Середня вартість")
    if isinstance(average, (int, float)):
        lines.extend(["", f"Середня вартість: {average:.2f}"])

    most_expensive = summary.metric("Найдорожчий візит")
    if isinstance(most_expensive, VisitSnapshot):
        lines.append(f"Найдорожчий візит: {most_expensive.animal} — {most_expensive.cost:.2f}")
    elif most_expensive is None:
        lines.append("Найдорожчий візит: немає даних")

    return "\n".join(lines) + "\n"


def write_report(path: Path, text: str) -> None:
    """Створює каталог і записує UTF-8 звіт з LF."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(text)
