# Sales Exploratory Data Analysis

Synthesises a year of retail sales transactions and explores the drivers of
revenue across regions, product categories, and sales channels.

## Files

| File | Purpose |
| --- | --- |
| `generate_data.py` | Builds a deterministic synthetic dataset (`data/sales.csv`). |
| `analysis.py` | Loads the CSV, computes group-bys, and renders charts to `outputs/`. |

## Run

```bash
python generate_data.py   # writes data/sales.csv (5,000 orders)
python analysis.py        # prints summary + writes 4 PNG charts to outputs/
```

## What it demonstrates

- Vectorised data generation with `numpy` (seasonality, log-normal prices,
  channel-dependent discounts).
- `pandas` group-bys, pivot tables, and time resampling.
- A consistent, reusable `matplotlib` chart style via implemented in `analysis.py`.

## Findings (on the seeded dataset)

- **Clothing and Home lead on order volume**, but **Electronics dominates
  revenue** thanks to a much higher average unit price — a classic
  volume-versus-value split worth flagging for merchandising.
- **Online outsells In-Store overall**, yet the gap narrows in some regions,
  suggesting channel strategy should be tuned regionally rather than uniformly.
- A **Q4 seasonal uplift** is visible in the monthly trend, reflecting the
15% seasonal multiplier built into the data generator.
- Order revenue is **right-skewed**: most orders are modest, with a long tail
  of large baskets — median is a more honest "typical order" than the mean.

Charts are regenerated on every run and are intentionally git-ignored; the code
is the source of truth.
