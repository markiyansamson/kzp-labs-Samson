"""Регресія: побайтова сумісність з контрольним звітом LAB 06."""

import hashlib
from pathlib import Path

import pytest

from kzp_lab07.analysis import make_summary
from kzp_lab07.cli import main
from kzp_lab07.loader import load_records

ROOT = Path(__file__).resolve().parents[1]
BASELINE_SHA256 = "f1098164c2cd1e7a437d5cabc4ab32ca08ce74747a4965a98085bc9f4bbb9d03"


def test_reference_report_is_unchanged(tmp_path: Path) -> None:
    """Новий CLI відтворює звіт LAB 06 і не змінює CSV."""
    source = ROOT / "data" / "input.csv"
    before = source.read_bytes()
    output = tmp_path / "report.txt"
    assert main([str(source), str(output)]) == 0
    assert output.read_bytes() == (ROOT / "reports" / "summary.txt").read_bytes()
    assert hashlib.sha256(output.read_bytes()).hexdigest() == BASELINE_SHA256
    assert source.read_bytes() == before


def test_reference_polymorphic_total() -> None:
    """Надбавка впливає на нову метрику, а не історичний звіт."""
    records = load_records(ROOT / "data" / "input.csv")
    summary = make_summary(records)
    assert len(records) == 6
    assert summary.total_final_cost == pytest.approx(4340.0)


def test_cli_accepts_header_only_csv(tmp_path: Path) -> None:
    """Порожній набір із коректним заголовком формує звіт."""
    source = tmp_path / "empty.csv"
    source.write_text("animal,species,owner,date,diagnosis,cost\n", encoding="utf-8")
    output = tmp_path / "report.txt"
    assert main([str(source), str(output)]) == 0
    assert "Усього записів: 0" in output.read_text(encoding="utf-8")
