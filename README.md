# Virtual Restaurant Bookkeeper

A lightweight Python bookkeeper that consolidates monthly finance exports from:

- Point-of-sale systems
- Third-party delivery platforms
- Vendor invoices
- Bank statements
- Any additional CSV source

It normalizes all transactions into one ledger and produces profit/loss summaries by:

- Weekly
- Monthly
- Quarterly
- Yearly

## Data format

Each CSV should include at least:

- `date` (`YYYY-MM-DD`)
- `amount` (positive for revenue, negative for expenses)
- `category` (for P&L grouping)

Source-specific account fields:

- POS: `location`
- Delivery: `platform`
- Invoices: `vendor`
- Bank: `bank_account`

Optional field:

- `description`

## Run from CLI

```bash
python bookkeeper.py \
  --pos tests/data/pos.csv \
  --delivery tests/data/delivery.csv \
  --invoices tests/data/invoices.csv \
  --bank tests/data/bank.csv \
  --frequency monthly
```

## Run tests

```bash
pytest -q
```
