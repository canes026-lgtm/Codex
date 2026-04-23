from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Transaction:
    date: dt.date
    source: str
    account: str
    category: str
    amount: float
    description: str = ""


class VirtualRestaurantBookkeeper:
    """Normalize financial feeds and produce P&L summaries by period."""

    def __init__(self) -> None:
        self.transactions: list[Transaction] = []

    def load_csv(
        self,
        path: str | Path,
        *,
        source: str,
        date_col: str = "date",
        amount_col: str = "amount",
        category_col: str = "category",
        account_col: str = "account",
        description_col: str = "description",
        date_fmt: str = "%Y-%m-%d",
    ) -> None:
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                txn = Transaction(
                    date=dt.datetime.strptime(row[date_col], date_fmt).date(),
                    source=source,
                    account=row.get(account_col, "unknown").strip() or "unknown",
                    category=row.get(category_col, "uncategorized").strip() or "uncategorized",
                    amount=float(row[amount_col]),
                    description=row.get(description_col, "").strip(),
                )
                self.transactions.append(txn)

    def load_pos(self, path: str | Path) -> None:
        self.load_csv(path, source="pos", account_col="location")

    def load_delivery(self, path: str | Path) -> None:
        self.load_csv(path, source="delivery", account_col="platform")

    def load_invoices(self, path: str | Path) -> None:
        self.load_csv(path, source="invoice", account_col="vendor")

    def load_bank(self, path: str | Path) -> None:
        self.load_csv(path, source="bank", account_col="bank_account")

    def load_other(self, path: str | Path, source: str = "other") -> None:
        self.load_csv(path, source=source)

    def profit_loss(self, frequency: str = "monthly") -> dict[str, dict[str, float]]:
        if frequency not in {"weekly", "monthly", "quarterly", "yearly"}:
            raise ValueError("frequency must be weekly, monthly, quarterly, or yearly")

        grouped: dict[str, list[Transaction]] = defaultdict(list)
        for txn in self.transactions:
            key = _period_key(txn.date, frequency)
            grouped[key].append(txn)

        report: dict[str, dict[str, float]] = {}
        for key, txns in sorted(grouped.items()):
            revenue = sum(t.amount for t in txns if t.amount > 0)
            expenses = -sum(t.amount for t in txns if t.amount < 0)
            net_income = revenue - expenses

            by_category: dict[str, float] = defaultdict(float)
            for t in txns:
                by_category[t.category] += t.amount

            report[key] = {
                "revenue": round(revenue, 2),
                "expenses": round(expenses, 2),
                "net_income": round(net_income, 2),
                "transaction_count": float(len(txns)),
                "categories": {k: round(v, 2) for k, v in sorted(by_category.items())},
            }
        return report


def _period_key(date: dt.date, frequency: str) -> str:
    if frequency == "weekly":
        y, w, _ = date.isocalendar()
        return f"{y}-W{w:02d}"
    if frequency == "monthly":
        return f"{date.year}-{date.month:02d}"
    if frequency == "quarterly":
        q = ((date.month - 1) // 3) + 1
        return f"{date.year}-Q{q}"
    return str(date.year)


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Virtual Restaurant Bookkeeper")
    parser.add_argument("--pos", help="Path to POS CSV")
    parser.add_argument("--delivery", help="Path to 3P delivery CSV")
    parser.add_argument("--invoices", help="Path to invoices CSV")
    parser.add_argument("--bank", help="Path to bank CSV")
    parser.add_argument("--other", nargs="*", default=[], help="Additional source CSVs")
    parser.add_argument(
        "--frequency",
        choices=["weekly", "monthly", "quarterly", "yearly"],
        default="monthly",
        help="P&L summary period",
    )

    args = parser.parse_args(list(argv) if argv is not None else None)

    bk = VirtualRestaurantBookkeeper()
    if args.pos:
        bk.load_pos(args.pos)
    if args.delivery:
        bk.load_delivery(args.delivery)
    if args.invoices:
        bk.load_invoices(args.invoices)
    if args.bank:
        bk.load_bank(args.bank)
    for path in args.other:
        bk.load_other(path)

    print(json.dumps(bk.profit_loss(args.frequency), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
