import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json

from bookkeeper import VirtualRestaurantBookkeeper, main


DATA = Path(__file__).parent / "data"


def test_profit_loss_across_periods():
    bk = VirtualRestaurantBookkeeper()
    bk.load_pos(DATA / "pos.csv")
    bk.load_delivery(DATA / "delivery.csv")
    bk.load_invoices(DATA / "invoices.csv")
    bk.load_bank(DATA / "bank.csv")

    monthly = bk.profit_loss("monthly")
    assert monthly["2026-01"]["revenue"] == 18250.0
    assert monthly["2026-01"]["expenses"] == 6300.0
    assert monthly["2026-01"]["net_income"] == 11950.0

    quarterly = bk.profit_loss("quarterly")
    assert quarterly["2026-Q1"]["revenue"] == 42300.0
    assert quarterly["2026-Q1"]["expenses"] == 15060.0

    yearly = bk.profit_loss("yearly")
    assert yearly["2026"]["net_income"] == 27240.0


def test_cli_smoke(capsys):
    rc = main(
        [
            "--pos",
            str(DATA / "pos.csv"),
            "--delivery",
            str(DATA / "delivery.csv"),
            "--invoices",
            str(DATA / "invoices.csv"),
            "--bank",
            str(DATA / "bank.csv"),
            "--frequency",
            "monthly",
        ]
    )

    assert rc == 0
    out = capsys.readouterr().out
    payload = json.loads(out)
    assert "2026-01" in payload